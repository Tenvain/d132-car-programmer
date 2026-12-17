"""Case for the car programmer: bottom part, top part, a two-piece knob
(tyre + rim), brackets for the display and the slide switch, and an optional
base plate for the contacts. Parametric; all sizes in mm.

Usage:
  pip install manifold3d numpy
  python3 case.py                writes the STL files to ./stl, oriented for printing

Coordinates in mm: x across (width), y along the case (y=0 = battery end,
y=max = display end), z up (z=0 = underside that lies on the car).
"""
import sys
import numpy as np
from manifold3d import Manifold, CrossSection, JoinType

# ---------------------------------------------------------------- parameters
WALL = 2.0
CLR = 0.5                    # clearance around PCB / battery
PCB_W, PCB_L, PCB_T = 50.0, 70.0, 1.6
PCB_HOLE_INSET = 2.5         # assumed: holes 2.5 mm from both edges
BAT_W, BAT_D, BAT_H = 48.5, 26.5, 17.5   # 9 V block lying flat, across
POST_ZONE = 7.0              # room for a case screw post (between battery and PCB, and at the display end)
UNDER_PCB = 8.0              # floor -> PCB underside: slot pocket (6 + 2 roof) + 2 mm for solder joints; converters fit too
FLOOR = 2.0
LID = 2.0
DISPLAY_H = 12.0             # top of display module above PCB top (measured on the test print)
ENC_X, ENC_Y_FROM_PCB_BOTTOM = 25.0, 13.0
ENC_SHAFT_H = 19.0
DISP_X, DISP_Y_FROM_PCB_TOP = 12.0, 7.0
# 0.96" OLED module (drawing OLED096-636): PCB 26 x 26, holes 22 mm apart (2 mm from the edges),
# glass 24.74 wide from 4.55 below the top, active area 21.74 x 10.86 starting 1.5 below the glass top
DISP_MOD_W, DISP_MOD_L = 26.0, 26.0
DISP_HOLE_INSET = 2.0
ACTIVE_W, ACTIVE_L = 21.74, 10.86
ACTIVE_AIR = 0.5             # air around the (slightly raised) active area
WIN_W, WIN_L = ACTIVE_W + 2 * ACTIVE_AIR, ACTIVE_L + 2 * ACTIVE_AIR
WIN_CENTER_FROM_MOD_TOP = 4.55 + 1.5 + ACTIVE_L / 2
# the glass rests on a thin ridge around the window on the lid underside; the module is
# screwed to bosses on the lid and clamped from below by a bracket (see display_bracket)
RIDGE_H, RIDGE_W = 0.3, 0.8
DISP_STACK_T = 1.5           # module PCB top -> glass top (measure!), sets the boss length
DISP_PCB_T = 1.2             # module PCB thickness
DISP_BOSS_D = 4.4            # small enough to clear the glass edge
SCREW_L = 6.0                # M2 x 6 for display and switch; the brackets take up the extra length
SLOT_W, SLOT_L, SLOT_DEPTH = 5.0, 15.0, 6.0   # SLOT_L: closed part behind the display centre
SLOT_WALL = 2.0              # walls and roof of the slot pocket
GUIDE_H = 4.0                # guide ribs above the floor along the slit
SW_SLOT_L, SW_SLOT_W, SW_HOLES = 6.6, 3.5, 15.0   # lever travel 3 mm + lever 3 mm + play
SW_PAD = 4.0                 # lid thickness under the switch flange = lever height -> lever flush
SW_RECESS_L, SW_RECESS_D = 10.0, 3.0   # finger recess around the lever
SW_FLANGE_T = 0.5
SW_BODY_L, SW_BODY_W = 11.0, 5.4       # room for the switch body next to the switch bracket (+ play)
SLEEVE_D = 4.6              # spacer sleeves of the brackets
WEB_W, WEB_H = 2.0, 2.0     # web joining the sleeves (low, away from the parts)
WEB_CLEAR = 1.2             # at least this much air between the web and the part above it
FUNNEL, FUNNEL_L = 2.5, 6.0     # entry funnel: +2.5 mm per side, 6 mm long
# contacts: self-adhesive copper foil (or nickel strip), about 5 mm wide, stuck on the flat
# underside left and right of the slot and threaded through a slit at the rear end into the
# case, where the wire is soldered on
CONTACT_X = 5.6              # slit centre, measured from the slot centre line
CONTACT_SLIT, CONTACT_SLIT_L = 1.6, 7.0   # slit width (along the case) and length (across)
# optional contact base: a 2 mm plate glued under the slot that lifts the contacts when the
# case sits on the tyres; the contact foil runs over its face
BASE_H, BASE_W, BASE_REAR = 2.0, 26.0, 3.0    # height, width, length behind the slits
BASE_CHAMFER = 1.0
LIP = 2.0                    # height of the step joint
# M2 screws: printed holes come out smaller than modelled, so these are oversized on purpose
M2_PILOT_D = 2.0             # self-tapping into PLA (prints as ~1.7-1.8 mm)
M2_CLEAR_D = 2.6             # clearance hole in the bottom part
M2_HEAD_D = 4.6              # head recess on the underside
CASE_SCREW_L = 10.0          # case screws M2 x 10 from below
CASE_SCREW_GRIP = 6.0        # thread length wanted in the top part -> sets the head recess depth
CASE_POST_D_BOTTOM = 7.0     # bottom posts a bit thicker, the head recess goes deep into them
RIB_T = 1.6                  # bracing ribs between screw bosses and walls
RIB_PCB_CLEAR = 2.0          # ribs over the PCB stop this far above it
CORNER_R = 5.0               # rounded vertical edges
CHAMFER = 1.5                # top and bottom edges
GAP_H, GAP_D = 0.8, 0.6      # shadow gap at the split (height, depth)
WIN_CHAMFER = 1.5            # display window bevel
# recess in the lid underside for the 4 solder joints of the display header (top edge of the module)
PIN_RECESS_W, PIN_RECESS_L, PIN_RECESS_D, PIN_ROW_FROM_MOD_TOP = 12.0, 3.6, 1.0, 2.0
# two-piece "racing tyre" knob: outer tyre turns and rests on the lid, inner rim
# sits on the shaft and is pressed. Keys let the rim slide down inside the tyre.
TYRE_D, TYRE_H = 48.0, 8.0
TYRE_BORE_LO, TYRE_BORE_HI, TYRE_SHELF = 13.0, 40.6, 3.5   # web bore (keys), rim bore (thin sidewall), web height
RIM_HUB_D = 12.4             # hub on the shaft, under the rim face
N_SPOKE_PAIRS, SPOKE_W, SPOKE_SPLAY = 5, 1.7, 8.0   # twin spokes, splay angle (deg) per pair
RIM_CAP_D, RIM_LIP_W = 17.4, 2.2   # cap covers the keys underneath
RIM_PLAY_R = 0.3             # radial play rim <-> tyre
PUSH_GAP = 1.2               # free travel of the rim before it could touch tyre or lid
N_KEYS, KEY_W, KEY_DEPTH = 4, 2.0, 1.5
N_TREAD = 36
KNOB_STEM_D, KNOB_STEM_DOWN = 9.0, 1.5   # rim hub reaches 1.5 mm down into the lid hole for more shaft grip

