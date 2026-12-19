"""Assembly drawing (vector PDF): board outline, pads, courtyards and every reference on its part body.
Needs shapely and rsvg-convert.  usage: asm_drawing.py out.pdf"""
import os, subprocess, sys, tempfile
from model import load, outline
from crtyd import load_crtyd, placed

pads, fps, tracks = load()
cr = load_crtyd()
out = sys.argv[1]
X0, X1, Y0, Y1, S = 178.0, 215.5, 54.0, 134.0, 3.4            # window in mm, page mm per board mm


def page(side, title):
    flip = side == "B.Cu"                                    # the back is drawn as seen from the back
    px = lambda x: 15 + S * ((X1 - x) if flip else (x - X0))
    py = lambda y: 20 + S * (y - Y0)
    path = lambda g: "M" + " L".join(f"{px(x):.3f},{py(y):.3f}" for x, y in g.exterior.coords) + "Z"
    e = [f'<text x="105" y="12" font-size="4" text-anchor="middle">pocketbeagle2_ethernet_cap rev D - assembly {title}</text>',
         f'<path d="{path(outline())}" fill="none" stroke="#000" stroke-width="0.3"/>']
    for p in pads:
        if (side in p.layers and len(p.layers) == 1) or (p.drill and p.ref != "U1"):
            for g in getattr(p.poly, "geoms", [p.poly]):
                e.append(f'<path d="{path(g)}" fill="{"#d9b44a" if side in p.layers else "#dddddd"}" fill-opacity="0.6"/>')
    for ref, c in sorted(cr.items()):
        if c["side"] != side or ref == "U1":
            continue
        g = placed(c)
        x0, y0, x1, y1 = g.bounds
        w, h = x1 - x0, y1 - y0
        fs = max(0.55, min(2.5, max(w, h) / (0.62 * len(ref)), min(w, h) * 0.8)) * S
        cx, cy = px((x0 + x1) / 2), py((y0 + y1) / 2)
        rot = f' transform="rotate(-90 {cx:.3f} {cy:.3f})"' if h > w * 1.2 else ""
        e.append(f'<path d="{path(g)}" fill="none" stroke="#3050c0" stroke-width="0.1"/>')
        e.append(f'<text x="{cx:.3f}" y="{cy + fs * 0.36:.3f}" font-size="{fs:.3f}" text-anchor="middle" fill="#b00000"{rot}>{ref}</text>')
    return ('<svg xmlns="http://www.w3.org/2000/svg" width="210mm" height="297mm" viewBox="0 0 210 297" font-family="DejaVu Sans">'
            '<rect width="210" height="297" fill="#fff"/>' + "".join(e) + "</svg>")


with tempfile.TemporaryDirectory() as d:
    files = []
    for side, title in (("F.Cu", "PARTS SIDE (all SMD parts, J1 magjack, headers J2/J3)"), ("B.Cu", "OUTER SIDE (test pads TP1, TP5 only)")):
        files.append(os.path.join(d, side + ".svg"))
        open(files[-1], "w").write(page(side, title))
    subprocess.run(["rsvg-convert", "-f", "pdf", "-o", out, *files], check=True)
print("wrote", out)
