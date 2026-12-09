"""
TPU knee pads for the side panels (knee area) of two Polaris sleds.
  axys     - 2017 Pro RMK 800 (AXYS chassis)
  proride  - 2013 RMK 600 (Pro-Ride chassis)
Outlines come from Matt's paper tracings of the LEFT knee panels
(photo with tape measure, 2026-12-09, about +/-3% from photo scale).
Print the paper templates (knee_pad_templates.pdf) and check the fit
before printing TPU. Both fit a Snapmaker U1 bed (270 x 270 mm) whole.

Units mm. Pad lies flat, back on the bed (Z=0), grip face up.
X = across the panel, Y = along it (0 = wide end, minus = toward narrow end).
Left pads are as traced (viewed from outside); right pads are mirrored.
Run:  python3 cad/knee_pads.py   -> STL + STEP files in cad/knee_pads/
"""
import math, os
import numpy as np
from scipy.interpolate import splprep, splev
import cadquery as cq

IN = 25.4
THICK = 0.375 * IN       # pad thickness
CORNER_R = 0.3 * IN      # corner radius after the inset
INSET = 0.25 * IN        # footprint is this much smaller than the tracing, all round
SMOOTH = 0.4             # spline smoothing, mm RMS off the traced outline
CHAMFER = 3.0            # top edge chamfer (narrows upward: no overhang)
GROOVE_W = 3.0           # optional grip grooves (off by default: plain solid)
GROOVE_D = 1.5
GROOVE_PITCH = 20.0

# Traced LEFT-side outlines, inches, wide end at Y=0.
SLEDS = {
    "axys": [  # 2017 Pro RMK 800, 4.1 x 10.2 in
        (3.97, -0.05), (3.80, 0.00), (1.89, -0.10), (0.81, -0.22), (0.33, -0.34),
        (0.10, -0.65), (0.00, -1.08), (0.00, -9.18), (0.05, -10.00), (0.30, -10.16),
        (2.66, -9.94), (2.87, -9.87), (4.10, -0.30), (4.08, -0.13)],
    "proride": [  # 2013 RMK 600, 4.65 x 9.5 in
        (4.45, -0.16), (2.36, 0.00), (0.69, -0.02), (0.20, -0.08), (0.06, -0.18),
        (0.00, -0.60), (0.00, -1.39), (0.22, -4.96), (0.63, -8.85), (0.74, -9.30),
        (0.95, -9.47), (1.97, -9.53), (4.39, -9.35), (4.59, -9.22), (4.65, -8.92),
        (4.65, -0.77), (4.60, -0.30)],
}


def outline(pts_in):
    """Closed 2D outline (mm): tracing inset by INSET, corners rounded,
    then fitted with one smooth periodic spline (no flat segments)."""
    pts = [(x * IN, y * IN) for x, y in pts_in]
    r = CORNER_R + INSET
    w = (cq.Workplane("XY").polyline(pts).close()
         .offset2D(-r, "intersection").offset2D(r - INSET, "arc")).val()
    n = 400
    xy = np.array([[v.x, v.y] for v in (w.positionAt(i / n) for i in range(n))])
    tck, _ = splprep(xy.T, s=n * SMOOTH ** 2, per=1)
    # re-sample evenly along the edge (about every 4 mm) and interpolate
    d = np.array(splev(np.linspace(0, 1, 4001), tck)).T
    arc = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(d, axis=0).T))])
    m = int(arc[-1] / 4)
    idx = np.searchsorted(arc, np.linspace(0, arc[-1], m + 1)[:-1])
    sp = [cq.Vector(float(a), float(b), 0) for a, b in d[idx]]
    return cq.Workplane("XY").spline(sp, periodic=True).close()


def grip_cutter(w, L):
    """Diamond grid of grooves covering a w x L box (y from -L to 0)."""
    span = math.hypot(w, L) * 1.2
    n = int(span / 2 / GROOVE_PITCH) + 1
    pts = [(i * GROOVE_PITCH, 0) for i in range(-n, n + 1)]
    cut = None
    for ang in (45, -45):
        # one extrude for all parallel grooves: much faster than unions
        g = (cq.Workplane("XY").workplane(offset=THICK - GROOVE_D)
             .center(w / 2, -L / 2).transformed(rotate=(0, 0, ang))
             .pushPoints(pts).rect(GROOVE_W, span).extrude(GROOVE_D + 1))
        cut = g if cut is None else cut.union(g)
    return cut


def make_pad(pts_in, grip=False, mirror=False):
    pad = outline(pts_in).extrude(THICK)
    pad = pad.faces(">Z").edges().chamfer(CHAMFER)
    if grip:
        # keep grooves off the outer 12 mm so the edges stay solid
        bb = pad.val().BoundingBox()
        keep = outline(pts_in).offset2D(-12).extrude(THICK + 2)
        g = grip_cutter(bb.xlen, bb.ylen).translate((bb.xmin, bb.ymax, 0))
        pad = pad.cut(g.intersect(keep))
    if mirror:
        pad = pad.mirror("YZ")
    return pad


def make_coupon(size=3.0, grip=False):
    """Infill test square, same thickness and grip as the pads."""
    s = size * IN
    c = (cq.Workplane("XY").rect(s, s).extrude(THICK)
         .edges("|Z").fillet(6).faces(">Z").edges().chamfer(CHAMFER))
    keep = cq.Workplane("XY").rect(s - 16, s - 16).extrude(THICK + 2)
    g = grip_cutter(s, s).translate((-s / 2, s / 2, 0))
    return c.cut(g.intersect(keep)) if grip else c


if __name__ == "__main__":
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "knee_pads")
    os.makedirs(out, exist_ok=True)
    parts = {"infill_test_coupon": make_coupon()}
    for name, d in SLEDS.items():
        parts[f"knee_pad_{name}_left"] = make_pad(d)
        parts[f"knee_pad_{name}_right"] = make_pad(d, mirror=True)
    for name, p in parts.items():
        cq.exporters.export(p, os.path.join(out, name + ".stl"), tolerance=0.02, angularTolerance=0.05)
        cq.exporters.export(p, os.path.join(out, name + ".step"))
        print("wrote", name)