BAT_CLIP_EXTRA = 2.0         # 9 V block with clip is ~2 mm wider than the bare block
BAT_HOLD_AIR = 1.0           # air between the battery top and the hold-down ribs in the lid
BAT_RIB_W, BAT_RIB_END = 1.2, 6.0   # rib width, ribs stop this far before the battery ends (clip, wires)
INNER_W = PCB_W + 2 * CLR + BAT_CLIP_EXTRA
W = INNER_W + 2 * WALL
y_bat0 = WALL
y_bat1 = y_bat0 + BAT_D + 1.0
y_pcb0 = y_bat1 + POST_ZONE + CLR
y_pcb1 = y_pcb0 + PCB_L
L = y_pcb1 + CLR + POST_ZONE + WALL
pcb_x0 = (W - PCB_W) / 2       # PCB centred in the (wider) case
PCB_Z = FLOOR + UNDER_PCB     # underside of the PCB
pcb_top_z = PCB_Z + PCB_T
SPLIT_Z = SLOT_DEPTH + SLOT_WALL   # bottom part only as high as the slot pocket
H = pcb_top_z + DISPLAY_H + RIDGE_H + LID
cx = W / 2

enc = (pcb_x0 + ENC_X, y_pcb0 + ENC_Y_FROM_PCB_BOTTOM)
mod_top_y = y_pcb1 - DISP_Y_FROM_PCB_TOP
mod_cx = pcb_x0 + DISP_X + DISP_MOD_W / 2
mod_cy = mod_top_y - DISP_MOD_L / 2
win = (mod_cx, mod_top_y - WIN_CENTER_FROM_MOD_TOP)
slot_cy = mod_cy
# right of the display module, lying along the case
switch = ((pcb_x0 + DISP_X + DISP_MOD_W + W - WALL) / 2, mod_top_y - WIN_CENTER_FROM_MOD_TOP)   # centred on the display window
mod_x0 = pcb_x0 + DISP_X
disp_holes = [(mod_x0 + a, mod_top_y - b) for a in (DISP_HOLE_INSET, DISP_MOD_W - DISP_HOLE_INSET)
              for b in (DISP_HOLE_INSET, DISP_MOD_L - DISP_HOLE_INSET)]
