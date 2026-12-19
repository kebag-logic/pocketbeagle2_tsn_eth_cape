"""Simplified 3D model of the HanRun HR911130A jack (own work, sizes from the HanRun drawing, page 2: 16.0 x 21.2 x 13.3 mm).
Origin = footprint origin (middle of the two pegs), +Z up from the board, model Y = -footprint Y (KiCad convention).
Cavity, contacts, LED windows and shield tabs are read off the front view, so they are approximate.
usage: OUT=file.step freecadcmd make_j1_hr911130a.py"""
import os, re, traceback
import FreeCAD as App, Part
V = App.Vector


def box(x0, y0, z0, x1, y1, z1):                  # footprint coordinates, y flipped
    return Part.makeBox(x1 - x0, y1 - y0, z1 - z0, V(x0, -y1, z0))


def cyl(x, y, d, z0, z1):
    return Part.makeCylinder(d / 2, z1 - z0, V(x, -y, z0))


def colour(path, rgbs):
    """command-line FreeCAD writes no colours: add one STEP style per solid, in the order the solids were written"""
    t = open(path).read()
    solids = re.findall(r"#(\d+) = MANIFOLD_SOLID_BREP\(", t)
    assert len(solids) == len(rgbs), (len(solids), len(rgbs))
    ctx = re.search(r"#(\d+) = \( ?GEOMETRIC_REPRESENTATION_CONTEXT", t).group(1)
    n = max(int(x) for x in re.findall(r"^#(\d+) =", t, re.M)) + 1
    new, items = [], []
    for solid, (r, g, b) in zip(solids, rgbs):
        e = [f"COLOUR_RGB('',{r:.3f},{g:.3f},{b:.3f})", f"FILL_AREA_STYLE_COLOUR('',#{n})", f"FILL_AREA_STYLE('',(#{n + 1}))",
             f"SURFACE_STYLE_FILL_AREA(#{n + 2})", f"SURFACE_SIDE_STYLE('',(#{n + 3}))", f"SURFACE_STYLE_USAGE(.BOTH.,#{n + 4})",
             f"PRESENTATION_STYLE_ASSIGNMENT((#{n + 5}))", f"STYLED_ITEM('color',(#{n + 6}),#{solid})"]
        new += [f"#{n + i} = {x};" for i, x in enumerate(e)]
        items.append(f"#{n + 7}"); n += 8
    new.append(f"#{n} = MECHANICAL_DESIGN_GEOMETRIC_PRESENTATION_REPRESENTATION('',({','.join(items)}),#{ctx});")
    i = t.rindex("ENDSEC;")
    t = re.sub(r"FILE_NAME\(.*?\);", "FILE_NAME('HR911130A_simplified','2026-12-17T00:00:00',(''),(''),'FreeCAD','','');", t[:i] + "\n".join(new) + "\n" + t[i:], count=1, flags=re.S)
    open(path, 'w').write(t)


def main():
    X, Y0, Y1, H = 8.0, -10.4, 10.8, 13.3
    body = box(-X, Y0, 0, X, Y1, H)
    body = body.cut(box(-5.9, Y1 - 12, 3.2, 5.9, Y1 + .1, 10.9)).cut(box(-2.8, Y1 - 12, .6, 2.8, Y1 + .1, 3.3))   # plug, latch down
    for s in (-1, 1):
        a, b = sorted((s * 3.3, s * 6.5))
        body = body.cut(box(a, Y1 - 1, .9, b, Y1 + .1, 2.9))
    silver, gold, black = (.50, .50, .52), (.83, .69, .22), (.10, .10, .10)
    parts = [('shield', body, silver),
             ('cavity', box(-5.9, Y1 - 12, .6, 5.9, Y1 - 11.9, 10.9), (.05, .05, .05)),
             ('led_green', box(-6.5, Y1 - 1, .9, -3.3, Y1 + .02, 2.9), (.10, .75, .15)),
             ('led_yellow', box(3.3, Y1 - 1, .9, 6.5, Y1 + .02, 2.9), (.95, .80, .05))]
    for i in range(8):
        x = -3.57 + i * 1.02
        parts.append((f'contact{i + 1}', box(x - .2, Y1 - 11.9, 8.9, x + .2, Y1 - 4, 10.9), gold))
    for i in range(10):
        parts.append((f'pin{i + 1}', cyl(-5.715 + 1.27 * i, -8.89 if i % 2 == 0 else -6.35, .5, -3.5, .2), gold))
    for i, x in enumerate((-6.625, -4.085, 4.085, 6.625)):
        parts.append((f'pin{i + 11}', cyl(x, 4.9, .5, -3.5, .2), gold))
    for i, x in enumerate((-7.745, 7.745)):
        parts.append((f'shield_tab{i + 1}', box(x - .25, -3.75, -3.5, x + .25, -2.35, 1), silver))
    for i, x in enumerate((-5.715, 5.715)):
        parts.append((f'peg{i + 1}', cyl(x, 0, 3.1, -3.0, .2), black))
    out = os.environ['OUT']
    Part.makeCompound([p[1] for p in parts]).exportStep(out)
    colour(out, [p[2] for p in parts])
    b = Part.makeCompound([p[1] for p in parts]).BoundBox
    print('written', os.environ['OUT'], 'size %.2f x %.2f x %.2f' % (b.XLength, b.YLength, b.ZLength), flush=True)


try:
    main()
except Exception:
    traceback.print_exc()
os._exit(0)
