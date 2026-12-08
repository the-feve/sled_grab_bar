"""
TPU knee pads for the side panels (knee area) of two Polaris sleds.
  axys     - 2017 Pro RMK 800 (AXYS chassis)
  proride  - 2013 RMK 600 (Pro-Ride chassis)
Sizes are first guesses from tape-measure photos. Print the paper
templates (knee_pad_templates.pdf) and check the fit before printing TPU.

Units mm. Pad lies flat, back on the bed (Z=0), grip face up.
X = across the panel (0 = seat-side edge, straight).
Y = along the panel (0 = top crease, minus = down toward the running board).
Run:  python3 cad/knee_pads.py   -> STL + STEP files in cad/knee_pads/
"""
import math, os
import cadquery as cq

IN = 25.4
THICK = 0.375 * IN       # pad thickness
CORNER_R = 0.75 * IN     # outline corner radius
CHAMFER = 3.0            # top edge chamfer (narrows upward: no overhang)
GROOVE_W = 3.0           # grip grooves (diamond grid) on the top face
GROOVE_D = 1.5
GROOVE_PITCH = 20.0

# Outline per sled: top width, bottom width, length (in). The seat-side
# edge is straight; the outer (red panel) edge slants in toward the bottom.
SLEDS = {
    "axys":    dict(top_w=6.0, bot_w=5.0, length=9.5),
    "proride": dict(top_w=6.0, bot_w=5.0, length=9.0),
}


def outline_pts(top_w, bot_w, length):
    """Trapezoid corners (mm), right-hand pad, counter-clockwise."""
    t, b, L = top_w * IN, bot_w * IN, length * IN
    return [(0, -L), (b, -L), (t, 0), (0, 0)]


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


def make_pad(top_w, bot_w, length, grip=True, mirror=False):
    pts = outline_pts(top_w, bot_w, length)
    pad = cq.Workplane("XY").polyline(pts).close().extrude(THICK)
    pad = pad.edges("|Z").fillet(CORNER_R)
    pad = pad.faces(">Z").edges().chamfer(CHAMFER)
    if grip:
        # keep grooves off the outer 12 mm so the edges stay solid
        w, L = max(top_w, bot_w) * IN, length * IN
        keep = (cq.Workplane("XY").polyline(pts).close().offset2D(-12)
                .extrude(THICK + 2))
        pad = pad.cut(grip_cutter(w, L).intersect(keep))
    if mirror:
        pad = pad.mirror("YZ")
    return pad


def make_coupon(size=3.0):
    """Infill test square, same thickness and grip as the pads."""
    s = size * IN
    c = (cq.Workplane("XY").rect(s, s).extrude(THICK)
         .edges("|Z").fillet(6).faces(">Z").edges().chamfer(CHAMFER))
    keep = cq.Workplane("XY").rect(s - 16, s - 16).extrude(THICK + 2)
    g = grip_cutter(s, s).translate((-s / 2, s / 2, 0))
    return c.cut(g.intersect(keep))


if __name__ == "__main__":
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "knee_pads")
    os.makedirs(out, exist_ok=True)
    parts = {"infill_test_coupon": make_coupon()}
    for name, d in SLEDS.items():
        parts[f"knee_pad_{name}_right"] = make_pad(**d)
        parts[f"knee_pad_{name}_left"] = make_pad(**d, mirror=True)
    for name, p in parts.items():
        cq.exporters.export(p, os.path.join(out, name + ".stl"), tolerance=0.05)
        cq.exporters.export(p, os.path.join(out, name + ".step"))
        print("wrote", name)