glass_top = H - LID - RIDGE_H
disp_boss_bottom = glass_top - DISP_STACK_T                 # = module PCB top
disp_hole_depth = (H - 0.6) - disp_boss_bottom
DISP_BRACKET_T = SCREW_L - DISP_PCB_T - disp_hole_depth + 0.4  # screw tip stays 0.4 short of the hole bottom
sw_hole_depth = (H - 0.6) - (H - SW_PAD)
SW_BRACKET_T = SCREW_L - SW_FLANGE_T - sw_hole_depth + 0.4

pcb_holes = [(pcb_x0 + a, y_pcb0 + b) for a in (PCB_HOLE_INSET, PCB_W - PCB_HOLE_INSET)
             for b in (PCB_HOLE_INSET, PCB_L - PCB_HOLE_INSET)]
post_y = [y_bat1 + POST_ZONE / 2, y_pcb1 + CLR + POST_ZONE / 2]
case_posts = [(x, y) for x in (WALL + 4.0, W - WALL - 4.0) for y in post_y]


def _slot_geometry():
    sy0 = slot_cy - SLOT_L / 2
    return sy0, sy0 - SLOT_WALL - 1.0 - CONTACT_SLIT


def box(x0, y0, z0, x1, y1, z1):
    return Manifold.cube([x1 - x0, y1 - y0, z1 - z0]).translate([x0, y0, z0])


def cyl(x, y, z0, z1, d, n=40):
    return Manifold.cylinder(z1 - z0, d / 2, d / 2, n).translate([x, y, z0])


def rrect_prism(inset, z0, z1, r=None):
    """Rounded rectangle footprint of the case, inset from the outside, extruded z0..z1."""
    r = CORNER_R - inset if r is None else r
    r = max(r, 0.3)
    w, l = W - 2 * inset, L - 2 * inset
    cs = CrossSection.square([w - 2 * r, l - 2 * r]).translate([inset + r, inset + r]).offset(r, JoinType.Round, 2.0, 48)
    return cs.extrude(z1 - z0).translate([0, 0, z0])


def chamfered_shell(z0, z1, cb, ct):
    """Outer body: rounded footprint with a 45 deg chamfer cb at the bottom and ct at the top."""
    slabs = []
    if cb > 0:
        slabs.append(rrect_prism(cb, z0, z0 + 0.01))
    slabs.append(rrect_prism(0, z0 + cb, z1 - ct))
    if ct > 0:
        slabs.append(rrect_prism(ct, z1 - 0.01, z1))
    return Manifold.batch_hull(slabs)


def bracing_ribs(top):
    """Ribs that tie each case screw post to the side wall (and, at the display end, to the
    end wall), and in the top part also to the neighbouring PCB boss, which is tied to the
    side wall too. Over the PCB the ribs stop RIB_PCB_CLEAR above it (solder joints)."""
    t = RIB_T / 2
    ribs = []
    z_lo_full = SPLIT_Z if top else FLOOR - 0.1
    z_hi_full = H - LID + 0.1 if top else SPLIT_Z
    z_lo_pcb = pcb_top_z + RIB_PCB_CLEAR
    for px, py in case_posts:
        wall_x = WALL - 0.1 if px < cx else W - WALL + 0.1
        ribs.append(box(min(px, wall_x), py - t, z_lo_full, max(px, wall_x), py + t, z_hi_full))   # post -> side wall
        if py > y_pcb1:                                   # display end: post -> end wall
            ribs.append(box(px - t, py, z_lo_full, px + t, L - WALL + 0.1, z_hi_full))
        if top:
            bx, by = min(pcb_holes, key=lambda h: abs(h[0] - px) + abs(h[1] - py))
            ribs.append(box(px - t, min(py, by), z_lo_pcb, px + t, max(py, by), z_hi_full))    # post -> PCB boss
            ribs.append(box(min(bx, wall_x), by - t, z_lo_pcb, max(bx, wall_x), by + t, z_hi_full))  # boss -> wall
    out = ribs[0]
    for r in ribs[1:]:
        out += r
    return out


