# Changelog

Versions are Git tags (`v1.0`, `v1.1`, …); the firmware shows the version on its splash screen.

## 1.0 – 2026-12-17

**Device**
- Writes controller number (1–6), speed (0–15) and brake (0–15) into Carrera Digital 132 cars, away from the
  track. The controller number is coded the same way as the Control Unit's CODE button.
- One screen with three big numbers; turn to change, click for the next field, long press to write.
- Splash screen with name and firmware version and a slot car driving across; settings menu (long press on the splash screen): language
  (Deutsch, English, Français, Italiano, Español, Nederlands), encoder direction, display rotated by 180°.
- Shows a notice after an unexpected restart (low voltage or crash).
- Serial diagnostics over USB: I²C scan, pin levels, text-width check.

**Tested** with the original Carrera Digital 132 decoder and the MPL QX2021 from MyPaceLoft:
controller number, speed and brake.

**Hardware**
- Wemos S2 Mini, MT3608 (16 V) and Mini-360 (5 V) converters, 0.96" OLED, EC11 encoder, IRLZ44N, 9 V battery.
- Perfboard layout (Perfboard Designer project, 18 × 25 holes) with build steps, schematic.
- 3D-printed case with exploded view.

**Project**
- Ready-made firmware in every GitHub release, web flasher for Chrome and Edge.
- Licensed under CC BY-NC-SA 4.0.
