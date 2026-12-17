"""Rev C placement v2: every part on F.Cu, headers on B.Cu, PHY at rot 0 (MDI pins west). Offline what-if + checks + picture."""
import sys, json, math, subprocess
sys.path.insert(0, __import__('os').path.dirname(__import__('os').path.abspath(__file__)))
import geo
from shapely.geometry import box, Point, Polygon
from shapely import affinity
CX, CY = 196.56, 75.0
P = {
 'U2': (CX, CY, 0),
 # west side: supply-pin caps between the MDI pairs (pad 1 = rail, east)
 'C1': (191.5, 73.25, 180), 'C7': (191.5, 74.75, 180), 'C5': (191.5, 76.25, 180),
 'R22': (191.45, 77.9, 180),
 # crystal south of the PHY
 'X1': (194.56, 82.4, 180), 'C14': (198.0, 81.45, 0), 'C18': (191.55, 83.2, 270),
 'C2': (198.3, 79.9, 0),
 # RX series resistors (pad 2 = PHY side): RD1..RD3 loop north, RD0 / RX_CLK go straight east
 'R19': (200.9, 69.9, 270), 'R18': (201.85, 69.9, 270), 'R17': (202.8, 69.9, 270),
 'R16': (203.9, 73.3, 180), 'R15': (203.9, 74.3, 180), 'C6': (201.6, 75.2, 0),
 # TX series resistors, south-east pocket (pad 2 = PHY side, north), one via each to B.Cu
 'R11': (200.6, 80.1, 90), 'R10': (201.55, 80.1, 90), 'R9': (202.5, 80.1, 90), 'R8': (203.45, 80.1, 90),
 'R14': (204.4, 80.1, 90),
 # 3V3 bulk, south-east pocket: two columns, GND pads facing each other
 'C22': (201.6, 83.3, 0), 'C12': (201.6, 84.25, 0), 'C20': (201.6, 85.2, 0),
 'C24': (203.5, 83.3, 180), 'C16': (203.5, 84.25, 180), 'C37': (203.5, 85.2, 180),
 # north escapes: LEDs, INT pull-up, pin 41 cap, RX_CTRL series R + straps, TX_CTRL series R
 'R23': (193.7, 69.9, 90), 'R27': (194.65, 69.9, 90), 'R24': (195.6, 69.9, 270),
 'C9': (197.8, 70.3, 0), 'R12': (198.81, 68.0, 270), 'R30': (197.35, 68.71, 180), 'R7': (197.35, 67.76, 0),
 'R13': (199.6, 69.9, 270),
 # chassis network next to the jack
 'C36': (202.6, 91.3, 0), 'R29': (202.6, 88.5, 0), 'C4': (188.3, 92.0, 0),
 # 1V1 LDO block, north centre
 'U3': (195.9, 62.7, 0),
 'C34': (193.3, 61.75, 90), 'C30': (193.3, 63.7, 270), 'C31': (198.7, 61.75, 270), 'C26': (198.7, 63.7, 90),
 'C21': (194.4, 65.35, 0), 'C23': (196.3, 65.35, 0), 'C25': (198.2, 65.35, 0),
 'C3': (194.4, 66.3, 0), 'C10': (196.3, 66.3, 0), 'C38': (198.2, 66.3, 0),
 'C17': (194.4, 60.0, 0), 'C27': (196.3, 60.0, 0), 'C13': (198.2, 60.0, 0),
 'TP8': (196.3, 57.9, 0), 'TP5': (193.6, 57.9, 0),
 # 2V5 LDO block, north-west
 'U4': (189.2, 67.9, 270),
 'C35': (187.45, 65.2, 0), 'C32': (189.35, 65.2, 0), 'C33': (191.5, 68.6, 90),
 'C8': (187.45, 70.9, 180), 'C11': (189.35, 70.9, 0), 'C39': (191.25, 70.9, 180),
 'C40': (191.85, 66.9, 0), 'C15': (191.85, 65.95, 0), 'C19': (191.85, 65.0, 0),
 'TP1': (191.8, 63.4, 0), 'TP6': (189.7, 63.0, 0), 'TP7': (190.6, 60.3, 0),
 # MDIO pull-ups at the header
 'R20': (187.7, 61.12, 0), 'R21': (187.7, 63.66, 0),
}
FRONT = {'TP1', 'TP6', 'TP8'}  # flip to F.Cu pending in KiCad
def build():
    fps = geo.load()
    for r in FRONT: fps[r].side = 'F.Cu'
    for r, (x, y, a) in P.items(): fps[r].place(x, y, a)
    return fps
def outline(m=0.0):
    x1, y1, x2, y2, r = 178.9576, 55.0, 214.25, 110.2725, 10.25
    return box(x1 + r, y1 + r, x2 - r, y2 - r).buffer(r - m, 64)
