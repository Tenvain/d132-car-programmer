"""Exploded view of the case, rendered from the model in case.py.

Usage:
  pip install manifold3d numpy matplotlib
  python3 gen_exploded.py            writes exploded.png next to this script

The printed parts are taken from case.py in their assembled position and moved
apart along z. Battery, perfboard with encoder, display module and slide
switch are simple placeholder blocks, only to show where they go.
"""
import os
import sys

import numpy as np
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import case as c  # noqa: E402

PRINTED = "#9aa4ae"     # printed parts
TYRE = "#3a3d42"
ELECTRONICS = "#3f8f4e"
BATTERY = "#c9a227"
DISPLAY = "#2b4c7e"
LIGHT = np.array([-0.4, -0.6, 1.0]) / np.linalg.norm([-0.4, -0.6, 1.0])


def placeholders():
    """Simple blocks for the bought parts, in assembled position."""
    bat = c.box(c.cx - c.BAT_W / 2, c.y_bat0 + 0.5, c.FLOOR, c.cx + c.BAT_W / 2, c.y_bat0 + 0.5 + c.BAT_D,
                c.FLOOR + c.BAT_H)
    pcb = c.box(c.pcb_x0, c.y_pcb0, c.PCB_Z, c.pcb_x0 + c.PCB_W, c.y_pcb1, c.pcb_top_z)
    enc = (c.box(c.enc[0] - 6, c.enc[1] - 6.5, c.pcb_top_z, c.enc[0] + 6, c.enc[1] + 6.5, c.pcb_top_z + 7)
           + c.cyl(c.enc[0], c.enc[1], c.pcb_top_z + 7, c.pcb_top_z + c.ENC_SHAFT_H, 6))
    z_mod = c.disp_boss_bottom - c.DISP_PCB_T
    disp = c.box(c.mod_x0, c.mod_top_y - c.DISP_MOD_L, z_mod, c.mod_x0 + c.DISP_MOD_W, c.mod_top_y, c.disp_boss_bottom)
    glass = c.box(c.mod_x0 + 0.63, c.mod_top_y - 4.55 - 16.9, c.disp_boss_bottom, c.mod_x0 + 0.63 + 24.74,
                  c.mod_top_y - 4.55, c.glass_top)
    sw_x, sw_y = c.switch
    z_fl = c.H - c.SW_PAD
    switch = (c.box(sw_x - 2.5, sw_y - 9.5, z_fl - c.SW_FLANGE_T, sw_x + 2.5, sw_y + 9.5, z_fl)
              + c.box(sw_x - c.SW_BODY_W / 2 + 0.3, sw_y - c.SW_BODY_L / 2 + 0.5, z_fl - 6, sw_x + c.SW_BODY_W / 2 - 0.3,
                      sw_y + c.SW_BODY_L / 2 - 0.5, z_fl - c.SW_FLANGE_T))
    return bat, pcb + enc, disp, glass, switch


def parts():
    """(label, mesh, colour, z offset) from bottom to top."""
    bat, pcb, disp, glass, switch = placeholders()
    knob_at = [c.enc[0], c.enc[1], c.H]
    return [
        ("contact base (optional, glued)", c.contact_base(), PRINTED, -48),
        ("bottom", c.bottom_part(), PRINTED, 0),
        ("9 V battery", bat, BATTERY, 30),
        ("perfboard with encoder", pcb, ELECTRONICS, 62),
        ("display bracket", c.display_bracket(), PRINTED, 96),
        ("switch bracket", c.switch_bracket(), PRINTED, 96),
        ("slide switch", switch, ELECTRONICS, 108),
        ("OLED module", disp + glass, DISPLAY, 112),
        ("top", c.top_part(), PRINTED, 160),
        ("knob tyre", c.tyre().translate(knob_at), TYRE, 198),
        ("knob rim", c.rim().translate(knob_at), PRINTED, 220),
    ]


def view_matrix(elev, azim):
    """Orthographic view: rows are the screen x, screen y (up) and depth (towards the viewer) axes."""
    e, a = np.radians(elev), np.radians(azim)
    toward = np.array([np.cos(e) * np.cos(a), np.cos(e) * np.sin(a), np.sin(e)])   # towards the viewer
    right = np.cross([0, 0, 1], toward)
    right /= np.linalg.norm(right)
    up = np.cross(toward, right)
    return np.array([right, up, toward])


