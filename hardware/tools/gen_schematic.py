"""Generates the schematic hardware/schematic-s2mini.svg.

Usage: python3 hardware/tools/gen_schematic.py [output folder]
       (default: the hardware/ folder this script lives in)

Wemos S2 Mini + Mini-360 step-down + MT3608 step-up, wired as on the
perfboard layout (hardware/perfboard-s2mini.json) and with the pins the
firmware uses for the S2 Mini (include/config.h). Every module pin is
labelled. GND uses ground symbols, 3V3 a net label (same name = connected),
so no wires have to cross.
"""
import os
import sys

W, H = 1130, 640
RAIL_Y = 60          # +9 V rail
RED = "#b22222"


class S:
    def __init__(self):
        self.parts = []

    def add(self, s):
        self.parts.append(s)

    def line(self, *pts, w=1.6, dash=False):
        d = " ".join(f"{x},{y}" for x, y in pts)
        extra = ' stroke-dasharray="6 4"' if dash else ""
        self.add(f'<polyline points="{d}" fill="none" stroke="#111" stroke-width="{w}"{extra}/>')

    def dot(self, x, y):
        self.add(f'<circle cx="{x}" cy="{y}" r="3.5" fill="#111"/>')

    def text(self, x, y, t, size=11, anchor="start", bold=False, color="#111"):
        t = t.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
        weight = "bold" if bold else "normal"
        self.add(f'<text x="{x}" y="{y}" font-size="{size}" text-anchor="{anchor}" '
                 f'font-weight="{weight}" fill="{color}">{t}</text>')

    def box(self, x, y, w, h, fill="#f3f3f3", dash=False):
        extra = ' stroke-dasharray="6 4"' if dash else ""
        self.add(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="4" fill="{fill}" '
                 f'stroke="#111" stroke-width="1.6"{extra}/>')

    # --- symbols -------------------------------------------------------------
    def gnd(self, x, y):
        """Ground symbol hanging below (x, y)."""
        self.line((x, y), (x, y + 10))
        for i, half in enumerate((10, 6.5, 3)):
            yy = y + 10 + i * 4
            self.add(f'<line x1="{x-half}" y1="{yy}" x2="{x+half}" y2="{yy}" stroke="#111" stroke-width="1.6"/>')

    def net(self, x, y, name, anchor="middle"):
        """Net label: a short stub up from (x, y) with the net name on top."""
        self.line((x, y), (x, y - 14))
        self.text(x, y - 18, name, size=10, anchor=anchor, bold=True, color=RED)

    def res_v(self, x, y1, y2, name, value, side="left"):
        mid = (y1 + y2) / 2
        self.line((x, y1), (x, mid - 18))
        self.line((x, mid + 18), (x, y2))
        self.add(f'<rect x="{x-7}" y="{mid-18}" width="14" height="36" fill="#fff" stroke="#111" stroke-width="1.6"/>')
        tx, anchor = (x - 12, "end") if side == "left" else (x + 12, "start")
        self.text(tx, mid - 2, name, bold=True, anchor=anchor)
        self.text(tx, mid + 12, value, anchor=anchor)

    def res_h(self, x1, x2, y):
        mid = (x1 + x2) / 2
        self.line((x1, y), (mid - 18, y))
        self.line((mid + 18, y), (x2, y))
        self.add(f'<rect x="{mid-18}" y="{y-7}" width="36" height="14" fill="#fff" stroke="#111" stroke-width="1.6"/>')
        return mid

    def diode_down(self, x, y):
        """Diode from (x, y) to (x, y+17), current flows downwards, bar = cathode."""
        self.add(f'<polygon points="{x-9},{y} {x+9},{y} {x},{y+16}" fill="#fff" stroke="#111" stroke-width="1.6"/>')
        self.add(f'<line x1="{x-9}" y1="{y+17}" x2="{x+9}" y2="{y+17}" stroke="#111" stroke-width="2.5"/>')

    def diode_right(self, x, y):
        """Diode from (x, y) to (x+19, y), current flows to the right, bar = cathode."""
        self.add(f'<polygon points="{x},{y-9} {x},{y+9} {x+18},{y}" fill="#fff" stroke="#111" stroke-width="1.6"/>')
        self.add(f'<line x1="{x+19}" y1="{y-9}" x2="{x+19}" y2="{y+9}" stroke="#111" stroke-width="2.5"/>')

    def cap_v(self, x, y, name, value):
        """Polarised capacitor, + on top at (x, y), minus plate at y+9; returns bottom y."""
        self.add(f'<line x1="{x-11}" y1="{y}" x2="{x+11}" y2="{y}" stroke="#111" stroke-width="2.5"/>')
        self.add(f'<rect x="{x-11}" y="{y+6}" width="22" height="4" fill="#111"/>')
        self.text(x - 15, y - 3, "+", size=12, anchor="middle")
        self.text(x - 18, y + 8, name, bold=True, anchor="end")
        self.text(x - 18, y + 21, value, anchor="end")
        return y + 10


