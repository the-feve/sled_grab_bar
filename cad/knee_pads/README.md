# TPU knee pads (2017 Pro RMK AXYS, 2013 RMK Pro-Ride)

![Top view of the pads](../../images/knee_pads_render.png)

Flat pads, 0.375 in thick, for the black knee panel between the red side panel and the seat.
Straight edge goes on the seat side. Top edge sits just below the top crease.

**The sizes are guesses from photos.** Check fit with paper first.

## Steps
1. Print `knee_pad_templates.pdf` at **100% / Actual size**. Measure the 1 in square.
2. Cut out the outline and tape it on the panel. Look for creases or curves under it.
3. If the size is wrong, change `SLEDS` in `cad/knee_pads.py` and run:
   `python3 cad/knee_pads.py && cd cad && python3 knee_pads_check.py`
4. Print several `infill_test_coupon.stl` (3 x 3 in) with different infills. Push on them with your knee.
5. Print the pads with the infill you like. Stick them on with 3M VHB tape. Clean the panel with alcohol first.

## Files
| File | What |
|---|---|
| `knee_pad_axys_right/left` | 2017 Pro RMK 800: 6 in top, 5 in bottom, 9.5 in long |
| `knee_pad_proride_right/left` | 2013 RMK 600: 6 in top, 5 in bottom, 9 in long |
| `infill_test_coupon` | Same thickness and grip, for infill tests |
| `knee_pad_templates.pdf` | 1:1 paper outlines |

STL to slice, STEP to edit in CAD.

## TPU tips for the infill test
- Keep these the same on every coupon: 2 walls, 3 top and 3 bottom layers. Change only infill.
- A good spread to try: gyroid 10%, 15%, 25%; cubic 15%; lightning 10%.
- Fewer walls and lower infill = softer. The top layers add a lot of stiffness at this thickness.
- Print slow (about 20–30 mm/s), no retraction or very little.

## Checks
`knee_pads_check.py` runs on every part: one closed solid, 0.375 in thick, fits a 300 x 200 mm bed,
no surface that needs supports, grooves wide enough for a 0.4 mm nozzle. All pass.
