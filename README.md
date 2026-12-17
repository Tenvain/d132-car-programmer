**English** | [Deutsch](README.de.md)

# D132 Car Programmer

*for Carrera® Digital 132 and 124*

A small battery-powered device that programs Carrera Digital 132/124 cars **away from the track**:
put the device on the upside-down car (guide keel in the slot), choose **controller (1–6), speed (0–15)
and brake (0–15)** and press "write". The main track keeps running, no other car has to be taken off.

<p align="center">
  <img src="photos/demo.gif" alt="Programming a car: put the device on the upside-down car and long-press" width="480">
</p>
<p align="center"><a href="photos/demo.mp4">Full video (40 s)</a></p>
<p align="center"><a href="https://ko-fi.com/tenvain"><img src="https://img.shields.io/badge/Ko--fi-Buy%20me%20a%20coffee-FF5E5B?logo=ko-fi&logoColor=white" alt="Support me on Ko-fi"></a></p>

<p align="center">
  <img src="photos/01-programmer-on-car.jpg" alt="The programmer resting on the underside of a car" width="360">
  <img src="photos/03-bottom-contacts.jpg" alt="Underside of the case: slot for the guide keel and two copper contacts" width="360">
</p>

> **Status:** The prototype with a Wemos S2 Mini works. **Successfully tested** with the original
> Carrera Digital 132 decoder and the D132 decoder MPL QX2021 from [MyPaceLoft](https://www.mypaceloft.de/de/).
> **Not tested yet:** 1:24 cars (D124) and other decoders. Help with testing is very welcome, see
> [Help wanted: testing](#help-wanted-testing).

## Quick start
Roughly **20–30 € in parts** and **an evening of soldering**, plus the print time for the case.

1. **Buy the parts:** Wemos S2 Mini, MT3608 and Mini-360 converter modules, 0.96" OLED, EC11 rotary encoder,
   IRLZ44N and a few small parts. Full list: [hardware/README.md](hardware/README.md#parts-list).
2. **Print the case:** STL files and screws in [case/](case/).
3. **Solder the perfboard:** step by step in [the build steps](hardware/perfboard-s2mini-build.md). Set the
   converters to 5.0 V and 16 V before connecting them.
4. **Flash the firmware** from the browser, without installing anything: see
   [Flash the firmware](#flash-the-firmware-no-build-needed).

## What it can and cannot do
- Always writes all three values: controller number, speed, brake.
- **It cannot read values back.** The decoder in the car has no return channel (the Control Unit only shows
  its own stored values, too). After power-on the device shows **controller 1, speed 8, brake 8**. During
  operation the last values stay on the screen; nothing is stored.
- **Carrera Digital 143 is not supported.** D143 decoders cannot be programmed with speed and brake.
- It does not set fuel, ghost car or pace car modes.

## Operation
One screen with three big numbers: **controller · speed · brake**. The active field is highlighted.

<p align="center">
  <img src="photos/02-main-screen.jpg" alt="Main screen with controller, speed and brake" width="300">
</p>

| Action | Effect |
|---|---|
| Turn | change the value of the active field |
| Click | next field (controller → speed → brake → controller) |
| Long press | write all three values (about 5 s), then "done" for 3 s |
| Long press while writing | cancel |
| Slide switch | on / off (the device never sleeps, switch it off after use) |

### Power-on screen and settings
After power-on the device shows a splash screen for 2.5 s: name and firmware version, while a slot car
drives across. **Click or turn**
skips it.

<p align="center">
  <img src="photos/04-splash-screen.jpg" alt="Splash screen with name and firmware version" width="260">
  <img src="photos/05-settings-menu.jpg" alt="Settings menu" width="260">
</p>

**Long press on the splash screen** (or holding the button while switching on) opens the settings. Turning
selects the row, a click changes the value, the change takes effect at once:

| Setting | Values |
|---|---|
| Language | Deutsch, English, Français, Italiano, Español, Nederlands (default: Deutsch) |
| Direction | normal / reversed |
| Display | normal / rotated by 180° |

"Save" (or a long press) stores the settings permanently and goes to the main screen. Only these settings are
stored, not controller, speed and brake.

## Hardware
Wemos S2 Mini, MT3608 step-up, Mini-360 step-down, 0.96" OLED, EC11 rotary encoder, IRLZ44N and a few
through-hole parts on an 18 × 25 hole perfboard, powered by a 9 V battery. Schematic, parts list, perfboard
layout and build steps: [hardware/README.md](hardware/README.md). The 3D-printed case: [case/](case/).

## Flash the firmware (no build needed)
Every release on GitHub contains the ready-made firmware:

- **Web flasher:** the release notes link to a page that flashes the S2 Mini straight from the browser
  (Chrome or Edge on a computer, nothing to install).
- **Download:** `d132-car-programmer-<version>.bin` from the latest release, flashed with
  [esptool](https://github.com/espressif/esptool):
  ```bash
  esptool.py --chip esp32s2 write_flash 0x0 d132-car-programmer-<version>.bin
  ```

Either way, put the S2 Mini into download mode first: hold button `0`, press `RST` briefly, release `0`.
Press `RST` once after flashing.

## Build and flash yourself
The firmware is built with [PlatformIO](https://platformio.org):
```bash
pio run -t upload
```
First flash of the S2 Mini: hold button `0`, press `RST` briefly, release `0`, then upload.
```bash
pio device monitor
```
Host tests of the protocol library:
```bash
pio test -e native
```

## Project layout
```
include/config.h                 pins and defaults
tools/git_version.py             firmware version from the Git tag (v1.2 -> "1.2")
.github/workflows/build.yml      GitHub Actions: build and test; a tag v* creates a release and the web flasher
web/                             web flasher page (ESP Web Tools), published to GitHub Pages
lib/CarreraProtocol/             data words, Manchester coding, cycle, programming sequence (no Arduino)
src/track_driver.*               RMT + esp_timer: data stream on the contacts
src/hal.*                        rotary encoder and button
src/i18n.*                       all display texts in six languages
src/settings.*                   settings stored in flash (NVS)
src/main.cpp                     user interface, screens, serial diagnostics
test/test_protocol/              Unity tests (incl. words recorded from a Black Box by slotbaer.de)
README.de.md                     German version of this README
CHANGELOG.md                     what changed in each version
LICENSE                          CC BY-NC-SA 4.0
.github/ISSUE_TEMPLATE/          form for decoder test reports
hardware/README.md               circuit, pins, parts list, commissioning
hardware/schematic-s2mini.svg    schematic
hardware/perfboard-s2mini.*      perfboard layout (Perfboard Designer), picture and build steps
hardware/tools/gen_schematic.py  generates the schematic (python3 hardware/tools/gen_schematic.py)
case/                            3D-printed case: parametric model and STL files
```

## How it works
The device is a mini Control Unit for one car: it sends the Carrera Digital data stream (Manchester code,
10 kBaud, one word every 7.5 ms) on the contacts, with throttle 0 and the programming mode flag set.
"Write" takes about 5.3 s:

1. Contacts on, the decoder starts (525 ms).
2. Controller number, the same way the CU's CODE button does it: the lane-change button of the target
   controller is "pressed" twice, the contacts go to 0 V for 525 ms (as if the car were lifted), the button
   is "pressed" twice again. The car confirms with a short motor jerk.
3. Speed and brake as programming words (command 0 and 1), each sent twice like the CU does.
4. The reset word `$10C3`, then the contacts are switched off.

The protocol code is in `lib/CarreraProtocol/` and documented there.

## Help wanted: testing
So far the programmer has been tested with:

| Decoder | Controller number | Speed | Brake |
|---|---|---|---|
| Carrera Digital 132, original decoder | ✅ | ✅ | ✅ |
| MPL QX2021 ([MyPaceLoft](https://www.mypaceloft.de/de/)) | ✅ | ✅ | ✅ |

It would be great if people could test it with more cars, especially:
- **1:24 cars (Carrera Digital 124).** Protocol and guide keel are the same, so it should work. If values do
  not arrive, lower RS to 33 Ω, or set the MT3608 to 18 V (D124 tracks run at 18 V).
- **Other decoders:** older or newer Carrera decoder versions, and decoders from other makers that work on
  Carrera Digital 132/124 tracks.

Please report what you tried, whether it worked or not: on GitHub, open an issue and choose
**"Decoder test report"**; the form asks for car and decoder, which values arrived, your MT3608 voltage and RS value.

## Troubleshooting
If a car does not take the controller number, adjust `carrera::Timing` in
`lib/CarreraProtocol/src/carrera_protocol.h`: first try `pressesPerPhase = 1`, then longer press and pause
times.

## Support
The programmer is free to build and use. If it saves you time at the track and you would like to say thanks,
you can [buy me a coffee on Ko-fi](https://ko-fi.com/tenvain). Test reports, bug reports and photos of your
build are just as welcome.

## Credits
- Slotbär: [D132 & D124 Daten-Protokoll](http://slotbaer.de/carrera-digital-124-132/12-d132-d124-daten-protokoll.html),
  the protocol description this project is based on
- Peter Niehues, [Carrera Hacks](http://www.wasserstoffe.de/carrera-hacks/): Manchester encoding and decoding
- [Perfboard Designer](https://perfboarddesigner.com): perfboard layout

## License
© 2026 Tenvain. This project (firmware, schematic, perfboard layout, case and documentation) is licensed under
[CC BY-NC-SA 4.0](LICENSE) (Creative Commons Attribution-NonCommercial-ShareAlike 4.0):

- **You may** build it, use it, change it and share it, including your changes.
- **You must** credit this project ("D132 Car Programmer by Tenvain", with a link) and share changed versions
  under the same license.
- **You may not** use it commercially: no selling of devices, kits, printed cases or firmware.

Third-party libraries used by the firmware (U8g2, Arduino-ESP32, ESP-IDF) keep their own licenses.

## Trademarks
This is an independent hobby project. It is not affiliated with, endorsed by or sponsored by Carrera or its
owner. Carrera and Carrera Digital are trademarks of their respective owner and are used here only to describe
what the device works with.