def rasterize(items, rot, scale, size):
    """Z-buffer rendering of (triangles, colours) in screen space. Returns an RGB image."""
    w, h = size
    img = np.ones((h, w, 3))
    zbuf = np.full((h, w), -np.inf)
    for t, col in items:
        for tri, cc in zip(t, col):
            p = tri @ rot.T * [scale, scale, 1]
            xs, ys, zs = p[:, 0], p[:, 1], p[:, 2]
            x0, x1 = int(max(np.floor(xs.min()), 0)), int(min(np.ceil(xs.max()), w - 1))
            y0, y1 = int(max(np.floor(ys.min()), 0)), int(min(np.ceil(ys.max()), h - 1))
            if x0 > x1 or y0 > y1:
                continue
            area = (xs[1] - xs[0]) * (ys[2] - ys[0]) - (xs[2] - xs[0]) * (ys[1] - ys[0])
            if abs(area) < 1e-9:
                continue
            gx, gy = np.meshgrid(np.arange(x0, x1 + 1) + 0.5, np.arange(y0, y1 + 1) + 0.5)
            w0 = ((xs[1] - gx) * (ys[2] - gy) - (xs[2] - gx) * (ys[1] - gy)) / area
            w1 = ((xs[2] - gx) * (ys[0] - gy) - (xs[0] - gx) * (ys[2] - gy)) / area
            w2 = 1 - w0 - w1
            inside = (w0 >= 0) & (w1 >= 0) & (w2 >= 0)
            if not inside.any():
                continue
            z = w0 * zs[0] + w1 * zs[1] + w2 * zs[2]
            sub = zbuf[y0:y1 + 1, x0:x1 + 1]
            hit = inside & (z > sub)
            sub[hit] = z[hit]
            img[y0:y1 + 1, x0:x1 + 1][hit] = cc
    return img[::-1]          # screen y points up, image rows down


def shaded(mesh, colour, dz):
    t = c.tris(mesh.translate([0, 0, dz]))
    n = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0])
    n /= np.linalg.norm(n, axis=1)[:, None] + 1e-12
    shade = 0.40 + 0.60 * np.clip(n @ LIGHT, 0, 1)
    base = np.array(matplotlib.colors.to_rgb(colour))
    return t, np.clip(shade[:, None] * base, 0, 1)


def main(out, elev=24, azim=-62, ss=2):
    rot = view_matrix(elev, azim)
    items, labels = [], []
    for name, mesh, colour, dz in parts():
        t, col = shaded(mesh, colour, dz)
        items.append((t, col))
        p = t.reshape(-1, 3) @ rot.T
        labels.append((name, p))
    allp = np.vstack([p for _, p in labels])
    lo, hi = allp.min(0), allp.max(0)
    margin, label_w = 40, 430                      # pixels (final image)
    scale = 1400 / (hi[1] - lo[1])                 # final image ~1400 px tall for the parts
    w = int((hi[0] - lo[0]) * scale) + 2 * margin + label_w
    h = int((hi[1] - lo[1]) * scale) + 2 * margin
    shift = np.array([margin / scale - lo[0], margin / scale - lo[1], 0])
    items = [(t + shift @ rot, col) for t, col in items]          # shift is given in screen space
    img = rasterize(items, rot, scale * ss, (w * ss, h * ss))
    img = img.reshape(h, ss, w, ss, 3).mean(axis=(1, 3))          # anti-aliasing

    fig = plt.figure(figsize=(w / 100, h / 100 + 0.5), dpi=100)
    ax = fig.add_axes([0, 0, 1, h / (h + 50)])
    ax.imshow(img, extent=(0, w, 0, h))
    x_text = w - label_w + 25
    used = []
    for name, p in labels:
        q = (p + shift) * scale
        top_part = q[q[:, 1] > np.percentile(q[:, 1], 40)]
        k = np.argmax(top_part[:, 0])
        x, y = top_part[k, 0], top_part[k, 1]
        ty = y
        for u in used:                              # keep labels apart
            if abs(ty - u) < 30:
                ty = u - 30
        used.append(ty)
        ax.plot([x + 4, x_text - 6], [y, ty], color="#555", linewidth=0.7)
        ax.text(x_text, ty, name, fontsize=15, va="center")
    ax.set_xlim(0, w)
    ax.set_ylim(0, h)
    ax.set_axis_off()
    fig.text(0.5, 1 - 25 / (h + 50), "D132 Car Programmer – case, exploded view", ha="center",
             va="center", fontsize=17)
    fig.savefig(out, facecolor="white")
    print("written", out)


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), "exploded.png"))
