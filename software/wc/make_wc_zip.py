#!/usr/bin/env python3
"""software/wc.zip: Wild Commander Improved with the plugins of Karabas Go.

Reads wc.json next to this script: the release zip of WC Improved, the plugins
added or replaced (each pinned by its sha256), the lines put into [PLUGINS] of
WC/wc.ini. Checks the result: every plugin of [PLUGINS] is in the zip, at most
max_plugins of them, each fits the page pool of WC, and each extension of
"owners" goes to the plugin named there (the first plugin of [PLUGINS] that
lists an extension gets it). The zip is the same to the byte on every run.

    python3 software/wc/make_wc_zip.py            # writes software/wc.zip
    python3 software/wc/make_wc_zip.py --check    # builds and compares with it

Python 3.8+, standard library only. Downloads go to --cache
(default ~/.cache/karabas-wc).
"""
import argparse
import hashlib
import io
import json
import os
import sys
import urllib.request
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
POOL_PAGES = 62          # pages #61..#9E of the WC loader (docs/05-memory-map.md of WC Improved)


def sha256(data):
    return hashlib.sha256(data).hexdigest()


def fetch(entry, cache):
    """The bytes of an input: a file of this folder or a download, checked by sha256."""
    if 'local' in entry:
        data = open(os.path.join(HERE, entry['local']), 'rb').read()
    else:
        path = os.path.join(cache, entry['sha256'])
        if os.path.exists(path):
            data = open(path, 'rb').read()
        else:
            req = urllib.request.Request(entry['url'], headers={'User-Agent': 'make_wc_zip'})
            with urllib.request.urlopen(req, timeout=60) as r:
                data = r.read()
    got = sha256(data)
    if got != entry['sha256']:
        sys.exit('%s: sha256 %s, expected %s' % (entry.get('url') or entry['local'], got, entry['sha256']))
    if 'local' not in entry:
        os.makedirs(cache, exist_ok=True)
        path = os.path.join(cache, entry['sha256'])
        if not os.path.exists(path):
            open(path, 'wb').write(data)
    return data


def edit_ini(ini, after, add):
    """Puts the lines `add` into [PLUGINS] right after the line `after`.

    wc.ini of WC Improved has CR line ends and CP866 comments: it is edited as
    bytes, line by line, nothing else is touched."""
    eol = b'\r\n' if b'\r\n' in ini else b'\r'
    lines = ini.split(eol)
    names = [plugin_name(l) for l in lines]
    for name in add:
        if name.upper() in [n.upper() for n in names if n]:
            sys.exit('wc.ini: %s is there already' % name)
    at = [i for i, n in enumerate(names) if n and n.upper() == after.upper()]
    if len(at) != 1:
        sys.exit('wc.ini: line %s found %d times' % (after, len(at)))
    lines[at[0] + 1:at[0] + 1] = [n.encode('ascii') for n in add]
    return eol.join(lines)


def set_lines(ini, lines):
    """Replaces the [PLUGINS] line of each plugin of `lines` (its options)."""
    eol = b'\r\n' if b'\r\n' in ini else b'\r'
    out = ini.split(eol)
    for new in lines:
        name = plugin_name(new.encode('ascii'))
        at = [i for i, l in enumerate(out) if (plugin_name(l) or '').upper() == name.upper()]
        if len(at) != 1:
            sys.exit('wc.ini: line %s found %d times' % (name, len(at)))
        out[at[0]] = new.encode('ascii')
    return eol.join(out)


def plugin_name(line):
    """The file name of a [PLUGINS] line, None for an empty or comment line."""
    line = line.split(b';')[0].strip()
    return line.split()[0].decode('ascii') if line else None


def plugins(ini):
    """The plugin files of [PLUGINS], in order."""
    eol = b'\r\n' if b'\r\n' in ini else b'\r'
    out, inside = [], False
    for line in ini.split(eol):
        if line.startswith(b'['):
            inside = line.strip().upper() == b'[PLUGINS]'
        elif inside:
            name = plugin_name(line)
            if name:
                out.append(name)
    return out