def bottom_part():
    # outer wall up to SPLIT_Z - LIP, inner half of the wall (tongue) up to SPLIT_Z
    body = chamfered_shell(0, SPLIT_Z - LIP, CHAMFER, 0) + rrect_prism(WALL / 2, SPLIT_Z - LIP - 0.01, SPLIT_Z)
    body -= rrect_prism(WALL, FLOOR, SPLIT_Z + 1)
    # shadow gap: a small groove just below the joint
    body -= rrect_prism(-1, SPLIT_Z - LIP - GAP_H, SPLIT_Z - LIP + 0.01) - rrect_prism(GAP_D, SPLIT_Z - LIP - GAP_H - 1, SPLIT_Z - LIP + 1)
    # battery bay: rib between battery and electronics, low end stops
    body += box(WALL, y_bat1, FLOOR, W - WALL, y_bat1 + 1.2, FLOOR + 6)
    # slot: closed pocket under the display (walls + roof, printed as a bridge),
    # open towards the front (display end). Roof stays below the PCB underside.
    sx0, sx1 = cx - SLOT_W / 2, cx + SLOT_W / 2
    sy0 = slot_cy - SLOT_L / 2
    fw0 = SLOT_W / 2 + FUNNEL + SLOT_WALL
    body += box(sx0 - SLOT_WALL, sy0 - SLOT_WALL, FLOOR - 0.1, sx1 + SLOT_WALL, L - WALL + 0.1, SLOT_DEPTH + SLOT_WALL)
    body += Manifold.batch_hull([box(sx0 - SLOT_WALL, L - FUNNEL_L - 0.5, FLOOR - 0.1, sx1 + SLOT_WALL, L - FUNNEL_L, SLOT_DEPTH + SLOT_WALL),
                                 box(cx - fw0, L - WALL, FLOOR - 0.1, cx + fw0, L - WALL + 0.1, SLOT_DEPTH + SLOT_WALL)])
    body -= box(sx0, sy0, -1, sx1, L + 1, SLOT_DEPTH)      # pocket + opening in the front wall
    fw = SLOT_W / 2 + FUNNEL
    body -= Manifold.batch_hull([box(cx - SLOT_W / 2, L - FUNNEL_L, -1, cx + SLOT_W / 2, L - FUNNEL_L + 0.01, SLOT_DEPTH),
                                 box(cx - fw, L - 0.01, -1, cx + fw, L + 1, SLOT_DEPTH)])
    # contact strips: a slit through the floor left/right of the slot, behind the rear end of
    # the slot walls; the foil on the underside is threaded through it into the case.
    y_slit = sy0 - SLOT_WALL - 1.0 - CONTACT_SLIT
    for s in (-1, 1):
        xc = cx + s * CONTACT_X
        body -= box(xc - CONTACT_SLIT_L / 2, y_slit, -1, xc + CONTACT_SLIT_L / 2, y_slit + CONTACT_SLIT, FLOOR + 1)
    # case screw posts with through hole + head recess from below, braced to the walls
    head_depth = SPLIT_Z - (CASE_SCREW_L - CASE_SCREW_GRIP)
    for x, y in case_posts:
        body += cyl(x, y, FLOOR - 0.1, SPLIT_Z, CASE_POST_D_BOTTOM)
    body += bracing_ribs(top=False)
    for x, y in case_posts:
        body -= cyl(x, y, -1, SPLIT_Z + 1, M2_CLEAR_D)
        body -= cyl(x, y, -1, head_depth, M2_HEAD_D)
    return body


