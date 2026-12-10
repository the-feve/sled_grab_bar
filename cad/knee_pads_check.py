"""
Print check + 1:1 paper templates for the knee pads.
Checks each part: one closed valid solid, thickness, fits the U1 bed,
no downward-facing surface above the bed (no supports needed),
logo cuts present and no deeper than planned.
Run:  python3 cad/knee_pads_check.py   (exit code 1 on any failure)
"""
import os, sys
import cadquery as cq
import knee_pads as kp

BED = (270, 270)   # Snapmaker U1


def check(name, wp, logos=True):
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
    if logos:
        plain = kp.body(name.split("_")[2])
        lost = plain.val().Volume() - s.Volume()
        if lost < 100:
            errs.append(f"logo cuts missing ({lost:.0f} mm3 removed)")
        lowest = min(f.Center().z for f in s.Faces() if f.normalAt().z > 0.99)
        if lowest < kp.THICK - kp.TREE_DEPTH - 0.01 and lowest > 0.01:
            errs.append(f"cut too deep: floor at z={lowest:.2f}")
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
        for name in kp.SLEDS:
            pad = kp.body(name)
            wire = pad.faces("<Z").val().outerWire()
            pts = [wire.positionAt(i / 400) for i in range(401)]
            fig = plt.figure(figsize=(8.5, 11))
            ax = fig.add_axes([0, 0, 1, 1])
            ax.set_xlim(0, 8.5); ax.set_ylim(0, 11); ax.axis("off")
            ox, oy = 1.0, 10.6   # top-left of pad
            ax.plot([ox + p.x / 25.4 for p in pts], [oy + p.y / 25.4 for p in pts], "k-", lw=1)
            ax.add_patch(plt.Rectangle((6.5, 0.5), 1, 1, fill=False, lw=1))
            ax.text(6.5, 1.6, "1 in square:\nmeasure it", fontsize=8)
            bb = pad.val().BoundingBox()
            ax.text(6.0, 9.6, f"{name.upper()}\nLEFT pad outline.\nFlip paper for right.\n"
                    f"{bb.xlen/25.4:.2f} x {bb.ylen/25.4:.2f} in", fontsize=9)
            ax.text(0.5, 0.15, "Print at 100% / Actual size. Cut out, tape on the panel, check fit.",
                    fontsize=8)
            pdf.savefig(fig); plt.close(fig)
    print("wrote", path)


if __name__ == "__main__":
    ok = True
    for name in kp.SLEDS:
        for m in (False, True):
            ok &= check(f"knee_pad_{name}_{'right' if m else 'left'}", kp.make_pad(name, mirror=m))
    templates(os.path.join(os.path.dirname(os.path.abspath(__file__)),
                           "knee_pads", "knee_pad_templates.pdf"))
    sys.exit(0 if ok else 1)
