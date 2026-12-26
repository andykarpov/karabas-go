# Karabas Go, Mini, Mini G

[English](README.md) | Русский

Платы на ПЛИС Spartan-6 для эмуляции разных ретрокомпьютеров: Karabas Go и Karabas Mini /
Mini G. В этом репозитории лежит всё, что записывается на SD-карту и в платы (ядра, прошивка),
аппаратная документация (схемы, BOM, гербер-файлы) и 3D-модели корпусов всех плат. (У Mini раньше
был свой репозиторий, [karabas-mini](https://github.com/andykarpov/karabas-mini), теперь он в архиве.)

[![Creative Commons License](https://i.creativecommons.org/l/by-nc-sa/4.0/88x31.png)](http://creativecommons.org/licenses/by-nc-sa/4.0/)

Схемотехника и документация распространяются по лицензии [Creative Commons Attribution-NonCommercial-ShareAlike 4.0 International](http://creativecommons.org/licenses/by-nc-sa/4.0/).

Ядра ПЛИС, прошивка и прочие программные части распространяются по своим собственным лицензиям.

## С чего начать

[docs/howto.md](docs/howto.md) (на английском): ядра из `cores/` копируются в корень SD-карты 1
(один файл `.kg` на ядро для всех плат), прошивка платы берётся из `firmware/`:

| Плата | Прошивка |
| --- | --- |
| Karabas Go | `firmware/karabas_go.uf2` |
| Karabas Mini, rev.C .. rev.F3 | `firmware/karabas_mini.uf2` |
| Karabas Mini G, rev.G / G2 | `firmware/karabas_minig.uf2` |

Ядрам `.kg` нужна прошивка 26110415 или новее; старая прошивка останавливается с сообщением
"Boot file not found".

Нет картинки после сборки платы: меню `boot.kg` держит код и экран в SRAM и с неисправной
линией SRAM не стартует. Переименуйте `boot.kg` в `boot_old.kg` и скопируйте `boardtest.kg` в
`boot.kg`: при включении сразу запустится тест платы и покажет, что неисправно (линии SRAM /
SDRAM, SD-карты, RTC и т. д.; Ctrl+Alt+Backspace запускает его заново). Потом верните имена
файлов обратно (картридером или через USB-диск платы).

[Karabas Flasher](https://github.com/xdemax/kgff) (kgff, автор xdemax, MIT; Windows, Linux, macOS)
делает всё это в одном окне: скачивает прошивку и ядра из этого репозитория, прошивает RP2040,
заменяет ядра `.kg` на SD-карте 1 (старые переносятся в резервную папку), копирует дополнительный
контент (ROM-ы, образы дисков) и определяет модель платы командой `AT+KARABAS=version`.
Для обновления ядер нужна прошивка от 18.10.2026 или новее: если не уверены, сначала обновите
только прошивку.

### esxDOS 0.9.0 на SD-карте 2

В ядрах Karabas Pro (Profi) и ZX-Uno начиная со сборки 26112002 ПЗУ DivMMC —
[esxDOS 0.9.0](https://www.esxdos.org/). Эта ПЗУ проверяет версию `SYS/ESXDOS.SYS` и не стартует с
системными файлами 0.8.x, поэтому SD-карту 2 нужно обновить вместе с этими ядрами:

- скопируйте папки `SYS` и `BIN` из [esxdos090.zip](https://www.esxdos.org/files/esxdos090.zip)
  в корень SD-карты 2 (системные команды теперь лежат в `SYS/BIN`, их старые копии в `BIN`
  больше не используются);
- длинные имена файлов: возьмите новый `SYS/CONFIG/ESXDOS.CFG` или добавьте в свой строку `LFN=1`;
- ZX Next на той же карте: замените `machines/next/ESXMMC.BIN` на `ROMS/esxdos-0.9.0-divmmc.bin`
  из архива, переименовав его в `ESXMMC.BIN` (машинам Next с DivMMC нужна та же версия, что и
  в `SYS`);
- `NMI.SYS` / `RTC.SYS`, сделанные для старых версий esxDOS, нужно пересобрать под новые адреса
  ($2000 / $2F00). Для [Long Filename Browser](https://spectrumcomputing.co.uk/forums/viewtopic.php?f=9&t=2553)
  от Bob Fossil (`.browse`, `BROWSE.BIN` 1.01) есть обновлённый `NMI.SYS` от автора:
  [software/esxdos/NMI.SYS](software/esxdos/NMI.SYS), скопируйте его в `SYS` SD-карты 2 (проверено
  на Mini G с Profi и ZX-Uno);
- часы: [software/esxdos/RTC.SYS](software/esxdos/RTC.SYS) — RTC.SYS от ZX Next (DS1307 на I2C-портах
  103B / 113B), перенесённый на адрес $2F00 для 0.9.0; скопируйте его в `SYS` SD-карты 2. Работает с
  ядрами Karabas Pro (Profi) 26112103 / ZX-Uno 26112102 и новее (в них есть эти порты); со старым
  ядром `.date` выдаёт ошибку, без `RTC.SYS` — «No SYS»;
- сама ПЗУ лежит в файлах `.kg`: прошивать её лентами `FLASHERS` из архива не нужно.

## Содержимое

| Путь | Что там |
| --- | --- |
| `cores/` | ядра, `*.kg` (один файл для всех плат) |
| `firmware/` | прошивка RP2040 для каждой платы; `esp32-s3/` — прошивка ESP32-S3 шилда Mini G |
| `software/` | дополнительные файлы для ядер (`TBBLUE.FW` для ZX Next, `esxdos/NMI.SYS` браузера Bob Fossil, `esxdos/RTC.SYS`, плагины, Gopher-браузеры `karabas_gopher.spg` и `gopher_esp32.spg` для TS-Conf, `wc.zip` — Wild Commander Improved с плагинами плат (его собирает `wc/make_wc_zip.py`), `unicard/` — Unicard Manager для ядра Sharp MZ) |
| `docs/go/`, `docs/mini/` | схемы (PDF), интерактивные BOM, [карты прозвонки FPGA](#карты-прозвонки-fpga), рендеры; `docs/mini/revF_mod.md` — доработка тактирования FT812 на Mini rev.C, D, F; `docs/mini/revG2_mod.md` — доработка ~CS SDRAM на rev.G2 |
| `pcb/go/`, `pcb/mini/` | гербер-файлы каждой ревизии, `PCB_CHANGELOG.md` |
| `case/go/`, `case/mini/` | 3D-модели корпусов |

## Платы

### Karabas Go

- ПЛИС Spartan-6 на 25k LE
- Микроконтроллер RP2040
- 4 порта USB
- 2 микросхемы SRAM по 2 МБ, 10 нс
- SDRAM 32 МБ
- Выход VGA 8:8:8
- Видеопроцессор FT812 на плате
- 16-битный аудио-ЦАП
- MIDI-синтезатор SAM2695
- 2 порта джойстика DB9, совместимых с Sega / Atari
- CF-карта
- 2 карты microSD
- Магнитофонный вход / выход
- Порт дисковода (FDD)
- Пищалка
- Часы реального времени DS3221
- EEPROM 1 КБ
- Модуль Wi-Fi ESP8266

Последняя ревизия платы — Rev.B4 ([список изменений](pcb/go/PCB_CHANGELOG.md)). Rev.B4 может
не совсем подходить к 3D-моделям корпусов: её карты microSD немного сдвинуты вперёд.
Исходники платы: [karabas-go-pcb](https://github.com/andykarpov/karabas-go-pcb).
Доработка сигнала смены дискеты (DSKCHG) для всех ревизий: [Hotfix-DSKCHG](https://github.com/andykarpov/karabas-go-pcb/blob/master/Hotfix-DSKCHG_rus.md).

![image](docs/go/karabas-go-top.png)

![image](docs/go/karabas-go-bot.png)

### Karabas Mini / Mini G

- ПЛИС Spartan-6 на 25k LE
- Микроконтроллер RP2040
- 4 порта USB
- 2 микросхемы SRAM по 2 МБ, 10 нс
- SDRAM 32 МБ
- Выход DVI
- Видеопроцессор FT812 на плате
- MIDI-синтезатор SAM2695
- 2 карты microSD
- Магнитофонный вход / выход
- Часы реального времени DS3221
- EEPROM 1 КБ
- Модуль Wi-Fi ESP8266
- Разъём расширения uBUS
- ESP32-S3 как микроконтроллер VDAC32
- CF-карта

Последняя стабильная ревизия платы — Rev.G ([список изменений](pcb/mini/PCB_CHANGELOG.md)).
Ревизиям C, D и F для ядер, использующих FT812, нужна небольшая [доработка](docs/mini/revF_mod.md). Ревизии G2 нужна
[доработка ~CS SDRAM](docs/mini/revG2_mod.md), без неё не работает ни одно ядро, использующее SDRAM.
Исходники платы: [karabas-mini-pcb](https://github.com/andykarpov/karabas-mini-pcb).

![image](docs/mini/karabas-mini-top.png)

![image](docs/mini/karabas-mini-bot.png)

Шилд с CF-картой и ESP32-S3 для rev.G (второй этаж):

![image](docs/mini/karabas-mini-shield-v4-top.png)

![image](docs/mini/karabas-mini-shield-v4-bot.png)

Шилд для шилда v4 с матричным дисплеем (третий этаж):

![image](docs/mini/karabas-mini-shield-v4-disp-top.png)

![image](docs/mini/karabas-mini-shield-v4-disp-bot.png)

### Карты прозвонки FPGA

Для тех, кто паяет Spartan-6 вручную: контакты, которые нужно прозвонить мультиметром после его
запайки, до установки остальных деталей ([как это делать](https://github.com/andykarpov/karabas-megabuzz/blob/master/HOWTO.md#прозвонка-спартана)). Они подсвечены в интерактивных
BOM и отмечены красным на картах в PNG.

Karabas Go:

| Ревизия | ibom | Верх | Низ |
| --- | --- | --- | --- |
| A | [ibom](docs/go/karabas-go-revA-ibom.html) | [PNG](docs/go/karabas-go-revA-top-map.png) | [PNG](docs/go/karabas-go-revA-bottom-map.png) |
| B | [ibom](docs/go/karabas-go-revB-ibom.html) | [PNG](docs/go/karabas-go-revB-top-map.png) | [PNG](docs/go/karabas-go-revB-bottom-map.png) |
| B1 | [ibom](docs/go/karabas-go-revB1-ibom.html) | [PNG](docs/go/karabas-go-revB1-top-map.png) | [PNG](docs/go/karabas-go-revB1-bottom-map.png) |
| B2 | [ibom](docs/go/karabas-go-revB2-ibom.html) | [PNG](docs/go/karabas-go-revB2-top-map.png) | [PNG](docs/go/karabas-go-revB2-bottom-map.png) |
| B3 | [ibom](docs/go/karabas-go-revB3-ibom.html) | [PNG](docs/go/karabas-go-revB3-top-map.png) | [PNG](docs/go/karabas-go-revB3-bottom-map.png) |
| B4 | [ibom](docs/go/karabas-go-revB4-ibom.html) | [PNG](docs/go/karabas-go-revB4-top-map.png) | [PNG](docs/go/karabas-go-revB4-bottom-map.png) |
| C dev | [ibom](docs/go/karabas-go-revCdev-ibom.html) | [PNG](docs/go/karabas-go-revCdev-top-map.png) | [PNG](docs/go/karabas-go-revCdev-bottom-map.png) |

Karabas Mini / Mini G:

| Ревизия | ibom | Верх | Низ |
| --- | --- | --- | --- |
| C | [ibom](docs/mini/karabas-mini-revC-ibom.html) | [PNG](docs/mini/karabas-mini-revC-top-map.png) | [PNG](docs/mini/karabas-mini-revC-bottom-map.png) |
| D | [ibom](docs/mini/karabas-mini-revD-ibom.html) | [PNG](docs/mini/karabas-mini-revD-top-map.png) | [PNG](docs/mini/karabas-mini-revD-bottom-map.png) |
| F, F1 | [ibom](docs/mini/karabas-mini-revF-ibom.html) | [PNG](docs/mini/karabas-mini-revF-top-map.png) | [PNG](docs/mini/karabas-mini-revF-bottom-map.png) |
| F3 | [ibom](docs/mini/karabas-mini-revF3-ibom.html) | [PNG](docs/mini/karabas-mini-revF3-top-map.png) | [PNG](docs/mini/karabas-mini-revF3-bottom-map.png) |
| G | [ibom](docs/mini/karabas-mini-revG-ibom.html) | [PNG](docs/mini/karabas-mini-revG-top-map.png) | [PNG](docs/mini/karabas-mini-revG-bottom-map.png) |
| G2 | [ibom](docs/mini/karabas-mini-revG2-ibom.html) | [PNG](docs/mini/karabas-mini-revG2-top-map.png) | [PNG](docs/mini/karabas-mini-revG2-bottom-map.png) |
| G3 | [ibom](docs/mini/karabas-mini-revG3-ibom.html) | [PNG](docs/mini/karabas-mini-revG3-top-map.png) | [PNG](docs/mini/karabas-mini-revG3-bottom-map.png) |

## Исходники

Ядра ПЛИС:

- Загрузочное меню: https://github.com/andykarpov/karabas-go-core-menu
- Karabas Board Test (проверка всех узлов платы: SRAM / SDRAM аппаратно, SD-карты, CF, FT812, Wi-Fi, звук, видео, ввод; прогоны Auto и Loop; вместо старых тестового ядра и теста SDRAM): https://github.com/andykarpov/karabas-go-core-boardtest
- Karabas ESP Flash (записывает ESP8266 NonOS AT 1.7.6 в Wi-Fi-модуль платы через его ROM-загрузчик, без ПК: ROM-загрузчик на 115200 или заглушка esptool на 921600 с проверкой MD5; на Mini G нужен один провод к GPIO0, картинки в его README): https://github.com/andykarpov/karabas-go-core-espflash
- TS-Conf: https://github.com/andykarpov/karabas-go-core-tsconf
- ZX Spectrum Next: https://github.com/andykarpov/karabas-go-core-next
- Karabas Pro: https://github.com/andykarpov/karabas-go-core-profi
- ZX-Uno (с General Sound и OPL3): https://github.com/andykarpov/karabas-go-core-zxuno
- PCXT: https://github.com/andykarpov/karabas-go-core-pcxt
- NES: https://github.com/andykarpov/karabas-go-core-nes
- SNES: https://github.com/andykarpov/karabas-go-core-snes
- Sega Mega Drive / Genesis: https://github.com/andykarpov/karabas-go-core-sega
- Семейство Радио-86РК (РК86, Микроша, Апогей, Партнёр, Микро-80): https://github.com/andykarpov/karabas-go-core-rk
- Alf: https://github.com/andykarpov/karabas-go-core-alf
- MSX1: https://github.com/andykarpov/karabas-go-core-msx
- MSX2 / MSX2+: https://github.com/andykarpov/karabas-go-core-msx2
- ZX Evolution BaseConf: https://github.com/andykarpov/karabas-go-core-baseconf
- Pentagon-4096 (4 МБ, все его видеорежимы и порты BIOS, GS, OPL4, Nemo IDE): https://github.com/andykarpov/karabas-go-core-p4096
- PetersPlus Sprinter Sp2000 (BIOS 3.06, Estex DSS с образов жёсткого диска / дискет, конфигурации ACEX, в том числе Thunder in the Deep): https://github.com/andykarpov/karabas-go-core-sprinter
- УКНЦ (МС-0511): https://github.com/andykarpov/karabas-go-core-uknc
- Орион-128: https://github.com/andykarpov/karabas-go-core-orion128
- Орион-ПРО: https://github.com/andykarpov/karabas-go-core-orionpro
- Специалист / Специалист-MX: https://github.com/andykarpov/karabas-go-core-specialist
- БК-0011М + AZBK: https://github.com/andykarpov/karabas-go-core-bk
- Atari ST / STE: https://github.com/andykarpov/karabas-go-core-atarist
- Sinclair QL: https://github.com/andykarpov/karabas-go-core-ql
- PDP-11/70 (форк tsybulin/karabas-go-core-pdp2026): https://github.com/andykarpov/karabas-go-core-pdp2026
- Commodore VIC-20: https://github.com/andykarpov/karabas-go-core-vic20
- Commodore 64: https://github.com/xdemax/karabas-go-core-c64
- Apple Macintosh Plus: https://github.com/andykarpov/karabas-go-core-macplus
- Acorn Archimedes (RISC OS 3.11, нужен свой образ ПЗУ): https://github.com/andykarpov/karabas-go-core-archie
- Apple //e: https://github.com/andykarpov/karabas-go-core-apple2
- Atari 2600 VCS: https://github.com/andykarpov/karabas-go-core-atari2600
- Atari 7800 ProSystem (ядро k7800 из MiSTer; картриджи .a78, POKEY, свой BIOS по желанию): https://github.com/andykarpov/karabas-go-core-atari7800
- Atari Lynx (ядро AtariLynx из MiSTer; картриджи .lnx со своим boot ROM, homebrew BS93, поворот экрана): https://github.com/andykarpov/karabas-go-core-lynx
- Atari 800XL: https://github.com/xdemax/karabas-go-core-atari800
- Music Player (MOD / XM / S3M / IT / PT3 / PT2 / STC, MP3 экспериментально; Go и Mini G): https://github.com/xdemax/karabas-go-core-player
- Cubic Player (музыкальный плеер в духе Open Cubic Player на софт-процессоре VexRiscv: 67 форматов, трекерные модули на 32-голосом аппаратном микшере, OPL3 / AY / SID в ПЛИС, MIDI на SAM2695 или SF2, MP3 / FLAC / OGG; файлы с карты SD2; только Go): https://github.com/Activator-RFG/karabas-cubic-player
- Amstrad CPC 464 / 664 / 6128: https://github.com/andykarpov/karabas-go-core-cpc
- BBC Micro Model B / Master 128: https://github.com/andykarpov/karabas-go-core-bbc
- Bandai WonderSwan / WonderSwan Color: https://github.com/andykarpov/karabas-go-core-wonderswan
- Agon Light / Console8: https://github.com/andykarpov/karabas-go-core-agon
- term (терминал xterm-256color: telnet / SSH через ESP8266, USB serial): https://github.com/andykarpov/karabas-go-core-term
- VT100 (терминал на USB-последовательном порту платы, getty на ПК): https://github.com/andykarpov/karabas-go-core-vt100
- RC2014 (Z80, RomWBW / CP/M, SCM, BASIC; терминал VT100 или TMS9918): https://github.com/andykarpov/karabas-go-core-rc2014
- V6Z80P+ (OSCA): https://github.com/Caasper911/karabas-go-core-v6z80p
- QuadSpeccy (четыре Pentagon 128 на одном экране): https://github.com/Caasper911/karabas-go-core-quadspeccy
- SpeccyWall / QuadSpeccyX4 (16 Pentagon 128 на одном экране, стена 4x4 в 1280x800): https://github.com/Caasper911/karabas-go-core-quadspeccyx4
- Pentagon 128 TimeMachine (Pentagon 128 с перемоткой времени: снимки в SDRAM, Win+← / Win+→, панель таймлайна): https://github.com/Caasper911/karabas-go-pentagon128_tm
- Uzebox (игровая консоль на ATmega644; игры .uze, SNES-джойстики, SD-карта или образ SD): https://github.com/Caasper911/karabas-go-core-uzebox
- Doom (VexRiscv + doomgeneric; музыка OPL3 / MIDI, сохранения на SD-карте): https://github.com/andykarpov/karabas-go-core-doom
- Heretic (сделан из ядра Doom, изменён только код игры): https://github.com/Caasper911/karabas-go-core-heretic
- Hexen (из ядра Doom: больше кеш процессора, выше частота, аппаратная пересылка, изменён код игры): https://github.com/Caasper911/karabas-go-core-hexen
- Quake (VexRiscv + аппаратный FPU, отрисовка спанов и растеризатор полигонов в ПЛИС; свой pak0.pak на SD-карте, сохранения на SD-карте): https://github.com/Caasper911/karabas-go-core-quake
- КРИСС CP/M (criss.radio.ru; сеть через ESP8266): https://github.com/andykarpov/karabas-go-core-criss
- Gigatron TTL (TTL-микрокомпьютер Марселя ван Кервинка и Вальтера Белгерса; программы .gt1 с SD-карты): https://github.com/andykarpov/karabas-go-core-gigatron
- Вектор-06Ц (3 МГц с точными тактами ожидания, квазидиск, дискеты .fdd, AY, лента .wav; 576p с кадром оригинала): https://github.com/andykarpov/karabas-go-core-vector06c
- Океан-240.2 (по схеме реплики; модели 240.2 / Turbo / Test, электронный диск на SD-карте, лента .wav, последовательный порт на USB): https://github.com/andykarpov/karabas-go-core-ocean240
- Sega Master System / Game Gear / SG-1000 / SC-3000 (ядро MiSTer; FM-звук, клавиатура SK-1100, сохранения на SD-карте; нужна прошивка 26112702+): https://github.com/andykarpov/karabas-go-core-sms
- Game Boy / Game Boy Color (ядро MiSTer; все мапперы, сохранения и часы MBC3 на SD-карте, палитры DMG, коррекция цвета GBC; 800x600): https://github.com/andykarpov/karabas-go-core-gameboy
- Colour Maximite (оригинальный MMBasic 4.5 на софт-процессоре VexRiscv; диск A: и образ SD-карты, часы платы, звук, консоль по USB; MMBasic © Geoff Graham): https://github.com/andykarpov/karabas-go-core-maximite
- FastTracker II (ft2-clone от 8bitbubsy на софт-процессоре VexRiscv с 64-голосым блоком звука в RTL; Disk Op на карте SD2, ввод с USB MIDI клавиатуры; графика CC BY-NC-SA 4.0): https://github.com/andykarpov/karabas-go-core-ft2
- DX7 x8 (восемь тон-генераторов Yamaha DX7, как в TX816: побитно точный FM-движок в RTL на 128 шестиоператорных голосов, софт-процессор VexRiscv с микшером перформансов, редактором голосов и библиотекарем банков; USB MIDI клавиатура, USB MIDI SysEx на ПК (прошивка MCU 26120517+), реверберация; банки голосов и перформансы MiniDexed на карте SD2): https://github.com/andykarpov/karabas-go-core-dx7
- Project Oberon (Вирт / Гуткнехт, Revised Edition 2013: рабочая станция на RISC5, 1024x768 монохромный, мышь, файловая система Oberon в образе на SD-карте (`oberon-disk.zip` в его релизах), RS-232 по USB): https://github.com/andykarpov/karabas-go-core-oberon
- SAM Coupé (ядро MiSTer: 512 КБ + 4 МБ, турбо до 24 МГц, два дисковода с образами MGT / IMG / EDSK на SD-карте, SAA1099, свободный SID, мышь, MIDI-выход; ПЗУ 3.0 встроено с разрешения Dr Andy Wright): https://github.com/andykarpov/karabas-go-core-samcoupe
- Commander X16 (vinej/X16_Mister + оригинальная VERA: 65C816 или 65C02 на 8 МГц, 2 МБ банковой RAM, YM2151 + PSG / PCM, SD-карта в слоте платы или файлом-образом, картриджи `.crt` / `.bin`, NVRAM в файле, MIDI-выход; свой `rom.bin` из x16-rom в `/x16`): https://github.com/andykarpov/karabas-go-core-x16
- Sharp MZ (SharpMZ_MiSTer, Philip Smart и Alan Steremberg; два файла: `sharpmz700.kg` — MZ-700 / 800 / 1500 с двумя дисководами, Quick Disk и Unicard (файлы SD-карты из `software/unicard`, скопируйте папку в корень карты), `sharpmz80.kg` — MZ-80K / 80C / 80A / 1200 / 80B / 2000 с двумя дисководами и образами лент; ПЗУ встроены): https://github.com/andykarpov/karabas-go-core-sharpmz
- Linux (настоящий Linux 6.12 с MMU на софт-процессоре VexRiscv: OpenSBI, buildroot с busybox, текстовая консоль на экране (цветная, UTF-8 с кириллицей, раскладка us / ru по Ctrl+Shift) и по USB, корневая файловая система в образе на SD-карте, часы платы, программы на образе диска (mc, vim, nano, htop, tmux, links, curl с HTTPS, ssh), сеть через Wi-Fi-модуль платы (ESP8266); `linux.img` и `root.img` из релиза ядра — в `/linux`): https://github.com/andykarpov/karabas-go-core-linux
- Nanomig AGA (Amiga 1200: чипсет AGA, 68020 (TG68K, без битовых полей), до 2 МБ Chip + 8 МБ Fast RAM, дискеты ADF, жёсткий диск HDF по IDE-схеме MiST (прошивка 26120223+); Kickstart 3.1 свой, как `/amiga/kick1200.rom`; на Go без физического дисковода; Go и Mini на плате ещё не проверялись): https://github.com/andykarpov/karabas-go-core-nanomig-aga
- Malvina (своя машина и своя новая ОС: процессор 68000 (TG68K), оконный композитор и блиттер в ПЛИС, Malvina OS с окнами, рабочим столом, файлами, терминалом, Lua, звуком, картинками и сетью; образ диска ОС `malvina/disk.img` и книга (PDF) — в её релизах; Mini G, Mini и Go, на плате проверена только на Mini G): https://github.com/andykarpov/karabas-go-core-malvina

Прошивка: https://github.com/andykarpov/karabas-go-firmware

Инструменты разработки (`make_core`): https://github.com/andykarpov/karabas-go-tools
