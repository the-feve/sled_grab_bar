# Handoff

## Projects in this repo
1. **Paracord grab handle** (2017 Pro RMK). See `README.md`. Done.
2. **TPU knee pads** for the 2017 Pro RMK (AXYS) and 2013 RMK 600 (Pro-Ride). See `cad/knee_pads/README.md`.

## Knee pads: current state
- Model: `cad/knee_pads.py` (CadQuery). Check + paper templates: `cad/knee_pads_check.py`.
- Outlines from Matt's paper tracings of the left panels (photo, 2026-12-09). Right = mirror.
- Printer: Snapmaker U1 (270 x 270 mm). Both pads fit whole, no split needed.
- Outline: 4 sides fitted to the tracing (line, or one arc that bows out), inset 0.25 in, 0.3 in corners. No wiggles possible (Matt, 2026-12-09).
- Plain solids, no grip grooves (Matt, 2026-12-09). Grooves can come back with grip=True.
- All parts pass the print check.

## Next
- Matt checks the new 1:1 PDF against his tracings. Adjust `SLEDS` points if off.
- Matt prints the middle-50% test sections, checks contour on the sleds, picks an infill.
- Possible later: back-side relief grooves if a pad must bend over a panel crease.

## Setup
`pip install cadquery matplotlib`
