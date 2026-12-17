"""Rev C placement v3: every part on F.Cu, headers on B.Cu, PHY above the jack with its MDI pins facing it (rot 90),
every supply pin with its 100n beside it. Offline what-if + checks + picture."""
import sys, json, math, subprocess
sys.path.insert(0, __import__('os').path.dirname(__import__('os').path.abspath(__file__)))
import geo
from shapely.geometry import box, Point, Polygon
from shapely import affinity
CX, CY = 196.56, 85.8
# 0402 pad 1 sits west at rot 0, south at 90, east at 180, north at 270
P = {
 'U2': (CX, CY, 90),            # MDI pins 1-12 face the jack (south), RGMII north, crystal pins south-east
 # south: 100n of pins 3 / 6 / 9 between the MDI pairs (pad 1 = pin side, north)
 'C1': (194.81, 90.86, 270), 'C7': (196.31, 90.86, 270), 'C5': (197.81, 90.86, 270),
 # RBIAS resistor on pin 12, east of pair 3; 1u of pin 6 on the 1V1 bar
 'R22': (199.92, 90.86, 270), 'C25': (201.9, 92.0, 0),
 # west column, one part per pin: TX_CTRL, (RX_CTRL passes), pin 41, pin 42, INT pull-up, LED_2, LED_0
 'R13': (191.45, 82.8, 0), 'C9': (191.5, 84.7, 180), 'C13': (191.5, 85.65, 180), 'R24': (191.0, 58.2, 0),
 'R27': (191.45, 87.55, 180), 'R23': (191.45, 88.5, 180),
 # RX_CTRL series resistor with its two strap resistors on the pin side
 'R12': (190.2, 81.38, 270), 'R30': (189.35, 83.55, 180), 'R7': (189.35, 84.5, 0),
 # west: 2V5 bulk on the trunk from U4, 1u of pin 42, 3V3 bulk next to header pin J3.23
 'C8': (187.5, 81.9, 0), 'C11': (187.5, 82.85, 0), 'C15': (187.5, 83.8, 0), 'C19': (187.5, 84.75, 0), 'C17': (191.5, 86.6, 180),
 'C16': (187.5, 86.65, 180), 'C22': (187.5, 87.57, 180), 'C24': (189.32, 87.6, 0),
 # jack: chassis capacitor across the moat at the tip of the chassis tab, centre-tap capacitor at pin 1,
 # bleed resistor across the moat at the other shield tab
 'C36': (188.9, 90.85, 270), 'C4': (191.08, 92.2, 270), 'R29': (208.1, 106.65, 180),
 # north: 100n + 1u of pins 31 / 30 in two columns between the RX and the TX resistor rows
 'C10': (196.09, 80.64, 90), 'C6': (197.03, 80.64, 90), 'C21': (196.09, 78.5, 270), 'C20': (197.03, 78.5, 270),
 'R19': (191.35, 78.7, 270), 'R18': (192.3, 78.7, 270), 'R17': (193.25, 78.7, 270), 'R16': (194.2, 78.7, 270), 'R15': (195.15, 78.7, 270),
 'R14': (197.97, 78.7, 270), 'R8': (198.92, 78.7, 270), 'R9': (199.87, 78.7, 270), 'R10': (200.82, 78.7, 270), 'R11': (201.77, 78.7, 270),
 # east: pin 24 and pin 19 capacitors, crystal with its load capacitors
 'C3': (201.62, 83.05, 0), 'C23': (201.62, 82.1, 0), 'C2': (201.62, 85.55, 0), 'C12': (201.62, 84.6, 0),
 'X1': (203.2, 88.55, 270), 'C14': (203.0, 85.1, 90), 'C18': (203.75, 91.55, 0),
 # 1V1 LDO block, north centre
 'U3': (195.9, 62.7, 0),
 'C34': (193.3, 61.75, 90), 'C30': (193.3, 63.7, 270), 'C31': (198.7, 61.75, 270), 'C26': (198.7, 63.7, 90),
 'C38': (198.2, 65.35, 180), 'C27': (195.2, 65.35, 0),
 'TP8': (196.3, 57.9, 0), 'TP5': (193.6, 57.9, 0),
 # 2V5 LDO block, north-west
 'U4': (189.2, 67.9, 270),
 'C35': (187.45, 65.2, 0), 'C32': (189.35, 65.2, 0), 'C33': (191.5, 68.6, 90),
 'C39': (191.25, 70.9, 180), 'C40': (191.85, 66.9, 0), 'C37': (189.35, 70.9, 0),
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
