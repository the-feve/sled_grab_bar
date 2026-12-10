# Handoff

## Projects in this repo
1. **Paracord grab handle** (2017 Pro RMK). See `README.md`. Done.
2. **TPU knee pads** for the 2017 Pro RMK (AXYS) and 2013 RMK 600 (Pro-Ride). See `cad/knee_pads/README.md`.

## Knee pads: current state (v2, 2026-12-10)
- Model: `cad/knee_pads.py` (CadQuery). Check + paper templates: `cad/knee_pads_check.py`.
- Test prints (top half, 0.375 in) fit well. v2 from Matt's feedback: 0.625 in thick,
  2.5 in past the old split, AXYS +0.75 in wide.
- QDW logos cut in the top: text 0.5 mm, tree 1 mm with 45° walls. Logo outlines traced from
  PNGs (`cad/logos/`, `tools/trace_logos.py`).
- Output is STEP only (Matt asked). All parts pass the print check.

## Next
- Matt prints v2 and checks fit, feel and logo detail ("DESIGN WORKS" strokes are about 0.8 mm).
- If Matt sends SVG logos, swap them in for cleaner edges.

## Setup
`pip install cadquery matplotlib` (plus `opencv-python-headless` only to re-trace logos)
