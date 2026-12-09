# TPU knee pads (2017 Pro RMK AXYS, 2013 RMK Pro-Ride)

![Top view of the pads](../../images/knee_pads_render.png)

Plain solid flat pads, 0.375 in thick (no grip grooves; set softness with slicer infill), for the black knee panel between the red side panel and the seat.
Outlines come from Matt's paper tracings of the **left** panels (2026-12-09).
Right pads are mirror copies. Each pad is 0.25 in smaller than the tracing all round, with a clean edge: straight long sides, one gentle arc at top and bottom, round corners. Sizes are read from a photo, so expect about ±3%.
Both pads fit a Snapmaker U1 bed (270 x 270 mm) in one piece.

## Steps
1. Print `knee_pad_templates.pdf` at **100% / Actual size**. Measure the 1 in square.
2. Lay the printout on your tracing. It should sit 0.25 in inside it all round.
3. If a shape is off, move the side points in `SLEDS` in `cad/knee_pads.py` and run:
   `python3 cad/knee_pads.py && cd cad && python3 knee_pads_check.py`
4. Print `test_section_*_left.stl` (and `_right`) (the top half of each left pad, where your knee sits, with round corners and the same chamfer, so it can be used as a short pad). Hold it on the sled to check the contour.
   Print a few with different infills and push on them with your knee.
5. Print the pads with the infill you like. Stick them on with 3M VHB tape. Clean the panel with alcohol first.

## Files
| File | What |
|---|---|
| `knee_pad_axys_left/right` | 2017 Pro RMK 800: 3.56 x 9.63 in |
| `knee_pad_proride_left/right` | 2013 RMK 600: 4.18 x 9.04 in |
| `test_section_axys_left/right`, `test_section_proride_left/right` | Top half of each pad, finished edges: for fit and infill tests, or as short pads |
| `knee_pad_templates.pdf` | 1:1 paper outlines (left side; flip for right) |

STL to slice, STEP to edit in CAD.

## TPU tips for the infill test
- Keep these the same on every test print: 2 walls, 3 top and 3 bottom layers. Change only infill.
- A good spread to try: gyroid 10%, 15%, 25%; cubic 15%; lightning 10%.
- Fewer walls and lower infill = softer. The top layers add a lot of stiffness at this thickness.
- Print slow (about 20–30 mm/s), no retraction or very little.

## Checks
`knee_pads_check.py` runs on every part: one closed solid, 0.375 in thick, fits the U1 bed (270 x 270 mm),
no surface that needs supports, grooves wide enough for a 0.4 mm nozzle. All pass.
