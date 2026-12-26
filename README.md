# Karabas Go, Mini, Mini G

English | [Русский](README.ru.md)

Spartan-6 based devboards to emulate different retro-computers: Karabas Go and Karabas Mini /
Mini G. This repository has what goes onto the SD card and the boards (the cores, the
firmware), the hardware documents (schematics, BOMs, gerbers) and the 3D enclosures of all of
them. (The Mini used to have its own repository, [karabas-mini](https://github.com/andykarpov/karabas-mini), archived now.)

[![Creative Commons License](https://i.creativecommons.org/l/by-nc-sa/4.0/88x31.png)](http://creativecommons.org/licenses/by-nc-sa/4.0/)

The hardware design and documentation are licensed under [Creative Commons Attribution-NonCommercial-ShareAlike 4.0 International](http://creativecommons.org/licenses/by-nc-sa/4.0/).

FPGA cores, the firmware and other software parts are licensed by their own licenses.

## Getting started

[docs/howto.md](docs/howto.md): the cores of `cores/` to the root of SD card #1 (one `.kg` file
per core for every board), the firmware of the board from `firmware/`:

| Board | Firmware |
| --- | --- |
| Karabas Go | `firmware/karabas_go.uf2` |
| Karabas Mini, rev.C .. rev.F3 | `firmware/karabas_mini.uf2` |
| Karabas Mini G, rev.G / G2 | `firmware/karabas_minig.uf2` |

The `.kg` cores need the firmware 26110415 or later; an older firmware stops with "Boot file not
found".

No picture after the board is built: the core browser `boot.kg` keeps its code and screen in
the SRAM and does not start with a faulty SRAM line. Rename `boot.kg` to `boot_old.kg` and copy
`boardtest.kg` to `boot.kg`: the board test then starts at power on and names what is wrong
(SRAM / SDRAM lines, SD cards, RTC and so on; Ctrl+Alt+Backspace starts it again). Rename the
files back afterwards (with a card reader, or over the USB mass storage of the board).

[Karabas Flasher](https://github.com/xdemax/kgff) (kgff, by xdemax, MIT; Windows, Linux, macOS)
does it in one window: it downloads the firmware and the cores of this repository, flashes the
RP2040 firmware, replaces the `.kg` cores on SD card #1 (the old ones go to a backup folder),
copies extra content (ROMs, disk images) and finds the board model by `AT+KARABAS=version`.
Core updates need the firmware of 2026-10-18 or later: if unsure, update the firmware alone first.

### esxDOS 0.9.0 on SD card #2

The Karabas Pro (Profi) and ZX-Uno cores since build 26112002 have the
[esxDOS 0.9.0](https://www.esxdos.org/) ROM of their DivMMC. This ROM checks the version of
`SYS/ESXDOS.SYS` and does not start with the system files of 0.8.x, so update SD card #2 together
with these cores:

- copy the `SYS` and `BIN` folders of [esxdos090.zip](https://www.esxdos.org/files/esxdos090.zip)
  to the root of SD card #2 (the system commands are in `SYS/BIN` now; their old copies in `BIN`
  are not used any more);
- long file names: take the new `SYS/CONFIG/ESXDOS.CFG` or add the line `LFN=1` to yours;
- ZX Next on the same card: replace `machines/next/ESXMMC.BIN` with `ROMS/esxdos-0.9.0-divmmc.bin`
  of the archive, renamed to `ESXMMC.BIN` (the Next machines with DivMMC need the same version as
  `SYS`);
- `NMI.SYS` / `RTC.SYS` made for older esxDOS versions must be rebuilt for the new addresses
  ($2000 / $2F00). For the [Long Filename Browser](https://spectrumcomputing.co.uk/forums/viewtopic.php?f=9&t=2553)
  of Bob Fossil (`.browse`, `BROWSE.BIN` 1.01) there is an updated `NMI.SYS` by its author:
  [software/esxdos/NMI.SYS](software/esxdos/NMI.SYS), copy it to `SYS` of SD card #2 (checked on
  Mini G with Profi and ZX-Uno);
- the clock: [software/esxdos/RTC.SYS](software/esxdos/RTC.SYS) is the RTC.SYS of ZX Next (DS1307 on the
  I2C ports 103B / 113B) moved to $2F00 for 0.9.0; copy it to `SYS` of SD card #2. It works with the
  cores Karabas Pro (Profi) 26112103 and ZX-Uno 26112102 or later (they have these ports); with an older core `.date` gives an error, without `RTC.SYS` it says
  "No SYS";
- the ROM itself is in the `.kg` files: do not flash it with the `FLASHERS` tapes of the archive.

## Layout

| Path | What |
| --- | --- |
| `cores/` | the cores, `*.kg` (one file for all the boards) |
| `firmware/` | the RP2040 firmware of each board; `esp32-s3/` the ESP32-S3 of the Mini G shield |
| `software/` | extra files for the cores (`TBBLUE.FW` of ZX Next, `esxdos/NMI.SYS` of the Bob Fossil browser, `esxdos/RTC.SYS`, plugins, the Gopher browsers `karabas_gopher.spg` and `gopher_esp32.spg` for TS-Conf, `wc.zip` Wild Commander Improved with the plugins of the boards (`wc/make_wc_zip.py` makes it), `unicard/` the Unicard Manager of the Sharp MZ core) |
| `docs/go/`, `docs/mini/` | schematics (PDF), interactive BOMs, [FPGA continuity maps](#fpga-continuity-maps), renders; `docs/mini/revF_mod.md` the FT812 clock mod of Mini rev.C, D, F; `docs/mini/revG2_mod.md` the SDRAM ~CS mod of rev.G2 |
| `pcb/go/`, `pcb/mini/` | gerbers of each revision, `PCB_CHANGELOG.md` |
| `case/go/`, `case/mini/` | 3D enclosure models |

## The boards

### Karabas Go

- A 25k LE's Spartan-6 FPGA
- RP2040 MCU
- 4x USB Ports
- 2x 2MB 10ns SRAM chips
- 32MB SDRAM chip
- VGA 8:8:8 output
- On-board FT812 video processor
- 16-bit audio DAC
- SAM2695 midi synth
- 2x Sega/Atari compatible DB9 joystick ports
- CF card
- 2x microSD cards
- Tape In/Out interface
- FDD port
- Buzzer
- DS3221 RTC
- 1kB EEPROM
- ESP8266 Wi-Fi module

The latest PCB revision is Rev.B4 ([changelog](pcb/go/PCB_CHANGELOG.md)). Rev.B4 could be a bit
incompatible with the 3D enclosure models: its microSD cards are shifted a bit forward.
PCB sources: [karabas-go-pcb](https://github.com/andykarpov/karabas-go-pcb).
Floppy disk change (DSKCHG) hotfix for all revisions: [Hotfix-DSKCHG](https://github.com/andykarpov/karabas-go-pcb/blob/master/Hotfix-DSKCHG.md).

![image](docs/go/karabas-go-top.png)

![image](docs/go/karabas-go-bot.png)

### Karabas Mini / Mini G

- A 25k LE's Spartan-6 FPGA
- RP2040 MCU
- 4x USB Ports
- 2x 2MB 10ns SRAM chips
- 32MB SDRAM chip
- DVI output
- On-board FT812 video processor
- SAM2695 midi synth
- 2x microSD cards
- Tape In/Out interface
- DS3221 RTC
- 1kB EEPROM
- ESP8266 Wi-Fi module
- uBUS expansion connector
- ESP32-S3 as VDAC32 mcu
- CF card

The latest stable PCB revision is Rev.G ([changelog](pcb/mini/PCB_CHANGELOG.md)). Rev.C, D and F
need a small [HW mod](docs/mini/revF_mod.md) for the cores that use the FT812. Rev.G2 needs the
[SDRAM ~CS mod](docs/mini/revG2_mod.md), without it no core that uses the SDRAM works.
PCB sources: [karabas-mini-pcb](https://github.com/andykarpov/karabas-mini-pcb).

![image](docs/mini/karabas-mini-top.png)

![image](docs/mini/karabas-mini-bot.png)

Shield with CF card and ESP32-S3 for rev.G (2nd floor):

![image](docs/mini/karabas-mini-shield-v4-top.png)

![image](docs/mini/karabas-mini-shield-v4-bot.png)

Shield for the v4 shield with a dot matrix display (3rd floor):

![image](docs/mini/karabas-mini-shield-v4-disp-top.png)

![image](docs/mini/karabas-mini-shield-v4-disp-bot.png)

### FPGA continuity maps

For those who solder the Spartan-6 by hand: the pads to probe with a multimeter after soldering it,
before the other parts ([how to do it](https://github.com/andykarpov/karabas-megabuzz/blob/master/HOWTO.en.md#checking-the-spartan-with-a-multimeter)). They are highlighted in the interactive BOMs and
marked in red on the PNG maps.

Karabas Go:

| Revision | ibom | Top | Bottom |
| --- | --- | --- | --- |
| A | [ibom](docs/go/karabas-go-revA-ibom.html) | [PNG](docs/go/karabas-go-revA-top-map.png) | [PNG](docs/go/karabas-go-revA-bottom-map.png) |
| B | [ibom](docs/go/karabas-go-revB-ibom.html) | [PNG](docs/go/karabas-go-revB-top-map.png) | [PNG](docs/go/karabas-go-revB-bottom-map.png) |
| B1 | [ibom](docs/go/karabas-go-revB1-ibom.html) | [PNG](docs/go/karabas-go-revB1-top-map.png) | [PNG](docs/go/karabas-go-revB1-bottom-map.png) |
| B2 | [ibom](docs/go/karabas-go-revB2-ibom.html) | [PNG](docs/go/karabas-go-revB2-top-map.png) | [PNG](docs/go/karabas-go-revB2-bottom-map.png) |
| B3 | [ibom](docs/go/karabas-go-revB3-ibom.html) | [PNG](docs/go/karabas-go-revB3-top-map.png) | [PNG](docs/go/karabas-go-revB3-bottom-map.png) |
| B4 | [ibom](docs/go/karabas-go-revB4-ibom.html) | [PNG](docs/go/karabas-go-revB4-top-map.png) | [PNG](docs/go/karabas-go-revB4-bottom-map.png) |
| C dev | [ibom](docs/go/karabas-go-revCdev-ibom.html) | [PNG](docs/go/karabas-go-revCdev-top-map.png) | [PNG](docs/go/karabas-go-revCdev-bottom-map.png) |

Karabas Mini / Mini G:

| Revision | ibom | Top | Bottom |
| --- | --- | --- | --- |
| C | [ibom](docs/mini/karabas-mini-revC-ibom.html) | [PNG](docs/mini/karabas-mini-revC-top-map.png) | [PNG](docs/mini/karabas-mini-revC-bottom-map.png) |
| D | [ibom](docs/mini/karabas-mini-revD-ibom.html) | [PNG](docs/mini/karabas-mini-revD-top-map.png) | [PNG](docs/mini/karabas-mini-revD-bottom-map.png) |
| F, F1 | [ibom](docs/mini/karabas-mini-revF-ibom.html) | [PNG](docs/mini/karabas-mini-revF-top-map.png) | [PNG](docs/mini/karabas-mini-revF-bottom-map.png) |
| F3 | [ibom](docs/mini/karabas-mini-revF3-ibom.html) | [PNG](docs/mini/karabas-mini-revF3-top-map.png) | [PNG](docs/mini/karabas-mini-revF3-bottom-map.png) |
| G | [ibom](docs/mini/karabas-mini-revG-ibom.html) | [PNG](docs/mini/karabas-mini-revG-top-map.png) | [PNG](docs/mini/karabas-mini-revG-bottom-map.png) |
| G2 | [ibom](docs/mini/karabas-mini-revG2-ibom.html) | [PNG](docs/mini/karabas-mini-revG2-top-map.png) | [PNG](docs/mini/karabas-mini-revG2-bottom-map.png) |
| G3 | [ibom](docs/mini/karabas-mini-revG3-ibom.html) | [PNG](docs/mini/karabas-mini-revG3-top-map.png) | [PNG](docs/mini/karabas-mini-revG3-bottom-map.png) |

## Sources

FPGA cores:

- Boot Menu Core: https://github.com/andykarpov/karabas-go-core-menu
- Karabas Board Test Core (the test of every part of the board: SRAM / SDRAM in hardware, SD cards, CF, FT812, Wi-Fi, sound, video, input; Auto and Loop runs; in place of the old Test and SDRAM test cores): https://github.com/andykarpov/karabas-go-core-boardtest
- Karabas ESP Flash Core (writes ESP8266 NonOS AT 1.7.6 into the Wi-Fi module of the board through its ROM loader, no PC needed: ROM loader at 115200 or the esptool stub at 921600 with MD5 check; Mini G needs one GPIO0 wire, pictures in its README): https://github.com/andykarpov/karabas-go-core-espflash
- TS-Conf Core: https://github.com/andykarpov/karabas-go-core-tsconf
- ZX Spectrum Next Core: https://github.com/andykarpov/karabas-go-core-next
- Karabas Pro Core: https://github.com/andykarpov/karabas-go-core-profi
- ZX-Uno Core (with General Sound and OPL3): https://github.com/andykarpov/karabas-go-core-zxuno
- PCXT Core: https://github.com/andykarpov/karabas-go-core-pcxt
- NES Core: https://github.com/andykarpov/karabas-go-core-nes
- SNES Core: https://github.com/andykarpov/karabas-go-core-snes
- Sega Mega Drive / Genesis Core: https://github.com/andykarpov/karabas-go-core-sega
- Radio-86RK family Core (RK86, Mikrosha, Apogey, Partner, Mikro-80): https://github.com/andykarpov/karabas-go-core-rk
- Alf Core: https://github.com/andykarpov/karabas-go-core-alf
- MSX1 Core: https://github.com/andykarpov/karabas-go-core-msx
- MSX2 / MSX2+ Core: https://github.com/andykarpov/karabas-go-core-msx2
- ZX Evolution BaseConf Core: https://github.com/andykarpov/karabas-go-core-baseconf
- Pentagon-4096 Core (4 MB, all its video modes and BIOS ports, GS, OPL4, Nemo IDE): https://github.com/andykarpov/karabas-go-core-p4096
- PetersPlus Sprinter Sp2000 Core (BIOS 3.06, Estex DSS from HDD / floppy images, ACEX configurations incl. Thunder in the Deep): https://github.com/andykarpov/karabas-go-core-sprinter
- UKNC (MC-0511) Core: https://github.com/andykarpov/karabas-go-core-uknc
- Orion-128 Core: https://github.com/andykarpov/karabas-go-core-orion128
- Orion-PRO Core: https://github.com/andykarpov/karabas-go-core-orionpro
- Specialist / Specialist-MX Core: https://github.com/andykarpov/karabas-go-core-specialist
- BK-0011M + AZBK Core: https://github.com/andykarpov/karabas-go-core-bk
- Atari ST / STE Core: https://github.com/andykarpov/karabas-go-core-atarist
- Sinclair QL Core: https://github.com/andykarpov/karabas-go-core-ql
- PDP-11/70 Core (fork of tsybulin/karabas-go-core-pdp2026): https://github.com/andykarpov/karabas-go-core-pdp2026
- Commodore VIC-20 Core: https://github.com/andykarpov/karabas-go-core-vic20
- Commodore 64 Core: https://github.com/xdemax/karabas-go-core-c64
- Apple Macintosh Plus Core: https://github.com/andykarpov/karabas-go-core-macplus
- Acorn Archimedes Core (RISC OS 3.11, needs your own ROM image): https://github.com/andykarpov/karabas-go-core-archie
- Apple //e Core: https://github.com/andykarpov/karabas-go-core-apple2
- Atari 2600 VCS Core: https://github.com/andykarpov/karabas-go-core-atari2600
- Atari 7800 ProSystem Core (the MiSTer k7800 core; .a78 cartridges, POKEY, optional BIOS file): https://github.com/andykarpov/karabas-go-core-atari7800
- Atari Lynx Core (the MiSTer AtariLynx core; .lnx cartridges with your own boot ROM, BS93 homebrew, screen rotation): https://github.com/andykarpov/karabas-go-core-lynx
- Atari 800XL Core: https://github.com/xdemax/karabas-go-core-atari800
- Music Player Core (MOD / XM / S3M / IT / PT3 / PT2 / STC, MP3 experimental; Go and Mini G): https://github.com/xdemax/karabas-go-core-player
- Cubic Player Core (an Open Cubic Player-like music player on a VexRiscv soft CPU: 67 formats, trackers on a 32-voice hardware mixer, OPL3 / AY / SID in the FPGA, MIDI on the SAM2695 or SF2, MP3 / FLAC / OGG; files from the SD2 card; Go only): https://github.com/Activator-RFG/karabas-cubic-player
- Amstrad CPC 464 / 664 / 6128 Core: https://github.com/andykarpov/karabas-go-core-cpc
- BBC Micro Model B / Master 128 Core: https://github.com/andykarpov/karabas-go-core-bbc
- Bandai WonderSwan / WonderSwan Color Core: https://github.com/andykarpov/karabas-go-core-wonderswan
- Agon Light / Console8 Core: https://github.com/andykarpov/karabas-go-core-agon
- term (xterm-256color terminal: telnet / SSH over the ESP8266, USB serial) Core: https://github.com/andykarpov/karabas-go-core-term
- VT100 (terminal on the USB serial port of the board, a getty on the PC) Core: https://github.com/andykarpov/karabas-go-core-vt100
- RC2014 (Z80, RomWBW / CP/M, SCM, BASIC; VT100 terminal or TMS9918) Core: https://github.com/andykarpov/karabas-go-core-rc2014
- V6Z80P+ (OSCA) Core: https://github.com/Caasper911/karabas-go-core-v6z80p
- QuadSpeccy Core (four Pentagon 128 on one screen): https://github.com/Caasper911/karabas-go-core-quadspeccy
- SpeccyWall / QuadSpeccyX4 Core (16 Pentagon 128 on one screen, a 4x4 wall at 1280x800): https://github.com/Caasper911/karabas-go-core-quadspeccyx4
- Pentagon 128 TimeMachine Core (Pentagon 128 with rewind: snapshots in SDRAM, Win+Left / Right, timeline panel): https://github.com/Caasper911/karabas-go-pentagon128_tm
- Uzebox Core (ATmega644 game console; .uze games, SNES pads, SD card or SD image): https://github.com/Caasper911/karabas-go-core-uzebox
- Doom Core (VexRiscv + doomgeneric; OPL3 / MIDI music, saves on the SD card): https://github.com/andykarpov/karabas-go-core-doom
- Heretic Core (made of the Doom core, only the game code changed): https://github.com/Caasper911/karabas-go-core-heretic
- Hexen Core (of the Doom core: bigger CPU cache, higher clock, hardware block copy, changed game code): https://github.com/Caasper911/karabas-go-core-hexen
- Quake Core (VexRiscv + hardware FPU, span drawer and polygon rasterizer in the FPGA; own pak0.pak on the SD card, saves on the SD card): https://github.com/Caasper911/karabas-go-core-quake
- CRISS CP/M Core (criss.radio.ru; network over the ESP8266): https://github.com/andykarpov/karabas-go-core-criss
- Gigatron TTL Core (the TTL microcomputer of Marcel van Kervinck and Walter Belgers; .gt1 programs from the SD card): https://github.com/andykarpov/karabas-go-core-gigatron
- Vector-06C Core (Вектор-06Ц: 3 MHz with the exact wait states, RAM disk, floppy .fdd, AY, tape .wav; 576p of the original frame): https://github.com/andykarpov/karabas-go-core-vector06c
- Ocean-240 Core (Океан-240.2: written from the schematic of the replica; 240.2 / Turbo / Test models, the RAM disk kept on the SD card, tape .wav, the serial port on USB): https://github.com/andykarpov/karabas-go-core-ocean240
- Sega Master System / Game Gear / SG-1000 / SC-3000 Core (the MiSTer core; FM sound, the SK-1100 keyboard, saves on the SD card; needs the firmware 26112702+): https://github.com/andykarpov/karabas-go-core-sms
- Game Boy / Game Boy Color Core (the MiSTer core; all mappers, saves and the MBC3 clock on the SD card, DMG palettes, GBC colour correction; 800x600): https://github.com/andykarpov/karabas-go-core-gameboy
- Colour Maximite Core (the original MMBasic 4.5 on a VexRiscv soft CPU; drive A: and an SD card image, the board clock, sound, the USB serial console; MMBasic © Geoff Graham): https://github.com/andykarpov/karabas-go-core-maximite
- FastTracker II Core (ft2-clone of 8bitbubsy on a VexRiscv soft CPU with a 64-voice RTL sound engine; Disk Op on the SD2 card, USB MIDI keyboard input; graphics CC BY-NC-SA 4.0): https://github.com/andykarpov/karabas-go-core-ft2
- DX7 x8 Core (eight Yamaha DX7 tone generators like the TX816: a bit-exact RTL FM engine of 128 six-operator voices, a VexRiscv soft CPU with the performance mixer, the voice editor and the bank librarian; USB MIDI keyboard, USB MIDI SysEx to a PC (MCU firmware 26120517+), reverb; MiniDexed voice banks and performances on the SD2 card): https://github.com/andykarpov/karabas-go-core-dx7
- Project Oberon Core (Wirth / Gutknecht, Revised Edition 2013: the RISC5 workstation, 1024x768 monochrome, mouse, the Oberon file system in an image on the SD card (`oberon-disk.zip` of its releases), RS-232 on USB): https://github.com/andykarpov/karabas-go-core-oberon
- SAM Coupé Core (the MiSTer core: 512 KB + 4 MB, turbo up to 24 MHz, two drives with MGT / IMG / EDSK images on the SD card, SAA1099, a free SID, mouse, MIDI out; ROM 3.0 built in with the permission of Dr Andy Wright): https://github.com/andykarpov/karabas-go-core-samcoupe
- Commander X16 Core (vinej/X16_Mister + the original VERA: 65C816 or 65C02 at 8 MHz, 2 MB banked RAM, YM2151 + PSG / PCM, the SD card in the board slot or as an image file, cartridges `.crt` / `.bin`, the NVRAM in a file, MIDI out; bring your own `rom.bin` of x16-rom in `/x16`): https://github.com/andykarpov/karabas-go-core-x16
- Sharp MZ Core (SharpMZ_MiSTer by Philip Smart and Alan Steremberg; two files: `sharpmz700.kg` MZ-700 / 800 / 1500 with two floppy drives, the Quick Disk and the Unicard (the SD card files of `software/unicard`, copy the folder to the root of the card), `sharpmz80.kg` MZ-80K / 80C / 80A / 1200 / 80B / 2000 with two floppy drives and tape images; the ROMs built in): https://github.com/andykarpov/karabas-go-core-sharpmz
- Linux Core (real Linux 6.12 with an MMU on a VexRiscv soft CPU: OpenSBI, buildroot with busybox, a text console on the screen (colour, UTF-8 with Cyrillic, us / ru keyboard layout by Ctrl+Shift) and on the USB serial port, the root file system in an image on the SD card, the board clock, programs on the disk image (mc, vim, nano, htop, tmux, links, curl with HTTPS, ssh), a network over the Wi-Fi module of the board (ESP8266); `linux.img` and `root.img` of the core release go to `/linux`): https://github.com/andykarpov/karabas-go-core-linux
- Nanomig AGA Core (an Amiga 1200: the AGA chipset, a 68020 (TG68K, no bitfield instructions), up to 2 MB Chip + 8 MB Fast RAM, ADF floppies, an HDF hard disk through the MiST IDE scheme (firmware 26120223+); bring your own Kickstart 3.1 as `/amiga/kick1200.rom`; Go: no physical floppy; Go and Mini not tested on a board yet): https://github.com/andykarpov/karabas-go-core-nanomig-aga
- Malvina Core (a machine of its own and its own new OS: a 68000 CPU (TG68K), a window compositor and a blitter in the FPGA, Malvina OS with windows, a desktop, files, a terminal, Lua, sound, images and the network; the OS disk image `malvina/disk.img` and the book (PDF) are in its releases; Mini G, Mini and Go, checked on the board on the Mini G only): https://github.com/andykarpov/karabas-go-core-malvina

The firmware: https://github.com/andykarpov/karabas-go-firmware

Dev tools (`make_core`): https://github.com/andykarpov/karabas-go-tools