def top_part():
    body = chamfered_shell(SPLIT_Z - LIP, H, 0, CHAMFER)
    body -= rrect_prism(WALL, SPLIT_Z - LIP - 1, H - LID)
    # inner half of the wall starts at the split (bottom part's tongue sits there)
    body -= rrect_prism(WALL / 2, SPLIT_Z - LIP - 1, SPLIT_Z)
    # display window with a bevel towards the outside
    body -= box(win[0] - WIN_W / 2, win[1] - WIN_L / 2, H - LID - 1, win[0] + WIN_W / 2, win[1] + WIN_L / 2, H + 1)
    c = WIN_CHAMFER
    body -= Manifold.batch_hull([box(win[0] - WIN_W / 2, win[1] - WIN_L / 2, H - c, win[0] + WIN_W / 2, win[1] + WIN_L / 2, H - c + 0.01),
                                 box(win[0] - WIN_W / 2 - c, win[1] - WIN_L / 2 - c, H, win[0] + WIN_W / 2 + c, win[1] + WIN_L / 2 + c, H + 0.01)])
    body -= cyl(enc[0], enc[1], H - LID - 1, H + 1, KNOB_STEM_D + 2 * 0.75)
    # recess for the display header solder joints
    py = mod_top_y - PIN_ROW_FROM_MOD_TOP
    body -= box(mod_cx - PIN_RECESS_W / 2, py - PIN_RECESS_L / 2, H - LID - 1, mod_cx + PIN_RECESS_W / 2, py + PIN_RECESS_L / 2, H - LID + PIN_RECESS_D)
    # ridge around the window (the glass rests on it, the active area sits inside with air)
    ridge = box(win[0] - WIN_W / 2 - RIDGE_W, win[1] - WIN_L / 2 - RIDGE_W, H - LID - RIDGE_H, win[0] + WIN_W / 2 + RIDGE_W, win[1] + WIN_L / 2 + RIDGE_W, H - LID + 0.1)
    body += ridge - box(win[0] - WIN_W / 2, win[1] - WIN_L / 2, H - LID - 1, win[0] + WIN_W / 2, win[1] + WIN_L / 2, H)
    # bosses for the display module (screwed from below through the bracket)
    for hx, hy in disp_holes:
        body += cyl(hx, hy, disp_boss_bottom, H - LID + 0.1, DISP_BOSS_D)
        body -= cyl(hx, hy, disp_boss_bottom - 1, H - 0.6, M2_PILOT_D)
    # slide switch (flange 19 x 5 mm, holes 15 mm apart, lever 3 x 3 x 4 mm, travel ~3 mm),
    # mounted from inside: the flange sits under a pad on the lid and is screwed
    # with two M2 screws from inside into the pad (blind holes, nothing visible
    # outside). The lever comes up through the lid into a recess and ends flush
    # with the top surface, so it is easy to push but hard to move by accident.
    sw_x, sw_y = switch
    pad_bottom = H - SW_PAD

    def sbox(dl0, dw0, z0, dl1, dw1, z1):
        # box in switch coordinates: l = along the switch (y), w = across (x)
        return box(sw_x + dw0, sw_y + dl0, z0, sw_x + dw1, sw_y + dl1, z1)

    body += sbox(-12.0, -3.5, pad_bottom, 12.0, 3.5, H - LID + 0.1)
    body -= sbox(-SW_SLOT_L / 2, -SW_SLOT_W / 2, pad_bottom - 1, SW_SLOT_L / 2, SW_SLOT_W / 2, H + 1)
    # finger recess, sloped down to the lever slot (no flat overhang when printed face down)
    body -= Manifold.batch_hull([sbox(-SW_RECESS_L / 2, -3.0, H - 0.01, SW_RECESS_L / 2, 3.0, H + 1),
                                 sbox(-SW_SLOT_L / 2, -SW_SLOT_W / 2, H - SW_RECESS_D, SW_SLOT_L / 2, SW_SLOT_W / 2, H - SW_RECESS_D + 0.01)])
    for dl in (-SW_HOLES / 2, SW_HOLES / 2):
        body -= cyl(sw_x, sw_y + dl, pad_bottom - 1, H - 0.6, M2_PILOT_D)   # 3.4 mm thread, 0.6 mm skin
    # hold-down ribs over the battery: two ribs across the battery, BAT_HOLD_AIR above it
    bat_y0 = y_bat0 + 0.5
    rib_bottom = FLOOR + BAT_H + BAT_HOLD_AIR
    for f in (0.25, 0.75):
        ry = bat_y0 + f * BAT_D
        body += box(cx - BAT_W / 2 + BAT_RIB_END, ry - BAT_RIB_W / 2, rib_bottom, cx + BAT_W / 2 - BAT_RIB_END, ry + BAT_RIB_W / 2, H - LID + 0.1)
    # PCB bosses (PCB screwed to the top part) and case screw bosses
    for x, y in pcb_holes:
        body += cyl(x, y, pcb_top_z, H - LID + 0.1, 5.0)
    for x, y in case_posts:
        body += cyl(x, y, SPLIT_Z, H - LID + 0.1, 6.0)
    body += bracing_ribs(top=True)
    for x, y in pcb_holes:
        body -= cyl(x, y, pcb_top_z - 1, H - LID - 1.5, M2_PILOT_D)
    for x, y in case_posts:
        body -= cyl(x, y, SPLIT_Z - 1, H - LID - 1.5, M2_PILOT_D)
    return body


