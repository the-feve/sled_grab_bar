"""
TPU knee pads for the side panels (knee area) of two Polaris sleds.
  axys     - 2017 Pro RMK 800 (AXYS chassis)
  proride  - 2013 RMK 600 (Pro-Ride chassis)
Outlines: four simple sides (line or one arc) fitted to Matt's paper tracings of the LEFT knee panels
(photo with tape measure, 2026-12-09, about +/-3% from photo scale).
Print the paper templates (knee_pad_templates.pdf) and check the fit
before printing TPU. Both fit a Snapmaker U1 bed (270 x 270 mm) whole.

Units mm. Pad lies flat, back on the bed (Z=0), top face up.
X = across the panel, Y = along it (0 = wide end, minus = toward narrow end).
Left pads are as traced (viewed from outside); right pads are mirrored.
Run:  python3 cad/knee_pads.py   -> STL + STEP files in cad/knee_pads/
"""
import json, math, os
import cadquery as cq

IN = 25.4
THICK = 0.625 * IN       # pad thickness (Matt, 2026-12-10)
CORNER_R = 0.3 * IN      # corner radius after the inset
INSET = 0.25 * IN        # footprint is this much smaller than the tracing, all round
CHAMFER = 3.0            # top edge chamfer (narrows upward: no overhang)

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

# Changes after the test prints (Matt, 2026-12-10):
WIDEN = {"axys": [0, 0.375, 0, 0.375]}  # in, per side, outward: AXYS +0.75 in wide
EXTRA_LEN = 2.5   # in: pad ends this far below the old half-length split line

# Logos, cut into the top face. Text: plain 0.5 mm deep. Tree: 1 mm deep, 45 deg walls.
LOGO_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "logos", "qdw_logos.json")
TEXT_W = 80.0     # mm, width of the QUIVER DESIGN WORKS logo
TEXT_TOP = 12.0   # mm, gap from the pad's top edge to the top of the text
TEXT_DEPTH = 0.5
TREE_H = 75.0     # mm, height of the tree logo, centred on the pad
TREE_DEPTH = 1.0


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
    `inset` is one number or one per side. Built as the overlap of one
    half-plane or disc per side, so it is convex."""
    insets = inset if isinstance(inset, (list, tuple)) else [inset] * len(sides)
    sides = [[(x * IN, y * IN) for x, y in sd] for sd in sides]
    allp = [p for sd in sides for p in sd]
    cen = (sum(p[0] for p in allp) / len(allp), sum(p[1] for p in allp) / len(allp))
    out = None
    for sd, inset in zip(sides, insets):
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


def body(name):
    """Left pad outline as a prism: tracing inset (AXYS widened), cut off
    EXTRA_LEN below the old half-length split, corners rounded, top chamfered."""
    sides = SLEDS[name]
    ins = [INSET - w * IN for w in WIDEN.get(name, [0] * len(sides))]
    full = region(sides, ins, THICK)
    bb = full.val().BoundingBox()
    L = bb.ylen / 2 + EXTRA_LEN * IN
    box = (cq.Workplane("XY").center((bb.xmin + bb.xmax) / 2, bb.ymax - L / 2)
           .rect(bb.xlen + 2, L).extrude(THICK))
    pad = full.intersect(box).edges("|Z").fillet(CORNER_R)
    return pad.faces(">Z").edges().chamfer(CHAMFER)


def x_span(pad, y):
    """Left and right x of the pad's bottom outline at height y."""
    w = pad.faces("<Z").val().outerWire()
    pts = [w.positionAt(i / 2000) for i in range(2001)]
    xs = [a.x + (b.x - a.x) * (y - a.y) / (b.y - a.y)
          for a, b in zip(pts, pts[1:]) if (a.y - y) * (b.y - y) < 0]
    return min(xs), max(xs)


def logo_polys(kind, scale, cx, cy, rot=0.0):
    """Logo outlines in mm: list of (outer, holes), centred on (cx, cy),
    turned `rot` radians (counter-clockwise)."""
    d = json.load(open(LOGO_FILE))[kind]
    c, s_ = math.cos(rot), math.sin(rot)
    f = lambda P: [(cx + (x * c - y * s_) * scale, cy + (x * s_ + y * c) * scale) for x, y in P]
    return [(f(s["outer"]), [f(h) for h in s["holes"]]) for s in d["shapes"]], d


def logo_layout(pad):
    """Where the two logos go on a pad (already mirrored if right side)."""
    bb = pad.val().BoundingBox()
    d = json.load(open(LOGO_FILE))
    ts = TEXT_W / d["text"]["w_px"]
    th = d["text"]["h_px"] * ts
    x0, x1 = x_span(pad, bb.ymax - TEXT_TOP - th / 2)
    cx = (x0 + x1) / 2
    # tilt the text to match the top edge: fit a line to the top edge over
    # the text's width, then sit the text TEXT_TOP below it, square to it
    w = pad.faces("<Z").val().outerWire()
    top = [(v.x, v.y) for v in (w.positionAt(i / 2000) for i in range(2000))
           if abs(v.x - cx) < TEXT_W / 2 and v.y > bb.ymax - 25]
    n = len(top)
    mx, my = sum(x for x, _ in top) / n, sum(y for _, y in top) / n
    a = (sum((x - mx) * (y - my) for x, y in top) / sum((x - mx) ** 2 for x, _ in top))
    rot = math.atan(a)
    ex, ey = cx, my + a * (cx - mx)                       # top edge above the centre
    off = TEXT_TOP + th / 2
    text = logo_polys("text", ts, ex + math.sin(rot) * off, ey - math.cos(rot) * off, rot)[0]
    ym = (bb.ymax + bb.ymin) / 2
    x0, x1 = x_span(pad, ym)
    tree = logo_polys("tree", TREE_H / d["tree"]["h_px"], (x0 + x1) / 2, ym)[0]
    return text, tree


def _cutter(polys, depth, taper=0):
    cut = None
    for outer, holes in polys:
        z = THICK - depth
        # tapered cut is built from the top face down so its walls slope inward
        o = (cq.Workplane("XY").workplane(offset=THICK).polyline(outer).close()
             .extrude(-depth, taper=taper)) if taper else \
            cq.Workplane("XY").workplane(offset=z).polyline(outer).close().extrude(depth + 1)
        for h in holes:
            hs = (cq.Workplane("XY").workplane(offset=THICK).polyline(h).close()
                  .extrude(-depth, taper=-taper)) if taper else \
                cq.Workplane("XY").workplane(offset=z - 1).polyline(h).close().extrude(depth + 3)
            o = o.cut(hs)
        cut = o if cut is None else cut.union(o)
    return cut


def make_pad(name, mirror=False, logos=True):
    pad = body(name)
    if mirror:
        pad = pad.mirror("YZ")       # mirror the outline only, never the logos
    if logos:
        text, tree = logo_layout(pad)
        tc = _cutter(tree, TREE_DEPTH, taper=45)
        bb = tc.val().BoundingBox()
        cx = (bb.xmin + bb.xmax) / 2
        tc = tc.union(tc.mirror("YZ", (cx, 0, 0)))   # trace is near-symmetric: make it exact
        pad = pad.cut(_cutter(text, TEXT_DEPTH)).cut(tc)
    return pad


if __name__ == "__main__":
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "knee_pads")
    os.makedirs(out, exist_ok=True)
    for name in SLEDS:
        for side, m in (("left", False), ("right", True)):
            p = make_pad(name, mirror=m)
            cq.exporters.export(p, os.path.join(out, f"knee_pad_{name}_{side}.step"))
            print("wrote", name, side)
