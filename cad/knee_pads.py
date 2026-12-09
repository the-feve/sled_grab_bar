"""
TPU knee pads for the side panels (knee area) of two Polaris sleds.
  axys     - 2017 Pro RMK 800 (AXYS chassis)
  proride  - 2013 RMK 600 (Pro-Ride chassis)
Outlines: four simple sides (line or one arc) fitted to Matt's paper tracings of the LEFT knee panels
(photo with tape measure, 2026-12-09, about +/-3% from photo scale).
Print the paper templates (knee_pad_templates.pdf) and check the fit
before printing TPU. Both fit a Snapmaker U1 bed (270 x 270 mm) whole.

Units mm. Pad lies flat, back on the bed (Z=0), grip face up.
X = across the panel, Y = along it (0 = wide end, minus = toward narrow end).
Left pads are as traced (viewed from outside); right pads are mirrored.
Run:  python3 cad/knee_pads.py   -> STL + STEP files in cad/knee_pads/
"""
import math, os
import cadquery as cq

IN = 25.4
THICK = 0.375 * IN       # pad thickness
CORNER_R = 0.3 * IN      # corner radius after the inset
INSET = 0.25 * IN        # footprint is this much smaller than the tracing, all round
CHAMFER = 3.0            # top edge chamfer (narrows upward: no overhang)
GROOVE_W = 3.0           # optional grip grooves (off by default: plain solid)
GROOVE_D = 1.5
GROOVE_PITCH = 20.0

# Traced LEFT-side outlines, inches, wide end at Y=0. Each pad has four
# sides, in order round the pad. A side with 2 points is a straight line;
# with 3 points it is one gentle arc through them (no wiggles possible).
# Points are read from the tracings; all arcs bow outward.
SLEDS = {
    "axys": [  # 2017 Pro RMK 800
        [(3.80, 0.00), (1.89, -0.10), (0.81, -0.22)],   # top (wide end)
        [(0.00, -1.08), (0.00, -9.18)],                 # long side
        [(0.30, -10.16), (2.66, -9.94)],                # bottom
        [(2.87, -9.87), (4.10, -0.30)],                 # long side
    ],
    "proride": [  # 2013 RMK 600
        [(4.45, -0.16), (2.36, 0.00), (0.69, -0.02)],   # top
        [(0.00, -1.39), (0.22, -4.96), (0.63, -8.85)],  # long side
        [(0.95, -9.47), (1.97, -9.53), (4.39, -9.35)],  # bottom
        [(4.65, -8.92), (4.65, -0.77)],                 # long side
    ],
}
BIG = 2000.0


def _circle(a, b, c):
    """Centre and radius of the circle through 3 points."""
    (ax, ay), (bx, by), (cx, cy) = a, b, c
    d = 2 * (ax * (by - cy) + bx * (cy - ay) + cx * (ay - by))
    if abs(d) < 1e-9:
        return None
    ux = ((ax**2 + ay**2) * (by - cy) + (bx**2 + by**2) * (cy - ay) + (cx**2 + cy**2) * (ay - by)) / d
    uy = ((ax**2 + ay**2) * (cx - bx) + (bx**2 + by**2) * (ax - cx) + (cx**2 + cy**2) * (bx - ax)) / d
    return (ux, uy), math.hypot(ax - ux, ay - uy)


def region(sides, inset, h):
    """Prism of height h: the pad outline shrunk by `inset` mm (sharp corners).
    Built as the overlap of one half-plane or disc per side, so it is convex."""
    sides = [[(x * IN, y * IN) for x, y in sd] for sd in sides]
    allp = [p for sd in sides for p in sd]
    cen = (sum(p[0] for p in allp) / len(allp), sum(p[1] for p in allp) / len(allp))
    out = None
    for sd in sides:
        circ = _circle(*sd) if len(sd) == 3 else None
        if circ:
            (ux, uy), r = circ
            r_ = r - inset
            if r_ < math.hypot(cen[0] - ux, cen[1] - uy):
                raise ValueError("arc bows inward; not supported")
            piece = cq.Workplane("XY").center(ux, uy).circle(r_).extrude(h)
        else:
            (x1, y1), (x2, y2) = sd[0], sd[-1]
            L = math.hypot(x2 - x1, y2 - y1)
            nx, ny = (y2 - y1) / L, -(x2 - x1) / L          # unit normal
            if (cen[0] - x1) * nx + (cen[1] - y1) * ny < 0:  # point it inward
                nx, ny = -nx, -ny
            ox, oy = x1 + nx * inset, y1 + ny * inset
            tx, ty = -ny, nx
            quad = [(ox + tx * BIG, oy + ty * BIG), (ox - tx * BIG, oy - ty * BIG),
                    (ox - tx * BIG + nx * BIG, oy - ty * BIG + ny * BIG),
                    (ox + tx * BIG + nx * BIG, oy + ty * BIG + ny * BIG)]
            piece = cq.Workplane("XY").polyline(quad).close().extrude(h)
        out = piece if out is None else out.intersect(piece)
    return out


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


def make_pad(sides, grip=False, mirror=False):
    pad = region(sides, INSET, THICK).edges("|Z").fillet(CORNER_R)
    pad = pad.faces(">Z").edges().chamfer(CHAMFER)
    if grip:
        # keep grooves off the outer 12 mm so the edges stay solid
        bb = pad.val().BoundingBox()
        keep = region(sides, INSET + 12, THICK + 2)
        g = grip_cutter(bb.xlen, bb.ylen).translate((bb.xmin, bb.ymax, 0))
        pad = pad.cut(g.intersect(keep))
    if mirror:
        pad = pad.mirror("YZ")
    return pad


def make_test_section(sides, keep=0.5, mirror=False):
    """Top `keep` fraction of the pad's length (wide end, main knee contact).
    A finished short pad: same corner radius and top chamfer all round."""
    bb = region(sides, INSET, THICK).val().BoundingBox()
    L = bb.ylen * keep
    box = (cq.Workplane("XY").center((bb.xmin + bb.xmax) / 2, bb.ymax - L / 2)
           .rect(bb.xlen + 2, L).extrude(THICK))
    sec = region(sides, INSET, THICK).intersect(box).edges("|Z").fillet(CORNER_R)
    sec = sec.faces(">Z").edges().chamfer(CHAMFER)
    return sec.mirror("YZ") if mirror else sec


if __name__ == "__main__":
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "knee_pads")
    os.makedirs(out, exist_ok=True)
    parts = {}
    for name, d in SLEDS.items():
        parts[f"test_section_{name}_left"] = make_test_section(d)
        parts[f"test_section_{name}_right"] = make_test_section(d, mirror=True)
        parts[f"knee_pad_{name}_left"] = make_pad(d)
        parts[f"knee_pad_{name}_right"] = make_pad(d, mirror=True)
    for name, p in parts.items():
        cq.exporters.export(p, os.path.join(out, name + ".stl"), tolerance=0.02, angularTolerance=0.05)
        cq.exporters.export(p, os.path.join(out, name + ".step"))
        print("wrote", name)