def web_h(bracket_t):
    """Web height: WEB_H, but low enough to leave WEB_CLEAR to the part above (min. 0.8 mm)."""
    return max(0.8, min(WEB_H, bracket_t - WEB_CLEAR))


def display_bracket():
    """Spacer for the display module, one part: four sleeves that touch the module PCB only
    in a ring around each screw hole. The sleeves of each side are joined by a low web at
    the far end, and both sides by a cross web in the middle (clear of the header pins at
    the top edge and the flex cable at the bottom edge)."""
    z1 = disp_boss_bottom - DISP_PCB_T              # module PCB underside
    z0 = z1 - DISP_BRACKET_T
    part = None
    for hx, hy in disp_holes:
        sl = cyl(hx, hy, z0, z1, SLEEVE_D, 40)
        part = sl if part is None else part + sl
    xs = sorted({hx for hx, _ in disp_holes})
    ys = sorted({hy for _, hy in disp_holes})
    for x in xs:                                    # side webs
        part += box(x - WEB_W / 2, ys[0], z0, x + WEB_W / 2, ys[1], z0 + web_h(DISP_BRACKET_T))
    ym = (ys[0] + ys[1]) / 2                        # cross web in the middle
    part += box(xs[0], ym - WEB_W / 2, z0, xs[1], ym + WEB_W / 2, z0 + web_h(DISP_BRACKET_T))
    for hx, hy in disp_holes:
        part -= cyl(hx, hy, z0 - 1, z1 + 1, M2_CLEAR_D)
    return part


def switch_bracket():
    """Spacer under the switch flange: two sleeves around the screw holes, joined on one side
    (outside the switch body, so the body and its pins stay free)."""
    sw_x, sw_y = switch
    z1 = H - SW_PAD - SW_FLANGE_T                   # flange underside
    z0 = z1 - SW_BRACKET_T
    side = 1 if sw_x > cx else -1                   # web on the wall side
    web_x0 = sw_x + side * (SW_BODY_W / 2 + 0.3)
    web_x1 = web_x0 + side * WEB_W
    part = None
    for dl in (-SW_HOLES / 2, SW_HOLES / 2):
        sl = cyl(sw_x, sw_y + dl, z0, z1, SLEEVE_D, 40)
        sl += box(min(sw_x, web_x1), sw_y + dl - WEB_W / 2, z0, max(sw_x, web_x1), sw_y + dl + WEB_W / 2, z0 + web_h(SW_BRACKET_T))  # arm
        part = sl if part is None else part + sl
    part += box(min(web_x0, web_x1), sw_y - SW_HOLES / 2, z0, max(web_x0, web_x1), sw_y + SW_HOLES / 2, z0 + web_h(SW_BRACKET_T))
    for dl in (-SW_HOLES / 2, SW_HOLES / 2):
        part -= cyl(sw_x, sw_y + dl, z0 - 1, z1 + 1, M2_CLEAR_D)
    return part


def display_test_piece():
    """Small cut-out of the top part around the display (window, ridge, bosses, pin recess)
    to test the fit with the display bracket, without printing the whole top part."""
    m = 3.0
    x0, x1 = mod_x0 - m, mod_x0 + DISP_MOD_W + 2.0        # stop before the switch pad
    y0, y1 = mod_top_y - DISP_MOD_L - m, mod_top_y + m
    return top_part() ^ box(x0, y0, disp_boss_bottom - 1, x1, y1, H + 1)


