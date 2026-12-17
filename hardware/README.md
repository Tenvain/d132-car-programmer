# Hardware

A handheld device with a 9 V battery, a 0.96" OLED, a rotary encoder and a **Wemos S2 Mini** (ESP32-S2). It is
put on the **upside-down car**: the guide keel sits in the slot in the bottom of the case, the braids rest on
two contact strips. The device is a mini Control Unit for just this one car and does not block the main track.

**Goal: as easy to rebuild as possible.** Only ready-made modules and through-hole standard parts, no custom
PCB, no SMD. The only skill needed is soldering parts on a perfboard.

> Status: prototype built on perfboard and tested. Programmed successfully: original Carrera Digital 132 decoder
> and MPL QX2021 from [MyPaceLoft](https://www.mypaceloft.de/de/). For decoders that still need testing, see
> [Help wanted: testing](../README.md#help-wanted-testing) in the main README.

<p align="center">
  <img src="../photos/06-inside-overview.jpg" alt="Opened device: top part with display and switch, perfboard, bottom part with contacts, knob, 9 V battery" width="420">
</p>

## Circuit

![Schematic](schematic-s2mini.svg)

As text:

```
                S1 (slide switch = on/off)
 9 V battery (+) ──o/ o──┬──────────────────────────────┐
                         │                              │
                  D2 1N5819 (bar down)             MT3608 VIN+
                         ├── C3 220 µF ── GND           │
                         │                         MT3608 VOUT+ (16 V)
                  Mini-360 IN+ (set to 5.0 V)           │
                  Mini-360 OUT+                   RS 47 Ω, 1 W
                         │                              │
                  D1 1N5819 (bar towards S2 Mini)       │
                  S2 Mini VBUS         ┌──── contact strip + ────┤
                                    R2 2.2 kΩ                 (car)
                                       └──── contact strip − ────┤
                                                        │ drain
                                  GPIO1 ──────── gate  Q1 IRLZ44N
                                R1 100 kΩ ── GND       │ source
                                                       GND
 GND: 9 V battery (−), MT3608 VOUT−, Mini-360 OUT−, C3 (−), S2 Mini GND, Q1 source
 (MT3608 VIN− and Mini-360 IN− stay unconnected; the modules join IN− and OUT− internally)
```

### Why like this?
- **The slide switch is the only way to switch off.** The device never sleeps and the display stays on, so you
  don't forget to switch it off.
- **IRLZ44N as a low-side switch:** GPIO1 high = contacts powered, low = 0 V. This is exactly how the CU
  creates the data bits. The IRLZ44N switches fully on with 3.3 V at the gate. Alternatives: IRLB8721,
  IRLZ34N, IRL540N. **Not** the IRFZ44N (without the "L").
- **R1 100 kΩ gate → GND:** keeps the contacts off while the ESP32 boots or is missing. The MT3608 runs all the
  time, yet the car never sees plain DC. A digital car could take that for analog mode and drive off.
- **R2 2.2 kΩ across the contacts:** pulls the voltage cleanly to 0 V when switching off, for fast edges.
- **RS 47 Ω, 1 W between MT3608 and contact +:** after programming the car confirms with a short motor jerk.
  Without the resistor its inrush current pulls the supply down so far that the ESP32 restarts (happened on
  the prototype). RS limits the current to about 0.3 A. In normal operation (20–50 mA) only 1–2 V drop across
  it; the car still gets about 14 V. RS also protects against a short across the contacts, which are only
  powered during the roughly 5 s of writing anyway. A 0.25 W resistor is enough for testing; for the final
  build use 1 W, or four 47 Ω resistors (2 in series, 2 such pairs in parallel).
- **D2 + C3 220 µF in front of the Mini-360:** when the contacts are switched on, the decoder charges its input
  capacitor, the MT3608 briefly draws a lot of current and the 9 V sag. Without decoupling the ESP32 restarts
  (happened on the prototype with an MPL decoder; the display showed "restart / low voltage"). D2 keeps the
  capacitor from discharging into the MT3608, so the 220 µF alone supply the Mini-360 for about 40 ms.
- **Mini-360 at 5.0 V, through D1 to VBUS:** D1 keeps current from flowing from the Mini-360 into the PC while
  a USB cable is plugged in.
- **MT3608 at 16 V:** third-party decoders like the MPL QX2021 need at least 12.0 V. With 16 V enough is left
  after RS and the data pulses. Carrera decoders work with it as well (tested).
- **Star ground:** run the IRLZ44N source and the GND of both converters with their own short wires straight
  to the battery minus.

### IRLZ44N pinout
Seen from the front (text towards you, legs down): left gate, middle drain, right source.

## Connections to the S2 Mini

| Part | Pin on the part | S2 Mini |
|---|---|---|
| Rotary encoder | A (CLK) | GPIO2 |
| Rotary encoder | B (DT) | GPIO39 |
| Rotary encoder | SW | GPIO35 (internal pull-up) |
| Rotary encoder | C and GND | GND |
| OLED | SDA | GPIO3 |
| OLED | SCL | GPIO5 |
| OLED | VCC / GND | 3V3 / GND (careful: the order differs between modules) |
| IRLZ44N | gate | GPIO1 |
| D1 | cathode (bar) | VBUS |

- **Firmware:** `pio run -t upload` (see the main [README](../README.md)).
- **First flash:** hold button `0`, press `RST` briefly, release `0`, then upload. Press `RST` once afterwards.
- For a 1.3" OLED with SH1106, enable `-DDISPLAY_SH1106` in `platformio.ini`.
- If the encoder turns the wrong way: change it in the settings menu (long press on the splash screen). If it
  jumps two steps per detent: set `kEncoderStepsPerDetent` in `include/config.h` to 2.

## Perfboard layout (18 × 25 holes)

![Perfboard layout](perfboard-s2mini.png)

- **Project file:** [perfboard-s2mini.json](perfboard-s2mini.json), made with
  [Perfboard Designer](https://perfboarddesigner.com). Load it in the editor to view or change the layout.
  The required connections are stored in the file and checked by the editor.
- **Build steps:** [perfboard-s2mini-build.md](perfboard-s2mini-build.md): order, positions, solder bridges
  and wires.

> **Important: solder the S2 Mini to the board only at the pins that are used.** Some solder bridges run under
> the module through holes whose pins must stay unconnected (EN, GPIO12, GPIO13). Solder only 3V3, 2× GND,
> VBUS and GPIO1, 2, 3, 5, 35, 39; the build steps list them with their hole positions.

**Off the board,** connected with wires to headers: MT3608 (J7 input, J4 16 V), Mini-360 (J6 input, J2 5 V),
slide switch (J5), 9 V battery (BT1), contact strips (J1) and OLED (J3). The GND of both converters goes with
its own wire straight to the battery minus (star ground).

## Parts list

**Modules**
| Qty | Part |
|---|---|
| 1 | Wemos/Lolin S2 Mini (ESP32-S2) |
| 1 | MT3608 step-up module |
| 1 | Mini-360 step-down module |
| 1 | OLED 0.96" 128×64, SSD1306, I²C (4 pins) |
| 1 | EC11 rotary encoder with push button (5 pins, sits directly on the board), e.g. taken from a KY-040 module |

**Small parts**
| Qty | Part | Alternatives |
|---|---|---|
| 1 | Q1 IRLZ44N (TO-220) | IRLB8721, IRLZ34N, IRL540N |
| 1 | C3 electrolytic capacitor 220 µF, ≥ 16 V | 220–470 µF |
| 2 | D1, D2 diode 1N5819 | 1N5817, at a pinch 1N4001 |
| 1 | R1 resistor 100 kΩ (gate → GND) | anything from 10 kΩ to 100 kΩ |
| 1 | R2 resistor 2.2 kΩ (across the contacts) | anything from 1 kΩ to 4.7 kΩ |
| 1 | RS resistor 47 Ω, 1 W (inrush current limit) | 33–68 Ω; or 4× 47 Ω 0.25 W (2 in series, 2 pairs in parallel) |

**Mechanics and other**
| Qty | Part |
|---|---|
| 1 | 9 V battery + clip |
| 1 | slide switch (e.g. SS12D00) |
| 1 | perfboard 50 × 70 mm (18 × 25 holes used) with a mounting hole in each corner, as the case expects |
| – | pin headers (usually included with the S2 Mini; plus 1- to 4-pin headers for the cable connections) |
| 2 | self-adhesive copper foil or brass/nickel strip, about 5 mm wide (contacts) |
| – | stranded wire, 3D-printed case ([case/](../case/)), M2 screws: 4× M2 × 10 and 10× M2 × 6 |

**Tools:** soldering iron, multimeter (to set the two converters).

## Commissioning
1. **Set the converters before connecting them:** apply 9 V, turn the Mini-360 potentiometer to **5.0 V** and
   the MT3608 to **16 V**.
2. Flash the firmware (see the main README) and switch on. The display shows controller, speed and brake.
3. Check with the multimeter: there are **0 V** between the contact strips. Only while writing do voltage and
   data pulses appear for a short time.
4. Only then put the device on a car.

## Power consumption
About 30–40 mA while switched on. An alkaline 9 V battery (about 500 mAh) lasts for roughly 12–15 hours of
switched-on time, so switch the device off after programming.