def check(fps, verbose=True):
    errs = []
    refs = list(fps)
    crt = {r: fps[r].courtyard() for r in refs}
    pads = {r: fps[r].pad_abs() for r in refs}
    inner = outline(0.5)
    for i, a in enumerate(refs):
        for b in refs[i+1:]:
            if crt[a] is None or crt[b] is None or fps[a].side != fps[b].side: continue
            if {a, b} <= {'U1', 'J2', 'J3'}: continue
            ov = crt[a].intersection(crt[b]).area
            if ov > 1e-4: errs.append(f"CRT {a}-{b} overlap {ov:.3f}")
    allp = []
    for r in refs:
        for p in pads[r]:
            th = p['kind'] in ('thru_hole', 'np_thru_hole')
            allp.append((r, p, {'F', 'B'} if th else {fps[r].side[0]}))
    for i, (r, p, lay) in enumerate(allp):
        if r in ('U1', 'J2', 'J3'): continue
        if p['num'] and r != 'J1' and not inner.contains(p['poly']): errs.append(f"EDGE {r}.{p['num']}")
        for (r2, q, lay2) in allp[i+1:]:
            if r2 == r or not (lay & lay2): continue
            if q['net'] == p['net'] and p['net'] and 'np_thru_hole' not in (q['kind'], p['kind']): continue
            th = 'thru_hole' in (p['kind'], q['kind']) or 'np_thru_hole' in (p['kind'], q['kind'])
            need = 0.6 if th and {r, r2} & {'U1', 'J2', 'J3'} else (0.2 if th else 0.15)
            d = p['poly'].distance(q['poly'])
            if d < need - 1e-6: errs.append(f"PAD {r}.{p['num']}[{p['net'][-12:]}] - {r2}.{q['num']}[{q['net'][-12:]}] {d:.3f} (<{need})")
    if verbose:
        for e in errs: print(e)
        print(len(errs), 'placement issues;', len([r for r in fps if r not in P and r not in ('U1','J1','J2','J3')]), 'parts not in table:',
              [r for r in fps if r not in P and r not in ('U1','J1','J2','J3')])
    return errs
COL = {'GND': '#777', '/VDD_3V3': '#d33', '/VDD_1V1': '#e90', '/VDD_2V5': '#c0c'}
def render(fps, path, extra=(), win=(178, 54, 215, 112), scale=26):
    x0, y0, x1, y1 = win
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{(x1-x0)*scale:.0f}" height="{(y1-y0)*scale:.0f}" viewBox="{x0} {y0} {x1-x0} {y1-y0}">',
         f'<rect x="{x0}" y="{y0}" width="{x1-x0}" height="{y1-y0}" fill="#111"/>']
    def poly(g, **kw):
        pts = ' '.join(f'{x:.3f},{y:.3f}' for x, y in g.exterior.coords)
        st = ' '.join(f'{k.replace("_","-")}="{v}"' for k, v in kw.items())
        o.append(f'<polygon points="{pts}" {st}/>')
    poly(outline(), fill='#0b2a12', stroke='#ee3', stroke_width=0.08)
    for r, f in fps.items():
        if r == 'U1': continue
        c = f.courtyard()
        if c is not None and f.side == 'F.Cu' : poly(c, fill='none', stroke='#f6f' if r != 'J1' else '#88f', stroke_width=0.04)
        if c is not None and f.side == 'B.Cu' : poly(c, fill='none', stroke='#246', stroke_width=0.04, stroke_dasharray='0.3 0.3')
    for r, f in fps.items():
        if r in ('J2', 'J3'): continue
        for p in f.pad_abs():
            if not p['num'] and p['kind'] != 'np_thru_hole': continue
            th = p['kind'] in ('thru_hole', 'np_thru_hole')
            col = COL.get(p['net'], '#3b6' if not th else '#c93')
            if 'RGMII_R' in p['net'] or 'RX_' in p['net']: col = '#4af'
            if 'RGMII_T' in p['net'] or 'TX_' in p['net'] or 'GTX' in p['net']: col = '#fa4'
            if 'MDI' in p['net'] and 'MDIO' not in p['net']: col = '#5f5'
            poly(p['poly'], fill=col, fill_opacity=0.85, stroke='none')
    for r, f in fps.items():
        if r in ('U1', 'J2', 'J3'): continue
        if f.side == 'F.Cu' and (r in P or r == 'J1'):
            o.append(f'<text x="{f.x:.2f}" y="{f.y+0.18:.2f}" font-size="0.55" fill="#fff" text-anchor="middle" font-family="monospace">{r}</text>')
    for e in extra: o.append(e)
    for gx in range(int(x0)+2, int(x1), 5):
        o.append(f'<text x="{gx}" y="{y0+0.8}" font-size="0.7" fill="#aaa" text-anchor="middle">{gx}</text><line x1="{gx}" y1="{y0+1}" x2="{gx}" y2="{y1}" stroke="#fff" stroke-opacity="0.08" stroke-width="0.03"/>')
    for gy in range(int(y0)+1, int(y1), 5):
        o.append(f'<text x="{x0+0.2}" y="{gy+0.25}" font-size="0.7" fill="#aaa">{gy}</text><line x1="{x0}" y1="{gy}" x2="{x1}" y2="{gy}" stroke="#fff" stroke-opacity="0.08" stroke-width="0.03"/>')
    o.append('</svg>')
    open(path + '.svg', 'w').write('\n'.join(o))
    subprocess.run(['rsvg-convert', path + '.svg', '-o', path + '.png'], check=True)
if __name__ == '__main__':
    fps = build(); check(fps)
    render(fps, __import__('os').path.join(__import__('tempfile').gettempdir(), 'revc_place'))
    if '--json' in sys.argv:
        print(json.dumps([dict(reference=r, x=x, y=y, rotation=a) for r, (x, y, a) in P.items()]))