def contact_base():
    """Optional 2 mm plate glued under the slot (built in place, below z = 0). Same slot with
    entry funnel, same slits for the contact foil; the foil runs over its face. Its car-facing
    edges are chamfered so the tyres slide off them."""
    sy0, y_slit = _slot_geometry()
    # the case underside is flat only up to the bottom chamfer: the base ends there and its
    # front face continues the 45 deg case chamfer down to the car-facing side
    y0, y1 = y_slit - BASE_REAR, L - CHAMFER
    x0, x1 = cx - BASE_W / 2, cx + BASE_W / 2
    c = BASE_CHAMFER
    H_ = BASE_H
    plate = Manifold.batch_hull([box(x0 + c, y0 + c, -H_, x1 - c, y1 - H_, -H_ + 0.01),
                                 box(x0, y0, -H_ + c, x1, y1 - H_ + c, -H_ + c + 0.01),
                                 box(x0, y0, -0.01, x1, y1, 0)])
    plate -= box(cx - SLOT_W / 2, sy0, -BASE_H - 1, cx + SLOT_W / 2, L + 1, 1)
    fw = SLOT_W / 2 + FUNNEL
    plate -= Manifold.batch_hull([box(cx - SLOT_W / 2, L - FUNNEL_L, -BASE_H - 1, cx + SLOT_W / 2, L - FUNNEL_L + 0.01, 1),
                                  box(cx - fw, L - 0.01, -BASE_H - 1, cx + fw, L + 1, 1)])
    for s_ in (-1, 1):
        xc = cx + s_ * CONTACT_X
        plate -= box(xc - CONTACT_SLIT_L / 2, y_slit, -BASE_H - 1, xc + CONTACT_SLIT_L / 2, y_slit + CONTACT_SLIT, 1)
    return plate


def tyre():
    """Outer ring: low-profile tyre. Thin sidewall on top, a hidden web at the bottom
    (key slots) under the rim face. Rests on the lid and is turned by hand."""
    r = TYRE_D / 2
    t = Manifold.batch_hull([cyl(0, 0, 0, 0.01, TYRE_D - 2.4, 120), cyl(0, 0, 1.2, TYRE_H - 1.4, TYRE_D, 120),
                             cyl(0, 0, TYRE_H - 0.01, TYRE_H, TYRE_D - 2.6, 120)])
    for i in range(N_TREAD):
        a = 2 * np.pi * i / N_TREAD
        for z0, z1, da in ((1.4, TYRE_H / 2 - 0.3, 0.0), (TYRE_H / 2 + 0.3, TYRE_H - 1.5, np.pi / N_TREAD)):
            g = box(-1.0, -0.7, z0, 1.0, 0.7, z1).rotate([0, 0, np.degrees(a + da) + 20])
            t -= g.translate([r * np.cos(a + da), r * np.sin(a + da), 0])
    t -= cyl(0, 0, TYRE_SHELF, TYRE_H + 1, TYRE_BORE_HI, 120)          # thin sidewall
    t -= cyl(0, 0, -1, TYRE_SHELF + 1, TYRE_BORE_LO, 64)               # web bore
    for i in range(N_KEYS):
        t -= box(-(KEY_W / 2 + RIM_PLAY_R), 0, -1, KEY_W / 2 + RIM_PLAY_R, TYRE_BORE_LO / 2 + KEY_DEPTH + RIM_PLAY_R,
                 TYRE_SHELF + 0.01).rotate([0, 0, 360 * i / N_KEYS])
    return t


