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

The firmware in `firmware/esp32-s3/` (2026-12-08) is ZiFi32 of the fork of Alex Korochinskiy
([git.alexkorochinskiy.ru/alex/ZIFI32--ESP32-](https://git.alexkorochinskiy.ru/alex/ZIFI32--ESP32-),
based on tslabs/zx-evo `pentevo/esp32`), his `2026.12.08-xm-duration`: `main`
[c056ba8](https://git.alexkorochinskiy.ru/alex/ZIFI32--ESP32-/src/commit/c056ba8) with the code of our
PRs #1-#9, built by its `tools/build_release.py` (ESP-IDF v6.1, the Doom options, logs: errors only;
his `firmware/` holds the older 2026.12.07-smb-abi1 build). The partition table is the same.
New against 2026.12.06-ft:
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
  `software/ESPPLAY.WMF` (MP3, WAV, Ogg Vorbis, FLAC, AAC / M4A, also HE-AAC) and internet radio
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
  volumes; off while no player asks): the analyzers of `software/ESPPLAY.WMF` 1.3.0 and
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
  - `XMPLAY.WMF` and `FTVIEW.WMF`: the Wild Commander plugins for tracker music and pictures (below).
  - `gopher_esp32.spg`: the Gopher browser, a binary patch of its 2026-04-27 build (the author has
    not published the sources). Patched: the new player codes, the file size taken by GOPHER_GET, a
    longer wait after a DMA read.

## TS-Conf: the VGM player VGMPLAY.WMF

`software/VGMPLAY.WMF` is a Wild Commander plugin that plays VGM / VGZ on the sound chips of the
TS-Conf core:
- OPL2 / OPL3 and the FM part of the OPL4;
- the wave part of the OPL4 (ZXM-MoonSound ports #7E / #7F);
- AY / YM.

It is version v0.9.03-beta of Alex Korochinskiy
([git.alexkorochinskiy.ru/alex/VGMPLAY.WMF](https://git.alexkorochinskiy.ru/alex/VGMPLAY.WMF)), based on
[demyanenko-d/VGMPLAY.WMF](https://github.com/demyanenko-d/VGMPLAY.WMF). Copy it into the `WC` folder.
OPL3 VGMs were checked on the Mini G; OPL4 VGMs were not checked yet.

## TS-Conf: the tracker player XMPLAY.WMF and the viewer FTVIEW.WMF (Mini G)

Both are Wild Commander plugins of Alex Korochinskiy; copy them into the `WC` folder of SD card #2.

`software/XMPLAY.WMF`
([git.alexkorochinskiy.ru/alex/xmplayer](https://git.alexkorochinskiy.ru/alex/xmplayer), 168d6a7) plays
`.xm`, `.xmz` (gzipped XM) and `.s3m` on the ESP32-S3 (the firmware of `firmware/esp32-s3/` above):
the Z80 sends the file, the ESP plays it. A window shows the file, the state, the pattern, the row,
the BPM, the time and a progress bar; at the end of a module the next file of the folder starts.
- Keys:
  - PgDn, Enter: next file;
  - PgUp: previous file;
  - Esc: stop and back to WC;
  - Space: back to WC, the music goes on playing.
- `XMPLAY.WMF -stoponerror=1` in `WC/wc.ini`: stop on a module the ESP can not play, instead of going
  to the next file (to find the bad file of a collection).

`software/FTVIEW.WMF` ([git.alexkorochinskiy.ru/alex/ftview](https://git.alexkorochinskiy.ru/alex/ftview),
461f44d) shows pictures and video on the FT812: `.jpg`, `.png`, `.dls` (an FT812 display list), `.dxp`
and `.avi` (full screen, with sound). Keys: PgDn / PgUp next / previous file, Esc back to WC.
An `.avi` can not be left with a key (a known limit of the plugin): reset the machine.

This FTVIEW no longer plays XM: the older FTVIEW of this folder (and the one of tslabs) registered
`.xm` / `.xmz` too, and Wild Commander gives an extension to one plugin only. Do not keep the older
FTVIEW next to XMPLAY.

## TS-Conf: the viewer FTVIEW32.WMF with the AVI player (Mini G)

`software/FTVIEW32.WMF` is the FTVIEW of Alex Korochinskiy above with the AVI player of
[Wild Commander Improved](https://github.com/andrewinsidelazarev/Wild-Commander-Improved) taken over
for the stock Wild Commander 1.11, version 1.0.0
([sources, releases and the manual](https://github.com/andykarpov/ftview-wmf)).
- An MJPEG `.avi` plays frame by frame with a panel (progress bar, time), pause, seek and restart:
  Space pause, Left / Right seek, Home from the start, Esc back to WC.
- The sound: PCM 8 bit on General Sound; IMA ADPCM, PCM 16 bit, A-law, u-law on the ESP32-S3 (the
  firmware of `firmware/esp32-s3/` above). A video it can not play so (other sound, 23.976 fps, a
  frame over about 229 000 points such as 640x360) is played by the FT812 as before, without seek;
  Esc leaves it now.
- The FT812 runs 800x600 at 40 MHz by default (1024x768 at 64 MHz of the FTVIEW above gives green
  and magenta specks on the Mini G). Another mode: `FTVIEW32.WMF -mode=N` in `WC/wc.ini`, N a mode of
  the FT812 SDK (the table in the manual).
- Pictures (`.jpg`, `.png`, `.dls`, `.dxp`) as in the FTVIEW above.

It registers the same extensions as `FTVIEW.WMF`: copy it into the `WC` folder of SD card #2 and put
`FTVIEW32.WMF` instead of `FTVIEW.WMF` into the `[PLUGINS]` of `WC/wc.ini` (only one of the two).

## TS-Conf: the audio player ESPPLAY.WMF (Mini G)

`software/ESPPLAY.WMF` is a Wild Commander plugin that plays MP3, WAV, Ogg Vorbis, FLAC, AAC and M4A,
play lists (M3U, M3U8, PLS) and internet radio from them on the ESP32-S3 of the Mini G shield,
version 1.3.0
([sources, releases and the manual](https://github.com/andykarpov/espplay-wmf)), with a spectrum
analyzer (16 bars) and L / R meters of the whole sound of the ESP. It needs the
ESP firmware of `firmware/esp32-s3/` above. Without it, the plugin says that the ESP has no player.

- Copy it into the `WC` folder of SD card #2.
- Add `ESPPLAY.WMF` at the top of the `[PLUGINS]` section of `WC/wc.ini`, before other plugins
  that open MP3 or WAV (`GSPLAYER.WMF`).
- Enter on a `.mp3`, `.wav`, `.ogg`, `.flac`, `.aac`, `.m4a`, `.m3u`, `.m3u8` or `.pls` file plays it.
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
- Up to FLAC 48 kHz / 24 bit. WC reads the card at about 270 KB/s, so FLAC 96 kHz / 24 bit stutters.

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