def build():
    s = S()
    s.text(40, 24, "D132 Car Programmer – schematic (Wemos S2 Mini)", size=15, bold=True)

    # --- battery and switch ----------------------------------------------------
    bx = 70
    s.line((bx, RAIL_Y), (bx, 138))
    for y, w, thick in ((140, 16, 2.5), (149, 9, 4), (158, 16, 2.5), (167, 9, 4)):
        s.add(f'<line x1="{bx-w}" y1="{y}" x2="{bx+w}" y2="{y}" stroke="#111" stroke-width="{thick}"/>')
    s.line((bx, 169), (bx, 180))
    s.gnd(bx, 180)
    s.text(bx - 20, 140, "+", size=13, anchor="middle")
    s.text(bx - 20, 172, "−", size=13, anchor="middle")
    s.text(bx + 22, 150, "BT1", bold=True)
    s.text(bx + 22, 164, "9 V battery")

    s.line((bx, RAIL_Y), (105, RAIL_Y))
    s.add(f'<circle cx="108" cy="{RAIL_Y}" r="3" fill="#fff" stroke="#111" stroke-width="1.5"/>')
    s.add(f'<circle cx="146" cy="{RAIL_Y}" r="3" fill="#fff" stroke="#111" stroke-width="1.5"/>')
    s.line((110, RAIL_Y - 2), (143, RAIL_Y - 16))
    s.text(127, RAIL_Y - 22, "S1 on/off", bold=True, anchor="middle")

    # +9 V rail to the MT3608
    s.line((149, RAIL_Y), (790, RAIL_Y))
    s.text(560, RAIL_Y - 7, "+9 V", anchor="middle", color=RED, bold=True)

    # --- D2 + bulk capacitor in front of the 5 V converter -----------------------
    dx = 200
    s.dot(dx, RAIL_Y)
    s.line((dx, RAIL_Y), (dx, 80))
    s.diode_down(dx, 80)
    s.text(dx + 14, 90, "D2", bold=True)
    s.text(dx + 14, 103, "1N5819")
    node_a = 135
    s.line((dx, 97), (dx, node_a))
    s.dot(dx, node_a)
    s.line((dx, node_a), (dx, 160))
    bottom = s.cap_v(dx, 160, "C3", "220 µF")
    s.line((dx, bottom), (dx, 185))
    s.gnd(dx, 185)

    # --- Mini-360 (5 V) ------------------------------------------------------------
    rx, ry, rw, rh = 240, 110, 100, 70
    s.line((dx, node_a), (rx, node_a))
    s.box(rx, ry, rw, rh, fill="#eef3fb")
    out_x = rx + rw
    s.text(rx + rw / 2, ry + 36, "U1 Mini-360", bold=True, anchor="middle")
    s.text(rx + rw / 2, ry + 48, "set to 5.0 V", size=9, anchor="middle")
    s.text(rx + 4, node_a + 4 - 10, "IN+", size=9)
    s.text(out_x - 4, node_a + 4 - 10, "OUT+", size=9, anchor="end")
    s.text(rx + 6, ry + rh - 5, "IN− n.c.", size=9)
    px = out_x - 18
    s.text(px + 12, ry + rh - 5, "OUT−", size=9, anchor="end")
    s.line((px, ry + rh), (px, ry + rh + 8))
    s.gnd(px, ry + rh + 8)

    # 5 V through D1 to VBUS
    bx0, by0, bw, bh = 440, 100, 320, 240
    pin_5v = node_a
    s.line((out_x, pin_5v), (358, pin_5v))
    s.diode_right(358, pin_5v)
    s.text(368, pin_5v - 14, "D1", bold=True, anchor="middle")
    s.text(368, pin_5v + 24, "1N5819", anchor="middle")
    s.line((377, pin_5v), (bx0, pin_5v))
    s.text(410, pin_5v - 7, "+5 V", anchor="middle", color=RED, bold=True)

    # --- S2 Mini -------------------------------------------------------------------
    s.box(bx0, by0, bw, bh, fill="#eef6ee")
    s.text(bx0 + bw / 2, 205, "U2 Wemos S2 Mini", size=14, bold=True, anchor="middle")
    s.text(bx0 + bw / 2, 222, "ESP32-S2", size=12, anchor="middle")
    s.text(bx0 + bw / 2, 240, "pin numbers = GPIO, as printed on the board", size=9, anchor="middle", color="#555")
    s.text(bx0 + 6, pin_5v + 4, "VBUS")
    # 3V3 out
    s.text(bx0 + 6, 254, "3V3")
    s.line((bx0, 250), (405, 250))
    s.text(400, 254, "3V3", size=10, anchor="end", bold=True, color=RED)
    # GND
    s.text(bx0 + 6, 304, "GND")
    s.line((bx0, 300), (415, 300))
    s.gnd(415, 300)

    # GPIOs at the bottom (S2 Mini pin map from include/config.h)
    enc_pins = {"A": 465, "B": 495, "SW": 525}
    oled_pins = {"SCL": 700, "SDA": 735}
    gpio = {"A": "2", "B": "39", "SW": "35", "SCL": "5", "SDA": "3"}
    mod_y = 450
    for name, x in {**enc_pins, **oled_pins}.items():
        s.text(x, by0 + bh - 6, gpio[name], size=11, bold=True, anchor="middle")
        s.line((x, by0 + bh), (x, mod_y))

    # GPIO1 to the MOSFET gate
    g_y = 160
    s.text(bx0 + bw - 6, g_y + 4, "1", size=11, bold=True, anchor="end")
    gate_y = 400
    s.line((bx0 + bw, g_y), (930, g_y), (930, gate_y), (1010, gate_y))
    s.dot(960, gate_y)
    s.res_v(960, gate_y, gate_y + 52, "R1", "100 kΩ", side="left")
    s.gnd(960, gate_y + 52)

    # --- rotary encoder ---------------------------------------------------------------
    kx, kw, kh = 450, 150, 60
    s.box(kx, mod_y, kw, kh, fill="#fbf3e8")
    enc_all = {**enc_pins, "C": 555, "GND": 588}
    for name, x in enc_all.items():
        s.text(x, mod_y + 14, name, size=9, anchor="middle")
    for name in ("C", "GND"):
        s.line((enc_all[name], mod_y), (enc_all[name], mod_y - 36))
        s.gnd(enc_all[name], mod_y - 36)
    s.text(kx + kw / 2, mod_y + 36, "U3 rotary encoder", size=12, bold=True, anchor="middle")
    s.text(kx + kw / 2, mod_y + 51, "EC11 / KY-040 with push button", size=9, anchor="middle")

    # --- OLED ---------------------------------------------------------------------
    ox, ow = 630, 130
    s.box(ox, mod_y, ow, kh, fill="#fbf3e8")
    oled_all = {"GND": 645, "VCC": 672, **oled_pins}
    for name, x in oled_all.items():
        s.text(x, mod_y + 14, name, size=9, anchor="middle")
    s.line((oled_all["GND"], mod_y), (oled_all["GND"], mod_y - 36))
    s.gnd(oled_all["GND"], mod_y - 36)
    s.net(oled_all["VCC"], mod_y, "3V3")
    s.text(ox + ow / 2, mod_y + 36, "J3 OLED 0.96\"", size=12, bold=True, anchor="middle")
    s.text(ox + ow / 2, mod_y + 51, "SSD1306, I²C", size=10, anchor="middle")

    # --- MT3608 -------------------------------------------------------------------
    mx, my, mw, mh = 790, 45, 110, 80
    s.box(mx, my, mw, mh, fill="#eef3fb")
    s.text(mx + 5, RAIL_Y + 4, "VIN+", size=9)
    s.text(mx + mw - 5, RAIL_Y + 4, "VOUT+", size=9, anchor="end")
    s.text(mx + mw / 2, my + 44, "U5 MT3608", size=12, bold=True, anchor="middle")
    s.text(mx + mw / 2, my + 58, "set to 16 V", size=10, anchor="middle")
    s.text(mx + 6, my + mh - 5, "VIN− n.c.", size=9)
    px = mx + mw - 18
    s.text(px + 13, my + mh - 5, "VOUT−", size=9, anchor="end")
    s.line((px, my + mh), (px, my + mh + 4))
    s.gnd(px, my + mh + 4)

    # RS, contacts, car
    cx = 1030
    s.line((mx + mw, RAIL_Y), (905, RAIL_Y))
    mid = s.res_h(905, 965, RAIL_Y)
    s.text(908, RAIL_Y - 13, "RS 47 Ω, 1 W", bold=True)
    s.text(mid - 30, RAIL_Y + 25, "(limits inrush current)", size=10, color="#555")
    s.line((965, RAIL_Y), (cx, RAIL_Y), (cx, 216))
    s.text(cx + 6, 140, "+16 V", color=RED, bold=True)
    top, bot = 220, 310
    for y, label, ly in ((top, "contact +", top - 8), (bot, "contact −", bot + 22)):
        s.add(f'<rect x="{cx-14}" y="{y-4}" width="28" height="8" fill="#c9853a" stroke="#111" stroke-width="1"/>')
        s.text(cx - 18, ly, label, bold=True, anchor="end")
    s.dot(cx, top)
    s.dot(cx, bot)
    s.line((cx, top), (990, top))
    s.res_v(990, top, bot, "R2", "2.2 kΩ", side="left")
    s.line((990, bot), (cx, bot))
    s.line((cx + 14, top), (1085, top), (1085, 235))
    s.line((1085, 295), (1085, bot), (cx + 14, bot))
    s.box(1060, 235, 50, 60, fill="#fff", dash=True)
    s.text(1085, 262, "car", size=12, bold=True, anchor="middle")
    s.text(1085, 276, "(decoder)", size=9, anchor="middle")

    # Q1 IRLZ44N, drain to contact −
    q = 1018          # channel x
    s.line((cx, bot + 4), (cx, 380), (q, 380))
    s.line((q, 420), (cx, 420), (cx, 432))
    s.gnd(cx, 432)
    s.line((q, 400), (cx, 400), (cx, 420))
    s.add(f'<polygon points="{q},400 {q+8},395 {q+8},405" fill="#111"/>')
    for y in (374, 394, 414):
        s.add(f'<line x1="{q}" y1="{y}" x2="{q}" y2="{y+12}" stroke="#111" stroke-width="2.5"/>')
    s.add(f'<line x1="1010" y1="380" x2="1010" y2="420" stroke="#111" stroke-width="2"/>')
    s.text(cx + 8, 378, "D")
    s.text(cx + 8, 426, "S")
    s.text(1000, 394, "G", anchor="middle")
    s.text(cx + 22, 398, "Q1", bold=True)
    s.text(cx + 22, 411, "IRLZ44N")

    # --- legend -------------------------------------------------------------------
    ly = 545
    s.add(f'<line x1="40" y1="{ly-18}" x2="{W-40}" y2="{ly-18}" stroke="#bbb" stroke-width="1"/>')
    s.gnd(52, ly - 10)
    s.text(70, ly, "= GND. Connect all GND symbols, best in a star to the minus of the 9 V battery.")
    s.text(40, ly + 18, "3V3", size=10, bold=True, color=RED)
    s.text(70, ly + 18, "= same name means connected: 3V3 pin of the S2 Mini to OLED VCC.")
    s.text(40, ly + 36, "Diodes: bar = ring on the part (cathode). Electrolytic: mind +. "
                        "IRLZ44N seen from the front (text towards you): G – D – S.")
    s.text(40, ly + 54, "Set before connecting: Mini-360 → 5.0 V, MT3608 → 16 V (multimeter).",
           bold=True, color=RED)
    return s


def write(s, path):
    with open(path, "w", encoding="utf-8") as f:
        f.write(f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" '
                f'font-family="DejaVu Sans, Arial, Helvetica, sans-serif">\n'
                f'<rect width="100%" height="100%" fill="#fff"/>\n')
        f.write("\n".join(s.parts))
        f.write("\n</svg>\n")


if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    write(build(), os.path.join(out, "schematic-s2mini.svg"))
