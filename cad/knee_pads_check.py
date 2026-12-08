"""
Print check + 1:1 paper templates for the knee pads.
Checks each part: one closed valid solid, thickness, fits the bed,
no downward-facing surface above the bed (no supports needed),
grooves wide enough for a 0.4 mm nozzle.
Run:  python3 cad/knee_pads_check.py   (exit code 1 on any failure)
"""
import os, sys
import cadquery as cq
import knee_pads as kp

BED = (300, 200)   # smallest bed we plan for (Snapmaker J1); A350 is bigger
NOZZLE = 0.4


def check(name, wp):
    s = wp.val()
    bb = s.BoundingBox()
    errs = []
    if not s.isValid():
        errs.append("not a valid solid")
    if len(wp.solids().vals()) != 1:
        errs.append(f"{len(wp.solids().vals())} solids, want 1")
    if abs(bb.zlen - kp.THICK) > 0.01 or abs(bb.zmin) > 0.01:
        errs.append(f"thickness {bb.zlen:.2f} mm")
    xy = sorted((bb.xlen, bb.ylen), reverse=True)
    if xy[0] > max(BED) or xy[1] > min(BED):
        errs.append(f"{bb.xlen:.0f} x {bb.ylen:.0f} mm does not fit bed")
    for f in s.Faces():
        n, c = f.normalAt(), f.Center()
        if n.z < -0.01 and c.z > 0.01:
            errs.append(f"downward face at z={c.z:.1f}")
            break
    if kp.GROOVE_W < 4 * NOZZLE:
        errs.append("grooves too narrow")
    print(f"{'PASS' if not errs else 'FAIL'}  {name}: {bb.xlen/25.4:.2f} x "
          f"{bb.ylen/25.4:.2f} x {bb.zlen/25.4:.3f} in, vol {s.Volume()/1000:.0f} cm3"
          + ("".join("\n      - " + e for e in errs)))
    return not errs


def templates(path):
    """One letter page per sled, pad outline at 1:1 with a 1 in check square."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.backends.backend_pdf import PdfPages
    with PdfPages(path) as pdf:
        for name, d in kp.SLEDS.items():
            pad = kp.make_pad(**d, grip=False)
            wire = pad.faces("<Z").val().outerWire()
            pts = [wire.positionAt(i / 400) for i in range(401)]
            fig = plt.figure(figsize=(8.5, 11))
            ax = fig.add_axes([0, 0, 1, 1])
            ax.set_xlim(0, 8.5); ax.set_ylim(0, 11); ax.axis("off")
            ox, oy = 1.25, 10.25   # top-left of pad (seat edge, top crease)
            ax.plot([ox + p.x / 25.4 for p in pts], [oy + p.y / 25.4 for p in pts], "k-", lw=1)
            ax.add_patch(plt.Rectangle((6.5, 0.5), 1, 1, fill=False, lw=1))
            ax.text(6.5, 1.6, "1 in square:\nmeasure it", fontsize=8)
            ax.text(ox, oy + 0.3, f"{name.upper()} knee pad, RIGHT side (flip paper for left)."
                    f"  {d['top_w']} in top, {d['bot_w']} in bottom, {d['length']} in long",
                    fontsize=9)
            ax.text(ox + 0.1, oy - 0.5, "Top edge: toward handlebar crease\n"
                    "Straight edge: seat side", fontsize=8)
            ax.text(0.5, 0.3, "Print at 100% / Actual size. Cut out, tape on the panel, check fit.",
                    fontsize=8)
            pdf.savefig(fig); plt.close(fig)
    print("wrote", path)


if __name__ == "__main__":
    ok = check("infill_test_coupon", kp.make_coupon())
    for name, d in kp.SLEDS.items():
        for m in (False, True):
            ok &= check(f"knee_pad_{name}_{'left' if m else 'right'}", kp.make_pad(**d, mirror=m))
    templates(os.path.join(os.path.dirname(os.path.abspath(__file__)),
                           "knee_pads", "knee_pad_templates.pdf"))
    sys.exit(0 if ok else 1)
