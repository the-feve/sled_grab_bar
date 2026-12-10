# TPU knee pads, v2 (2017 Pro RMK AXYS, 2013 RMK Pro-Ride)

![Top view of the pads](../../images/knee_pads_v2_preview.png)

Solid pads, 0.625 in thick, for the black knee panel between the red side panel and the seat.
Set the softness with slicer infill.

## Shape
- Outline from Matt's paper tracings of the **left** panels. Right pads are mirror copies.
- Straight long sides, one gentle arc at the top, 0.3 in round corners, 3 mm chamfer on the top edge.
- Pads end 2.5 in below the half-length split used for the test prints (Matt, 2026-12-10).
- AXYS is 0.75 in wider than the first version (0.375 in added to each long side).

## Logos (cut into the top face)
- QUIVER / DESIGN WORKS: 80 mm wide, 0.5 mm deep, tilted to follow the top edge.
- Three-arrow tree: 75 mm tall, centred, 1 mm deep with 45° walls (no supports needed).
- The logos read correctly on both left and right pads.
- Traced from small PNGs in `cad/logos/`. An SVG of either logo would give cleaner edges.

## Files
| File | Size |
|---|---|
| `knee_pad_axys_left/right.step` | 2017 Pro RMK 800: 4.32 x 7.35 x 0.625 in |
| `knee_pad_proride_left/right.step` | 2013 RMK 600: 4.18 x 7.02 x 0.625 in |
| `knee_pad_templates.pdf` | 1:1 paper outlines (left side; flip for right) |

STEP only. Snapmaker Orca opens STEP directly.

## Rebuild
`python3 cad/knee_pads.py && cd cad && python3 knee_pads_check.py`

The check runs on every pad: one closed solid, 0.625 in thick, fits the U1 bed (270 x 270 mm),
no surface that needs supports, logo cuts present and no deeper than 1 mm. All pass.

## TPU print notes
- Bed 45–50 °C on the carbon plate, clean with alcohol. No heat soak needed.
- Chamber mode: weak or strong cooling, not keep-warm.
- Nozzle 220–230 °C, 20–30 mm/s, little or no retraction.
