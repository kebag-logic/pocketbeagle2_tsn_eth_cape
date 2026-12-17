"""Picture of the saved board pads plus a planned copper set (SVG -> PNG with rsvg-convert)."""
import subprocess, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from model import outline

COL = {'F.Cu': '#e03030', 'B.Cu': '#3070e0'}


def _path(poly):
    if poly.geom_type == 'MultiPolygon':
        return ' '.join(_path(g) for g in poly.geoms)
    d = 'M ' + ' L '.join(f'{x:.3f},{y:.3f}' for x, y in poly.exterior.coords) + ' Z'
    for r in poly.interiors:
        d += ' M ' + ' L '.join(f'{x:.3f},{y:.3f}' for x, y in r.coords) + ' Z'
    return d


def view(path, bbox, pads, plan, scale=40, layers=('B.Cu', 'F.Cu'), labels=True):
    x0, y0, x1, y1 = bbox
    W, H = (x1 - x0) * scale, (y1 - y0) * scale
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W:.0f}" height="{H:.0f}" viewBox="{x0} {y0} {x1 - x0} {y1 - y0}">',
         f'<rect x="{x0}" y="{y0}" width="{x1 - x0}" height="{y1 - y0}" fill="#101010"/>',
         f'<path d="{_path(outline())}" fill="#0b2010" stroke="#e0e020" stroke-width="0.06"/>']
    g = 1.0
    xx = int(x0 // g) * g
    while xx <= x1:
        o.append(f'<line x1="{xx}" y1="{y0}" x2="{xx}" y2="{y1}" stroke="#ffffff" stroke-opacity="{0.16 if round(xx) % 5 == 0 else 0.05}" stroke-width="0.02"/>')
        if round(xx) % (5 if scale < 60 else 1) == 0:
            o.append(f'<text x="{xx + 0.05}" y="{y0 + 0.45}" font-size="0.4" fill="#aaaaaa">{xx:.0f}</text>')
        xx += g
    yy = int(y0 // g) * g
    while yy <= y1:
        o.append(f'<line x1="{x0}" y1="{yy}" x2="{x1}" y2="{yy}" stroke="#ffffff" stroke-opacity="{0.16 if round(yy) % 5 == 0 else 0.05}" stroke-width="0.02"/>')
        if round(yy) % (5 if scale < 60 else 1) == 0:
            o.append(f'<text x="{x0 + 0.05}" y="{yy - 0.05}" font-size="0.4" fill="#aaaaaa">{yy:.0f}</text>')
        yy += g
    for L in layers:
        for it in plan.items:
            if it['kind'] == 'seg' and it['layers'][0] == L:
                (ax, ay), (bx, by) = it['a'], it['b']
                o.append(f'<line x1="{ax}" y1="{ay}" x2="{bx}" y2="{by}" stroke="{COL[L]}" stroke-opacity="0.8" stroke-width="{it["w"]}" stroke-linecap="round"/>')
    for p in pads:
        if not p.layers:
            continue
        smd_b = p.layers == ['B.Cu']
        tht = len(p.layers) > 1
        c = '#b08a30' if tht else ('#5080c0' if smd_b else '#c0c0c0')
        if p.net == 'GND':
            c = '#607060' if not tht else '#708050'
        o.append(f'<path d="{_path(p.poly)}" fill="{c}" fill-opacity="{0.55 if tht else 0.6}"/>')
        if labels and p.num and (p.ref[0] not in 'JU' or p.ref in ('U3', 'U4')) and p.num == '1':
            cx, cy = p.center
            o.append(f'<text x="{cx}" y="{cy - 0.38}" font-size="0.3" fill="#ffffff" text-anchor="middle">{p.ref}</text>')
    for it in plan.items:
        if it['kind'] == 'via':
            o.append(f'<circle cx="{it["x"]}" cy="{it["y"]}" r="{it["d"] / 2}" fill="#e0e0e0" stroke="#20c020" stroke-width="0.04"/>')
            o.append(f'<circle cx="{it["x"]}" cy="{it["y"]}" r="{it["drill"] / 2}" fill="#101010"/>')
    o.append('</svg>')
    open(path + '.svg', 'w').write('\n'.join(o))
    subprocess.run(['rsvg-convert', path + '.svg', '-o', path + '.png'], check=True)
    return path + '.png'
