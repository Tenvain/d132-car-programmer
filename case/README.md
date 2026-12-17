# Case

![Exploded view](exploded.png)

Battery, perfboard, OLED module and slide switch are drawn as simple blocks; screws are not shown.

Parametric model: [case.py](case.py). To regenerate the STL files and the exploded view:

```
pip install manifold3d numpy matplotlib
python3 case.py
python3 gen_exploded.py
```

The STL files in [stl/](stl) are already oriented for printing, without supports. The case is
57 × 116.5 × 25.9 mm and holds the 9 V battery and a 50 × 70 mm perfboard with a mounting hole in each corner
(2.5 mm from both edges), screwed to the top part.

| File | Orientation on the bed |
|---|---|
| `bottom.stl` | floor down |
| `top.stl` | top face down |
| `knob_tyre.stl` | underside down, TPU works well |
| `knob_rim.stl` | visible face down |
| `display_bracket.stl` | flat (rib down) |
| `switch_bracket.stl` | flat (rib down) |
| `contact_base.stl` | optional 2 mm base for the contacts, glued under the slot, car side down |
| `display_test_piece.stl` | optional: test cut-out of the top part around the display, to check the fit before printing the whole top; top face down |

The contact strips (self-adhesive copper foil or brass/nickel strip, about 5 mm wide) are stuck on the
underside left and right of the slot and threaded through the two slits into the case, where the wires to
J1 are soldered on. If the case rests on the tyres of a car instead of the braids, glue the contact base
under the slot and run the foil over its face.

<p align="center">
  <img src="../photos/07-contacts-inside.jpg" alt="Inside of the bottom part: contact foil threaded through the slits, wires soldered on" width="340">
  <img src="../photos/08-display-and-switch.jpg" alt="Display and slide switch held by their brackets in the top part" width="340">
</p>

<p align="center">
  <img src="../photos/03-bottom-contacts.jpg" alt="Finished underside with the two contact strips beside the slot" width="340">
</p>

Screws (all M2):

| Joint | Screw | Thread in the plastic |
|---|---|---|
| bottom → top (4×, from below) | M2 × 10 | 6 mm |
| board → top (4×) | M2 × 6 (M2 × 10 works too) | 4.4 mm |
| display via its bracket → lid (4×) | M2 × 6 | 2.8 mm |
| slide switch via its bracket → lid (2×) | M2 × 6 | 3.0 mm |

The display module rests with its glass on a 0.3 mm ridge around the window; the active area sits inside it
with 0.5 mm of air. The distance from the module board to the top of the glass is assumed to be
`DISP_STACK_T` = 1.5 mm; the length of the display bosses depends on it.

The screw holes are modelled deliberately larger, because printed holes come out smaller: pilot hole
`M2_PILOT_D` = 2.0 mm, clearance hole `M2_CLEAR_D` = 2.6 mm. If the screws still go in too hard or too easily,
adjust these values in `case.py`.
