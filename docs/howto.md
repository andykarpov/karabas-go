# Karabas Go, Mini, Mini G: how-to

How to prepare a newly built board to run.

## 1. SD card #1

Copy the cores (`cores/*.kg`, one file per core for all the boards) to the root of SD card #1:
FAT16, FAT32 or exFAT. `boot.kg` is the core browser started at power on. Optional: USB
gamepad drivers (a `drivers` directory with `.ini` files) and `karabas.ini` (settings), see
[karabas-go-firmware](https://github.com/andykarpov/karabas-go-firmware).

## 2. The RP2040 firmware

The firmware of the board from `firmware/` (26110415 or later reads the `.kg` cores; an older
one stops with "Boot file not found"):

| Board | Firmware |
| --- | --- |
| Karabas Go | `karabas_go.uf2` |
| Karabas Mini, rev.C .. rev.F3 | `karabas_mini.uf2` |
| Karabas Mini G, rev.G / G2 | `karabas_minig.uf2` |

- Press and hold the "RP Boot" button
- Press then release the "RP Reset" button
- Release the "RP Boot" button
- Copy the `.uf2` of the board to the mounted `RPI-RP2` drive
- Wait a bit until it reboots: the core browser (`boot.kg`) starts

No picture after the board is built: the core browser `boot.kg` keeps its code and screen in
the SRAM and does not start with a faulty SRAM line. Rename `boot.kg` to `boot_old.kg` and copy
`boardtest.kg` to `boot.kg`: the board test then starts at power on and names what is wrong
(SRAM / SDRAM lines, SD cards, RTC and so on; Ctrl+Alt+Backspace starts it again). Rename the
files back afterwards (with a card reader, or over the USB mass storage of the board).

A board that already runs a firmware can also be put into BOOTSEL without the button: the
`bootsel` button action of a core, or `AT+KARABAS=boot` on its USB serial port.

Read the manual of each core about what goes onto SD card #2.

## 3. Mini G: the ESP32-S3 of the shield

`firmware/esp32-s3/` (`firmware/esp32-s3-old-zifi/`: the older ZiFi build):

- Close jumper JP11
- Power the main board with USB-C
- Connect a secondary USB-C cable to the upper board
- Run `flash.bat` (Windows) or `flash.sh` (Linux, macOS; needs `esptool`: `pip install esptool`).
  They find the ESP32-S3 by its USB id (Espressif, VID 303A); if it is not found, or there are
  several, give the port: `flash.bat COM5`, `./flash.sh /dev/ttyACM1`
- After a successful flash, remove the JP11 jumper, disconnect both USB-C cables

The firmware in `firmware/esp32-s3/` (2026-12-22) is ZiFi32 of the fork of Alex Korochinskiy
([git.alexkorochinskiy.ru/alex/ZIFI32--ESP32-](https://git.alexkorochinskiy.ru/alex/ZIFI32--ESP32-),
based on tslabs/zx-evo `pentevo/esp32`), his release `2026.12.15-quiet`: `main`
[291e907](https://git.alexkorochinskiy.ru/alex/ZIFI32--ESP32-/src/commit/291e907) with the code of our
PRs #1-#9, built by its `tools/build_release.py` (ESP-IDF v6.1, the Doom options, no logs; the same
sources as his `firmware/`). The partition table is the same. Checked on the Mini G: XM in
`ESPPLAY.WMF` 1.5.0i and `software/karabas_audius.spg`; XMZ, S3M, Doom and SMBVFS not yet.
New against 2026.12.08-xm-duration:
- XMZ and S3M modules are built while the file comes (`XMZ_STREAM_LOAD`, 0xAE, and a corrected
  `S3M_STREAM_LOAD`, 0xAD), without a copy of the whole module in the memory: `ESPPLAY.WMF` 1.5.0i;
- a separate executor of ELF modules with a PCM output for the Quake of Alex (`doc/quake-host.md`);
- the logs of the firmware and of the bootloader are off (the console stays).

New in 2026.12.08-xm-duration against 2026.12.06-ft:
- asynchronous HTTP (`HTTP_ASYNC_*`, 0x30-0x33, his `doc/http-async.md`): a GET runs in a worker of
  its own and the other commands (spectrum, volume, pause, seek) answer meanwhile; the stream
  addresses and the covers of `software/karabas_audius.spg` 1.6.0 load this way;
- the duration of XM / MOD / S3M modules played as a stream (it was 0);
- the SMB server is no longer built in: a loadable module of its Wild Commander plugin (SMB ABI 1.1,
  [SAMBA-Server](https://git.alexkorochinskiy.ru/alex/SAMBA-Server)).

Kept from 2026.12.06-ft: the spectrum of `AUDIO_GET_VIS` also while an HTTP GET runs (a command byte
alone, the status of the GET is kept), `ft_ramg_write` for ELF modules (the covers of
`software/karabas_audius.spg` are decoded on the ESP and written into the FT812 over the bus handed
over by the Z80, as Doom does; that needs the TS-Conf core of 2026-11-26 or newer), `AP_CONNECT`
without an SSID joins the saved network, no passwords in the log. The fork adds AT commands on the
UART (ESP8266 ZiFi compatibility), MOD / S3M in the tracker, an OPL MUS player and Doom services (see
its README). Our PRs:

- [#1](https://git.alexkorochinskiy.ru/alex/ZIFI32--ESP32-/pulls/1): XM modules which hung or crashed
  the player (song length 256, loops of length 0, loops past the sample, more than 12 envelope points,
  16-bit samples of odd length);
- [#2](https://git.alexkorochinskiy.ru/alex/ZIFI32--ESP32-/pulls/2): hangs (the stream reader could
  deadlock, Gopher waited for ever on a silent host), leaks, bounds of the host input, stalled
  downloads (the TCP window, the lwIP mailboxes), Wi-Fi connects that never got an IP;
- [#3](https://git.alexkorochinskiy.ru/alex/ZIFI32--ESP32-/pulls/3): the audio stream player of
  `ESPPLAY.WMF` of `software/wc.zip` (MP3, WAV, Ogg Vorbis, FLAC, AAC / M4A, also HE-AAC) and internet radio
  (HTTP / HTTPS, read by the ESP itself);
- [#4](https://git.alexkorochinskiy.ru/alex/ZIFI32--ESP32-/pulls/4): Doom crashed at INIT (a WAD sector
  taken as data of the host);
- [#5](https://git.alexkorochinskiy.ru/alex/ZIFI32--ESP32-/pulls/5): internal RAM back for the ELF
  services (Doom needs 113 KB of it in one piece): no 32 KB reserve, the radio and the audio buffer in
  PSRAM;
- [#6](https://git.alexkorochinskiy.ru/alex/ZIFI32--ESP32-/pulls/6): HTTPS of sites with Google Trust
  Services certificates (Cloudflare, api.audius.co): their chain ends in GTS Root R4 cross-signed by
  GlobalSign Root CA R1, which is no longer in the certificate bundle; cross-signed chains are now
  verified up to GTS Root R4;
- [#7](https://git.alexkorochinskiy.ru/alex/ZIFI32--ESP32-/pulls/7): no other connection opened while
  an audio stream played (lists and covers of a player failed, HTTP_GET #B2): 32 Wi-Fi RX buffers
  instead of 16 (the TCP window is 16 segments; a slowly read stream held all of them);
- [#8](https://git.alexkorochinskiy.ru/alex/ZIFI32--ESP32-/pulls/8): a file from a URL with HTTP ranges
  (`AUDIO_URL_FILE`, 0x9A): seek, the end of the file is the end, a dropped connection goes on from the
  byte where it stopped (the seek of `software/karabas_audius.spg` 1.2.0);
- [#9](https://git.alexkorochinskiy.ru/alex/ZIFI32--ESP32-/pulls/9): the spectrum of the whole sound for
  the analyzers of the players (`AUDIO_GET_VIS`, 0x9B: 16 bands and the L / R peaks, before the
  volumes; off while no player asks): the analyzers of `ESPPLAY.WMF` 1.3.0 and
  `software/karabas_audius.spg` 1.3.0.

#9 is still open; its code is in the release, with the spectrum during a GET added by Alex.

The same fixes for the tslabs firmware are upstream PRs [tslabs/zx-evo#94](https://github.com/tslabs/zx-evo/pull/94),
[#96](https://github.com/tslabs/zx-evo/pull/96), [#97](https://github.com/tslabs/zx-evo/pull/97) and
[#98](https://github.com/tslabs/zx-evo/pull/98) (the previous build here,
[andykarpov/zx-evo `karabas/esp32-release`](https://github.com/andykarpov/zx-evo/tree/karabas/esp32-release)).
The SMB client (libsmb2, LGPL-2.1) is no longer in the firmware: it is in the module of the plugin.

Before flashing it over an older build:

- The partition table changed: `fat` 7 MB, `tsf` 5 MB and `oplrom` 2 MB, where the older one had
  `spiffs` and an 8 MB `fat`. What the older `fat` / `spiffs` held is lost. Save the whole flash first
  if needed: `esptool --chip esp32s3 -p <port> read-flash 0 0x1000000 backup.bin`.
- The player commands of the ESP changed (XM / MOD / S3M). Take the matching files from `software/`:
  - `wc.zip`: Wild Commander with the plugins for tracker music and pictures (below).
  - `gopher_esp32.spg`: the Gopher browser, a binary patch of its 2026-04-27 build (the author has
    not published the sources). Patched: the new player codes, the file size taken by GOPHER_GET, a
    longer wait after a DMA read.

## TS-Conf: Wild Commander (software/wc.zip)

`software/wc.zip` is [Wild Commander Improved](https://github.com/andrewinsidelazarev/Wild-Commander-Improved)
v1.11i of 2026-12-11 (Andrew Lazarev, MIT) with the plugins of the Karabas boards. Unpack it into the
root of SD card #2: `boot.$C` and the folder `WC`. Unpacking replaces `WC/wc.ini`: if you changed
yours, keep it (save it before, put it back after) and add the lines below by hand. `KARABAS.TXT` in it lists what was added. `software/wc/make_wc_zip.py` makes the
zip from the releases listed in `software/wc/wc.json`, each pinned by its sha256.

Added to the plugins of WC Improved (`[PLUGINS]` of `WC/wc.ini`, right after `PLM.WMF`):

| Plugin | What | Files |
|---|---|---|
| `ESPPLAY.WMF` 1.5.0i | audio and tracker player on the ESP32 (Mini G), [andykarpov/espplay-wmf](https://github.com/andykarpov/espplay-wmf) | `.mp3`, `.wav`, `.ogg`, `.flac`, `.aac`, `.m4a`, `.m3u`, `.pls`, `.xm`, `.xmz`, `.s3m`, `.mod` |
| `MOONPLAY.WMF` | MoonSound Player by Dimon v0.01: MoonBlaster on the OPL4 | `.mfm`, `.mwm` |
| `VGMPLAY.WMF` | VGM player, Alex Korochinskiy, [VGMPLAY.WMF](https://git.alexkorochinskiy.ru/alex/VGMPLAY.WMF) v0.9.03-beta | `.vgm`, `.vgz` |
| `SMBVFS.WMF` | the SD card as an SMB share over the ESP32 (Mini G), Alex Korochinskiy, [SAMBA-Server](https://git.alexkorochinskiy.ru/alex/SAMBA-Server) 86307a0 (MIT; libsmb2, LGPL-2.1: `WC/LICENSES`) | F10 menu |

`FTVIEW.WMF` of WC Improved is replaced by FTVIEW 1.2.1i
([andykarpov/ftview-wmf](https://github.com/andykarpov/ftview-wmf)): the same viewer with the sound of an
AVI on the ESP32 and the FT812 mode option.

The release of WC Improved of 2026-12-11 already has the work of KOSHI's WC 1.11 brought over from
this project: the plugin API of `#6026` and function 82 (the progress bar of a play list) in `boot.$C`,
Wild Player 1.92 (`WPLAYER.WMF`: KOSHI's 1.91 + MTC containers, FM bars for TFC; its play list goes
forward unless `wc.ini` gives another `-mode=`), TAPM 0.69 and TR-DOS Mounter 1.65 (QC 3.20, the boot
page by the memory size, the RS-232 drives below). A `wc.ini` line without options gives the plugin
no options now (before, it got those of the line above).

`GSPLAYER.WMF` is newer than that release (pull request #16 there, not merged yet): KOSHI's Sound
Player 0.998 (MOD, WAV, MP3 on the GS, MIDI, DMM). Its MIDI goes out through the first AY
(`-midi_chip=1` in `wc.ini`): the MIDI out of the Karabas boards is on port A of the first chip. F1 in
the player switches the chip too.

A file type goes to the first plugin of `[PLUGINS]` that lists it: that is why the lines above stand
before `GSPLAYER.WMF` and `WPLAYER.WMF` (MP3, WAV, M3U, MOD, MFM, MWM) and before `FTVIEW.WMF` (XM, XMZ).
WC takes at most 32 plugins, and the zip has 31 lines: one more fits (or switch plugins on and off with
"WC Setup" in F10). On a Karabas Go or Mini (no ESP32) remove `ESPPLAY.WMF` and `SMBVFS.WMF`, so that
MP3, WAV and MOD go to the GS and AY players again (XM then goes to `FTVIEW.WMF`, which needs the ESP32
too).

### FTVIEW.WMF: pictures and video on the FT812

`.jpg`, `.png`, `.dls` (an FT812 display list), `.dxp` and `.avi`. An MJPEG `.avi` plays frame by frame
with a panel (progress bar, time, where the sound goes: `GS`, `ESP` or `FT812`):
- Space pause, Left / Right seek 10 s, Home from the start, Enter the list of the videos of the folder,
  PgDn / PgUp next / previous file, Esc back to WC.
- The sound: PCM 8 bit mono on the General Sound; else, with the ESP32 firmware above, on the ESP:
  IMA ADPCM, PCM 8 / 16 bit, A-law, u-law, mono or stereo; else PCM 8 bit on the FT812. Any other video
  (other sound, 23.976 fps, a frame over about 229 000 points such as 640x360) is played by the FT812
  itself, without seek. `ftconv` of ftview-wmf converts a video for it (`--audio esp` for the ESP).
- The FT812 mode: `FTVIEW.WMF -mode=N` in `WC/wc.ini`. The `wc.ini` of the zip has `-mode=3`
  (800x600 at 40 MHz: every monitor takes it, and the FT812 runs within its data sheet); without the
  option the mode is 7 (1024x768 at 64 MHz). The table is in the manual of ftview-wmf.
- `.xm` / `.xmz` on the ESP32 when it stands before `ESPPLAY.WMF` in `[PLUGINS]` (in the zip it does not).

### MOUNTER.WMF: TR-DOS on images (TRD, SCL)

Enter on a `.trd` or `.scl` opens TR-DOS Mounter: choose the drive (A..D) and OK, and the machine starts
with the image on that drive (the `-memory=` and `-cpu=` options of `MOUNTER.WMF` in `WC/wc.ini`). An SCL
is unpacked into a RAM disk; a TRD stays on the SD card and TR-DOS writes go into it. The F10 menu has
the mounter without a file: `<Mount RS-232>` and `<Dismount Drive>`.

Drives on the PC ("Mount RS-232"): TRD files of the PC on drives A..D, read and written sector by sector
over the core serial port of the board's USB (the second CDC port: `/dev/serial/by-id/usb-Karabas_Go_*-if02`
on Linux, the second COM port on Windows). On the PC run `rs232mnt.py` of
[karabas-go-tools](https://github.com/andykarpov/karabas-go-tools) (`rs232mnt/`, pull request #30 there, not merged yet; Python 3, on Windows
also `pip install pyserial`):

    python3 rs232mnt.py -a game.trd [-b other.trd ...] [-ro] [-log]

then in WC: F10, TR-DOS Mounter, `<Mount RS-232>`, the drive, OK. `-ro` keeps the
files unchanged. Writes need the TS-Conf core of 26121001 or later: before it the RS-232 transmitter
did not wait for the USB queue, and saved sectors lost bytes (reads were fine).

### ESPPLAY.WMF: the audio player (Mini G)

Plays MP3, WAV, Ogg Vorbis, FLAC, AAC and M4A, play lists (M3U, M3U8, PLS) and internet radio from
them, and tracker modules (XM, XMZ, S3M, MOD), on the ESP32-S3 of the Mini G shield, with a spectrum
analyzer (16 bars) and L / R meters of the whole sound of the ESP. It needs the ESP firmware of `firmware/esp32-s3/` above; without it, the
plugin says that the ESP has no player.

- Enter on a `.mp3`, `.wav`, `.ogg`, `.flac`, `.aac`, `.m4a`, `.m3u`, `.m3u8`, `.pls`, `.xm`, `.xmz`,
  `.s3m` or `.mod` file plays it.
- A play list plays its entries (paths relative to the list); an `http://` / `https://` entry is read
  by the ESP over Wi-Fi: a file of known size (an MP3 on a web server) plays with its length and seek
  (HTTP Range; a server without ranges plays it without seek), a stream without a size is a radio
  station. If the ESP is not on Wi-Fi, the plugin joins the network
  saved by `gopher_esp32.spg` (`[zifi32]` `ssid=` / `password=` of `/zifi/gopher.ini`).
- Keys:
  - Space: next file (in a play list: next entry);
  - P: previous file (entry);
  - arrows left / right: seek 10 s;
  - S: pause;
  - +/- or arrows up / down: volume;
  - A: the spectrum analyzer on / off (needs the firmware above of 2026-12-02; an older one: no analyzer);
  - Esc: back to WC.
- Up to FLAC 48 kHz / 24 bit. The stock WC read the card at about 270 KB/s, and FLAC 96 kHz / 24 bit
  stuttered there.
- Modules (the work of `XMPLAY.WMF` of Alex Korochinskiy, which the zip no longer has) need the ESP
  firmware of 2026-12-08 or newer (its stream loaders of XM and MOD); with the one of 2026-12-22 XMZ and
  S3M are streamed too, so bigger ones fit. The window shows the song name,
  the tracker, channels / instruments / patterns, then the position, pattern, row, BPM, the time and
  the length of the song. One pass of the song, then the next file; S pauses; no seek or volume (the
  tracker of the ESP has none for the Z80). A module too big for the memory of the ESP (a 3.3 MB XM of
  32 channels) shows `Too big for ESP32` and the next file starts.

### VGMPLAY.WMF: the VGM player

Plays VGM / VGZ on the sound chips of the TS-Conf core: OPL2 / OPL3 and the FM part of the OPL4, the
wave part of the OPL4 (ZXM-MoonSound ports #7E / #7F), AY / YM. Based on
[demyanenko-d/VGMPLAY.WMF](https://github.com/demyanenko-d/VGMPLAY.WMF). OPL3 VGMs were checked on the
Mini G; OPL4 VGMs were not checked yet.

### MOONPLAY.WMF: the MoonBlaster player

Plays MoonBlaster `.mfm` (FM) and `.mwm` (wave) modules on the OPL4 of the TS-Conf core. Its source and
licence were not found; the copy is the one of the SD card of our Mini G (checked under WC Improved on the Mini G).

### SMBVFS.WMF: the SD card over SMB (Mini G)

Start it from F10: it loads its server module into the ESP32 (firmware of `firmware/esp32-s3/` above)
and shows the address; on a PC open `\\<the address>\share`. It reads the network from
`/ZIFI/ZIFI.INI` in the root of the SD card (see the
[README](https://git.alexkorochinskiy.ru/alex/SAMBA-Server) of SAMBA-Server). It needs Wild Commander
Improved: its file calls go through `FILEX.WMF`.

### For the classic Wild Commander 1.09..1.11

The plugins for the stock WC (no FILEX API) are kept in their repositories:
- ESPPLAY 1.3.0: [espplay-wmf `legacy`](https://github.com/andykarpov/espplay-wmf/tree/legacy),
  [release v1.3.0](https://github.com/andykarpov/espplay-wmf/releases/tag/v1.3.0);
- FTVIEW32 1.1.1 (the FTVIEW of Alex Korochinskiy with the AVI player, its own SD reader):
  [ftview-wmf `legacy`](https://github.com/andykarpov/ftview-wmf/tree/legacy),
  [release v1.1.1](https://github.com/andykarpov/ftview-wmf/releases/tag/v1.1.1);
- FTVIEW of Alex Korochinskiy without XM: [alex/ftview](https://git.alexkorochinskiy.ru/alex/ftview);
- XMPLAY of Alex Korochinskiy: [alex/xmplayer](https://git.alexkorochinskiy.ru/alex/xmplayer);
- `VGMPLAY.WMF` and `MOONPLAY.WMF` of the zip run under the stock WC as well; `SMBVFS.WMF` does not.

## TS-Conf: the Gopher browser karabas_gopher.spg

`software/karabas_gopher.spg` is our own Gopher browser for TS-Conf, version 1.2
([sources and releases](https://github.com/andykarpov/karabas-gopher)). Copy it to the SD card and start it from
Wild Commander. It works with ZiFi32 (any firmware; tracker music needs the 0.6.4 firmware above),
with the ESP8266 ZiFi (AT firmware, set up by the boot core) or over USB serial; it downloads files
into `/downloads/YYYY_MM_DD/` (file times from the board clock), plays PT3, PT2, STC and ASC on the AY, MOD on the General Sound, XM / S3M on ZiFi32 in the
background, and shows `.scr`, multicolour, gigascreen and `.bmp` pictures (S = slide show).
Settings and bookmarks live in `/zifi/gopher.ini` and `/zifi/bookmarks.txt`.

## TS-Conf: the Audius client karabas_audius.spg (Mini G)

`software/karabas_audius.spg` is our unofficial client of the music service [Audius](https://audius.co)
for TS-Conf, version 1.6.0 ([sources, releases and the keys](https://github.com/andykarpov/karabas-audius)).
It shows the trending tracks (week, month, all time, by genre), searches (Latin and Cyrillic), lists
the tracks of an artist and plays the tracks with seek, with the cover of the track played and a
spectrum analyzer under it. The picture is on the FT812 (640x480),
the network and the sound are on the ESP32-S3; with the firmware above the ESP also decodes the
covers (an ELF module of the app, by Alex Korochinskiy) and loads the stream addresses and the covers
in the background (async HTTP): the analyzer, pause, volume and seek go on meanwhile. Every coprocessor list is read
back from the FT812 before it runs, and the screen is drawn again after a fault.

- It needs the ESP firmware of `firmware/esp32-s3/` above (2026-11-30 or newer). With older builds,
  part of the Audius hosts do not open, and nothing loads while a track plays. Seek needs the third
  build of 2026-11-30 (`AUDIO_URL_FILE`); with an older one the seek buttons are grey. The spectrum
  analyzer needs the build of 2026-12-02 (`AUDIO_GET_VIS`); with an older one there is none. With
  the build of 2026-12-06 the ESP decodes the covers and the analyzer goes on while a list or a cover
  loads; with an older one the FT812 decodes them and the bars fall meanwhile. With the build of
  2026-12-08 the stream addresses and the covers load in the background (async HTTP), and pause,
  volume and seek answer while they load.
- The covers on the ESP need the TS-Conf core of 2026-11-26 or newer (the ESP_CS completion latch,
  as Doom).
- It joins the network of `/zifi/gopher.ini` (`[zifi32]` `ssid=` / `password=`, written by the
  Gopher browser) on SD card #1 or #2.
- Copy it to the SD card and start it from Wild Commander.
- Keys:
  - F1 / F2 / F3: trending, search, genres;
  - Enter: play;
  - Tab: the playing screen;
  - Space: pause;
  - +/-: volume;
  - Left / Right: 10 s back / on (Shift: a minute), Home: the start of the track;
  - Ctrl + Left / Right: previous / next track;
  - A: the artist's tracks;
  - F5: start the FT812 picture again (the sound goes on);
  - T: the period of the trending;
  - Esc: back.
- Using it means using the Audius API: see the [Audius API Terms](https://audius.co/legal/api-terms)
  and [Privacy Policy](https://audius.co/legal/privacy-policy).

## Mini rev.C, D, F: the FT812 clock mod

The cores that use the FT812 (boot, tsconf) need the hardware mod of
[docs/mini/revF_mod.md](mini/revF_mod.md) on the Mini boards before rev.G.

## Mini G rev.G2: the SDRAM ~CS mod

On rev.G2 the SDRAM ~CS has to be tied to GND by hand, otherwise no core that uses the SDRAM works:
[docs/mini/revG2_mod.md](mini/revG2_mod.md).