def extensions(wmf):
    """The extensions of a WMF header of format #02..#10: 32 entries of 3 bytes at +64."""
    if wmf[16:32] != b'WildCommanderMDL':
        sys.exit('not a WMF')
    if not 2 <= wmf[32] <= 0x10:
        sys.exit('WMF header format %d: its extension list is not read here' % wmf[32])
    out = []
    for i in range(32):
        e = wmf[64 + 3 * i:67 + 3 * i]
        if e[0] in (0, 0x20, 0xFF):
            continue
        out.append(e.decode('latin-1').rstrip(' '))
    return out


def build(cfg, cache):
    base = zipfile.ZipFile(io.BytesIO(fetch(cfg['base'], cache)))
    files = {i.filename: base.read(i) for i in base.infolist() if not i.is_dir()}
    upper = {k.upper(): k for k in files}
    for f in cfg['files']:
        old = upper.get(f['path'].upper())
        if bool(old) != bool(f.get('replaces')):
            sys.exit('%s: %s in the base zip' % (f['path'], 'not' if f.get('replaces') else 'already'))
        if old:
            del files[old]
        files[f['path']] = fetch(f, cache)
        upper = {k.upper(): k for k in files}
    ini_path = upper['WC/WC.INI']
    files[ini_path] = edit_ini(files[ini_path], cfg['ini']['after'], cfg['ini']['add'])
    files[ini_path] = set_lines(files[ini_path], cfg['ini'].get('set', []))
    files['KARABAS.TXT'] = readme(cfg).encode('ascii')

    # checks of the [PLUGINS] list against the files
    names = plugins(files[ini_path])
    if len(names) > cfg['max_plugins']:
        sys.exit('[PLUGINS]: %d plugins, WC takes %d' % (len(names), cfg['max_plugins']))
    owner = {}
    for n in names:
        key = upper.get('WC/' + n.upper())
        if not key:
            sys.exit('[PLUGINS]: %s not in the zip' % n)
        wmf = files[key]
        if wmf[34] > POOL_PAGES:
            sys.exit('%s: %d pages, the pool has %d' % (n, wmf[34], POOL_PAGES))
        for e in extensions(wmf):
            owner.setdefault(e, n)
    for e, want in cfg['owners'].items():
        if e == 'comment':
            continue
        if owner.get(e, '').upper() != want.upper():
            sys.exit('.%s goes to %s, expected %s' % (e, owner.get(e), want))

    out = io.BytesIO()
    with zipfile.ZipFile(out, 'w', zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        for name in sorted(files):
            info = zipfile.ZipInfo(name, tuple(cfg['date']))
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = 0o644 << 16
            info.create_system = 3
            z.writestr(info, files[name])
    return out.getvalue(), names, owner


def readme(cfg):
    lines = ['Wild Commander Improved for Karabas Go / Mini / Mini G (TS-Conf), ' + cfg['version'],
             '',
             'Copy boot.$C and the folder WC into the root of the boot SD card (SD #2 of TS-Conf).',
             'Base: ' + cfg['base']['url'],
             '',
             'Added or replaced:']
    for f in cfg['files']:
        if 'what' in f:
            lines.append('  %s: %s' % (f['path'], f['what']))
    lines += ['',
              'Their lines in [PLUGINS] of WC/wc.ini: ' + ', '.join(cfg['ini']['add']) + '.',
              'Changed lines: ' + ', '.join(cfg['ini'].get('set', [])) + '.',
              'WC takes at most %d plugins: remove a line to add another one.' % cfg['max_plugins'],
              'The manual: docs/howto.md of github.com/andykarpov/karabas-go.',
              '']
    return '\r\n'.join(lines)


def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('-o', '--out', default=os.path.join(HERE, '..', 'wc.zip'))
    ap.add_argument('--cache', default=os.path.join(os.path.expanduser('~'), '.cache', 'karabas-wc'))
    ap.add_argument('--check', action='store_true', help='build and compare with --out, write nothing')
    args = ap.parse_args()
    cfg = json.load(open(os.path.join(HERE, 'wc.json')))
    data, names, owner = build(cfg, args.cache)
    if args.check:
        old = open(args.out, 'rb').read() if os.path.exists(args.out) else b''
        if old != data:
            sys.exit('%s is not the build of wc.json' % args.out)
        print('%s: the build of wc.json (%d plugins)' % (os.path.normpath(args.out), len(names)))
        return
    open(args.out, 'wb').write(data)
    print('%s: %d bytes, sha256 %s, %d plugins' % (os.path.normpath(args.out), len(data), sha256(data), len(names)))


if __name__ == '__main__':
    main()