def rim():
    """Inner part: sports rim. Sits on the D shaft and is pressed; its face lies over the
    tyre web (keeps the tyre on) with PUSH_GAP of free travel. Spoke windows go through
    the face, so the black web shows behind the spokes."""
    face_r = TYRE_BORE_HI / 2 - RIM_PLAY_R
    z_bottom = PUSH_GAP
    z_face = TYRE_SHELF + PUSH_GAP
    hub_r = RIM_HUB_D / 2 - RIM_PLAY_R
    rm = cyl(0, 0, z_face, TYRE_H, 2 * face_r, 120) + cyl(0, 0, z_bottom, z_face + 0.01, 2 * hub_r, 64)
    rm += cyl(0, 0, -KNOB_STEM_DOWN, z_bottom + 0.01, KNOB_STEM_D, 48)
    for i in range(N_KEYS):
        rm += box(-KEY_W / 2, 0, z_bottom, KEY_W / 2, TYRE_BORE_LO / 2 + KEY_DEPTH, z_face + 0.01).rotate([0, 0, 360 * i / N_KEYS])
    # spoke windows: annulus between centre cap and rim lip, minus twin spokes
    r_in, r_out = RIM_CAP_D / 2, face_r - RIM_LIP_W
    win_ring = cyl(0, 0, z_face - 1, TYRE_H + 1, 2 * r_out, 120) - cyl(0, 0, z_face - 2, TYRE_H + 2, 2 * r_in, 96)
    spokes = None
    for i in range(N_SPOKE_PAIRS):
        for side in (-1, 1):
            sp = box(-SPOKE_W / 2, 0, z_face - 2, SPOKE_W / 2, r_out + 1, TYRE_H + 2).rotate([0, 0, side * SPOKE_SPLAY])
            sp = sp.rotate([0, 0, 360 * i / N_SPOKE_PAIRS])
            spokes = sp if spokes is None else spokes + sp
    rm -= (win_ring - spokes)
    # rim lip: small step so the lip reads as a separate ring, spokes slightly recessed
    rm -= cyl(0, 0, TYRE_H - 0.5, TYRE_H + 1, 2 * (face_r - RIM_LIP_W + 0.01), 120) - cyl(0, 0, TYRE_H - 1, TYRE_H + 2, 2 * r_in, 96)
    # centre cap with five lug nuts (shallow holes) and a centre emblem dot
    for i in range(5):
        a = 2 * np.pi * (i + 0.5) / 5
        rm -= cyl(5.6 * np.cos(a), 5.6 * np.sin(a), TYRE_H - 0.8, TYRE_H + 1, 1.5, 20)
    rm -= cyl(0, 0, TYRE_H - 0.5, TYRE_H + 1, 3.0, 32)
    # D hole for the shaft from below
    shaft_top = (pcb_top_z + ENC_SHAFT_H) - H
    hole = cyl(0, 0, -KNOB_STEM_DOWN - 1, shaft_top + 0.3, 6.2) - (box(-3.2, 1.3, -KNOB_STEM_DOWN - 1, 3.2, 3.3, shaft_top + 1) ^ cyl(0, 0, -KNOB_STEM_DOWN - 2, shaft_top + 2, 6.4))
    return rm - hole


def tris(m):
    mesh = m.to_mesh()
    v = np.asarray(mesh.vert_properties)[:, :3]
    return v[np.asarray(mesh.tri_verts)]


def write_stl_binary(m, path):
    t = tris(m).astype(np.float32)
    n = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0])
    n /= (np.linalg.norm(n, axis=1)[:, None] + 1e-12)
    rec = np.zeros(len(t), dtype=[("n", "<f4", 3), ("v", "<f4", (3, 3)), ("a", "<u2")])
    rec["n"], rec["v"] = n, t
    with open(path, "wb") as f:
        f.write(b"car-programmer case".ljust(80, b" "))
        f.write(np.uint32(len(t)).tobytes())
        f.write(rec.tobytes())


def on_bed(m, flip=False, ref=None):
    """Place a part for printing: optionally upside down, lowest point on z=0, centred.
    With ref, use ref's placement instead, so parts of one multi-colour object line up."""
    if flip:
        m = m.rotate([180, 0, 0])
        ref = ref.rotate([180, 0, 0]) if ref is not None else None
    r = m if ref is None else ref
    lo, hi = np.array(r.bounding_box()[:3]), np.array(r.bounding_box()[3:])
    return m.translate([-(lo[0] + hi[0]) / 2, -(lo[1] + hi[1]) / 2, -lo[2]])


if __name__ == "__main__":
    import os
    out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), "stl")
    os.makedirs(out, exist_ok=True)
    parts = {
        "bottom": on_bed(bottom_part()),            # floor on the bed
        "top": on_bed(top_part(), flip=True),      # top face on the bed
        "knob_tyre": on_bed(tyre()),                       # underside on the bed
        "knob_rim": on_bed(rim(), flip=True),              # visible face on the bed
        "display_bracket": on_bed(display_bracket()),
        "switch_bracket": on_bed(switch_bracket()),
        "display_test_piece": on_bed(display_test_piece(), flip=True),   # top face on the bed
        "contact_base": on_bed(contact_base()),                   # car-facing side on the bed
    }
    for name, m in parts.items():
        write_stl_binary(m, os.path.join(out, f"{name}.stl"))
        b = m.bounding_box()
        print(f"{name:18s} {b[3]-b[0]:6.1f} x {b[4]-b[1]:6.1f} x {b[5]-b[2]:5.1f} mm  "
              f"{m.volume()/1000:5.1f} cm3  {m.num_tri()} triangles  {m.status()}")
    print(f"case outside: {W:.1f} x {L:.1f} x {H:.1f} mm")
