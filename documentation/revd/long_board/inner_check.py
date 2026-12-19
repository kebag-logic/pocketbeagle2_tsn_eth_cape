#!/usr/bin/env python3
"""Checker for the rev D "long board" plan (inner_plan.json): PocketBeagle 2 Ethernet cape, RTL8211F-CG.

Reads only: inner_plan.json (the plan), inputs/long_pads.json (J1/J2/J3 pads), inputs/revd2.net (netlist) and the
library footprints copied to inputs/*.kicad_mod.  Every placed part gets its real pads and its real courtyard.

usage:  inner_check.py [plan.json]            run all checks, print the report
        inner_check.py --faults               also inject deliberate faults and show that each one is caught
        inner_check.py --draw                 write all.png and phy.png (needs rsvg-convert)
Board coordinates in mm, y down, seen from the component side (F.Cu).
"""
import json, math, os, re, subprocess, sys, copy
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import unary_union
from shapely.strtree import STRtree
from shapely import affinity

HERE = os.path.dirname(os.path.abspath(__file__))
INP = os.path.join(HERE, 'inputs')
CLR = 0.15            # copper clearance
CLR_CHASSIS = 0.30    # anything to the chassis island
CLR_NPTH = 0.30       # copper to an unplated hole
EDGE = 0.50           # copper to board edge
PLANE_MARGIN = 0.25   # lane centre-line inside the ground plane edge
VIA_D = 0.45
RES, VIA_LEN = 1.02, 1.6
LAYERS = ('F', 'In1', 'In2', 'B')
LNAME = {'F.Cu': 'F', 'In1.Cu': 'In1', 'In2.Cu': 'In2', 'B.Cu': 'B'}
OUTLINE = (178.9576, 55.0, 214.25, 127.7725, 10.25)
PB_EDGE_Y = 110.2
J1_POS, J2_POS, J3_POS = (196.562, 121.55), (182.59, 61.12), (207.99, 61.12)
MOD = {'RD0': 45.94, 'RD1': 38.61, 'RD2': 38.39, 'RD3': 37.08, 'RX_CLK': 56.00, 'RX_CTRL': 34.31,
       'TD0': 30.03, 'TD1': 50.59, 'TD2': 19.95, 'TD3': 8.35, 'TX_CLK': 62.03, 'TX_CTRL': 74.32}
REVC_VIAS = {'RD0': 0, 'RD1': 0, 'RD2': 0, 'RD3': 0, 'RX_CLK': 0, 'RX_CTRL': 0, 'TD0': 1, 'TD1': 1, 'TD2': 1, 'TD3': 1,
             'TX_CLK': 1, 'TX_CTRL': 2}
OLD_VIAS = {'RD0': 0, 'RD1': 0, 'RD2': 0, 'RD3': 0, 'RX_CLK': 0, 'RX_CTRL': 0, 'TD0': 1, 'TD1': 1, 'TD2': 1, 'TD3': 1,
            'TX_CLK': 0, 'TX_CTRL': 1}
# lane: (PHY pin, series resistor, header pad)
LANES = {'RX_CLK': (27, 'R15', 'J2.34'), 'RX_CTRL': (26, 'R12', 'J2.19'), 'RD0': (25, 'R16', 'J2.27'), 'RD1': (24, 'R17', 'J2.25'),
         'RD2': (23, 'R18', 'J2.23'), 'RD3': (22, 'R19', 'J2.21'), 'TX_CLK': (20, 'R14', 'J2.35'), 'TX_CTRL': (19, 'R13', 'J2.2'),
         'TD0': (18, 'R8', 'J2.4'), 'TD1': (17, 'R9', 'J3.31'), 'TD2': (16, 'R10', 'J3.10'), 'TD3': (15, 'R11', 'J3.19')}
MDI = {0: ((1, 'J1.2'), (2, 'J1.3')), 1: ((4, 'J1.4'), (5, 'J1.7')), 2: ((6, 'J1.5'), (7, 'J1.6')), 3: ((9, 'J1.8'), (10, 'J1.9'))}
SUPPLY_PINS = {29: 'DVDD33', 28: 'DVDD_RG', 11: 'AVDD33', 40: 'AVDD33', 3: 'AVDD10', 8: 'AVDD10', 38: 'AVDD10', 21: 'DVDD10'}


# ----------------------------------------------------------------------------------------------- inputs
def sexp(text):
    tok = re.findall(r'"(?:\\.|[^"\\])*"|[()]|[^\s()]+', text)
    pos = 0

    def rd():
        nonlocal pos
        t = tok[pos]; pos += 1
        if t == '(':
            out = []
            while tok[pos] != ')':
                out.append(rd())
            pos += 1
            return out
        return t[1:-1] if t.startswith('"') else t
    return rd()


def find(node, key):
    return [c for c in node if isinstance(c, list) and c and c[0] == key]


_FP = {}


def footprint(name):
    """real pads and courtyard of a library footprint: pads [(num, kind, lx, ly, w, h, layers)], courtyard bbox"""
    if name in _FP:
        return _FP[name]
    t = sexp(open(os.path.join(INP, name + '.kicad_mod')).read())
    pads, cy = [], []
    for p in find(t, 'pad'):
        num, kind, shape = p[1], p[2], p[3]
        at = find(p, 'at')[0]; size = find(p, 'size')[0]; lay = find(p, 'layers')[0][1:]
        if kind == 'smd' and not any(l.endswith('.Cu') for l in lay):
            continue                                   # paste-only apertures
        pads.append((num, kind, shape, float(at[1]), float(at[2]), float(size[1]), float(size[2])))
    for k in ('fp_rect', 'fp_line'):
        for g in find(t, k):
            if find(g, 'layer')[0][1] == 'F.CrtYd':
                cy += [tuple(map(float, find(g, 'start')[0][1:3])), tuple(map(float, find(g, 'end')[0][1:3]))]
    xs, ys = [c[0] for c in cy], [c[1] for c in cy]
    _FP[name] = dict(pads=pads, crtyd=(min(xs), min(ys), max(xs), max(ys)))
    return _FP[name]


def netlist():
    t = open(os.path.join(INP, 'revd2.net')).read()
    i, j, k = t.index('(components'), t.index('(libparts'), t.index('(nets')
    comps = {m.group(1): m.group(2).split(':')[1] for m in re.finditer(r'\(comp\s+\(ref "([^"]+)"\).*?\(footprint "([^"]*)"\)', t[i:j], re.S)}
    val = {m.group(1): m.group(2) for m in re.finditer(r'\(comp\s+\(ref "([^"]+)"\)\s+\(value "([^"]*)"\)', t[i:j], re.S)}
    padnet = {}
    for m in re.finditer(r'\(net\s+\(code "?\d+"?\)\s+\(name "([^"]*)"\)(.*?)(?=\(net\s+\(code|\Z)', t[k:], re.S):
        for r, p in re.findall(r'\(node\s+\(ref "([^"]+)"\)\s+\(pin "([^"]+)"\)', m.group(2)):
            padnet[(r, p)] = m.group(1)
    return comps, val, padnet


def xf(x, y, rot, lx, ly):
    a = math.radians(rot)
    return x + lx * math.cos(a) + ly * math.sin(a), y - lx * math.sin(a) + ly * math.cos(a)


def pad_xy(plc, ref, num, comps=None):
    """centre of pad `num` of a placed part (plc: dict ref -> (x, y, rot, side))"""
    comps = comps or netlist()[0]
    x, y, rot, side = plc[ref]
    for n, kind, shape, lx, ly, w, h in footprint(comps[ref])['pads']:
        if n == str(num):
            return xf(x, y, rot, -lx if side == 'B' else lx, ly)
    raise KeyError((ref, num))


def outline_poly():
    x0, y0, x1, y1, r = OUTLINE
    return box(x0 + r, y0 + r, x1 - r, y1 - r).buffer(r, 64)


def plen(pts):
    return sum(math.dist(pts[i], pts[i + 1]) for i in range(len(pts) - 1))


# ----------------------------------------------------------------------------------------------- model
class Item:
    __slots__ = ('kind', 'net', 'layers', 'geom', 'name', 'ref', 'line', 'role', 'w')

    def __init__(s, kind, net, layers, geom, name, ref=None, line=None, role='', w=0):
        s.kind, s.net, s.layers, s.geom, s.name, s.ref, s.line, s.role, s.w = kind, net, frozenset(layers), geom, name, ref, line, role, w


class Board:
    def __init__(s, plan):
        s.plan = plan
        s.comps, s.val, s.padnet = netlist()
        s.padnet = dict(s.padnet)
        for ch in plan.get('netlist_changes', []):
            r, p = ch['pad'].split('.')
            assert s.padnet[(r, p)] == ch['from'], ch
            s.padnet[(r, p)] = ch['to']
        s.plc = {p['ref']: (p['x'], p['y'], p['rot'], p['side']) for p in plan['placement']}
        s.items, s.courts, s.pads, s.npth = [], [], {}, []
        fixed = json.load(open(os.path.join(INP, 'long_pads.json')))
        for k, v in fixed.items():
            g = Point(v['x'], v['y']).buffer(v['d'] / 2, 32)
            if k == 'J1.1':
                g = box(v['x'] - .75, v['y'] - .75, v['x'] + .75, v['y'] + .75)
            it = Item('pad', v['net'], LAYERS, g, k, k.split('.')[0])
            s.items.append(it); s.pads[k] = (v['x'], v['y'], it)
        for dx in (-5.715, 5.715):
            s.npth.append(Point(J1_POS[0] + dx, J1_POS[1]).buffer(3.25 / 2, 32))
        for ref, pos in (('J1', J1_POS), ('J2', J2_POS), ('J3', J3_POS)):
            c = footprint(s.comps[ref])['crtyd']
            s.courts.append((ref, 'F', box(pos[0] + c[0], pos[1] + c[1], pos[0] + c[2], pos[1] + c[3])))
        for ref, (x, y, rot, side) in s.plc.items():
            fp = footprint(s.comps[ref])
            for n, kind, shape, lx, ly, w, h in fp['pads']:
                px, py = xf(x, y, rot, -lx if side == 'B' else lx, ly)
                if rot % 180 == 90:
                    w, h = h, w
                g = Point(px, py).buffer(w / 2, 16) if shape == 'circle' else box(px - w / 2, py - h / 2, px + w / 2, py + h / 2)
                lay = LAYERS if kind == 'thru_hole' else (side,)
                net = s.padnet.get((ref, n), '')
                it = Item('pad', net, lay, g, f'{ref}.{n}', ref)
                s.items.append(it)
                if kind != 'thru_hole':
                    s.pads[f'{ref}.{n}'] = (px, py, it)
            c = fp['crtyd']
            s.courts.append((ref, side, affinity.rotate(box(x + c[0], y + c[1], x + c[2], y + c[3]), -rot, origin=(x, y))))
        s.tracks = []
        for i, t in enumerate(plan['tracks']):
            ln = LineString(t['points'])
            it = Item('track', t['net'], (LNAME[t['layer']],), ln.buffer(t['width'] / 2, 8), f"track#{i} {t.get('role', '')}", None, ln, t.get('role', ''), t['width'])
            s.items.append(it); s.tracks.append(it)
        s.vias = []
        for i, v in enumerate(plan['vias']):
            it = Item('via', v['net'], LAYERS, Point(v['x'], v['y']).buffer(v.get('d', VIA_D) / 2, 16), f"via#{i} ({v['x']:.2f},{v['y']:.2f})", None, None, v.get('role', ''))
            s.items.append(it); s.vias.append(it)
        s.planes, s.copperzones = [], []
        for z in plan['zones']:
            g = Polygon(z['points'])
            assert g.is_valid, z['name']
            it = Item('zone', z['net'], (LNAME[z['layer']],), g, 'zone ' + z['name'])
            if z['name'].startswith('GND_'):
                s.planes.append(it)
            else:
                s.items.append(it); s.copperzones.append(it)
        s.outline = outline_poly()

    def plane(s, layer):
        return unary_union([z.geom for z in s.planes if layer in z.layers])


def short(net):
    return net.split('/')[-1]


def clr_for(a, b):
    return CLR_CHASSIS if ('CHASSIS' in a.net) != ('CHASSIS' in b.net) and ('CHASSIS' in a.net or 'CHASSIS' in b.net) else CLR


# ----------------------------------------------------------------------------------------------- checks
def check(plan, quiet=False):
    B = Board(plan)
    fails, notes = [], []
    F = lambda code, msg: fails.append((code, msg))
    its = B.items

    # 0. placement: every part of the netlist, right side
    for ref in sorted(B.comps):
        if ref in ('U1', 'J1', 'J2', 'J3'):
            continue
        if ref not in B.plc:
            F('PLACE', f'{ref} is in the netlist but not placed')
        elif (B.plc[ref][3] == 'B') != ref.startswith('TP'):
            F('SIDE', f'{ref} is on the wrong side ({B.plc[ref][3]})')
    for ref in B.plc:
        if ref not in B.comps:
            F('PLACE', f'{ref} is placed but not in the netlist')

    # 1. 45 degree geometry
    for t in B.tracks:
        c = list(t.line.coords)
        for a, b in zip(c, c[1:]):
            dx, dy = abs(b[0] - a[0]), abs(b[1] - a[1])
            if not (dx < 1e-3 or dy < 1e-3 or abs(dx - dy) < 2e-3):
                F('ANGLE', f'{t.name} {short(t.net)}: segment {a}->{b} is not at 0/45/90 degrees'); break

    # 2. copper clearance, all pairs, per layer
    tree = STRtree([i.geom for i in its])
    mins = {}
    for ia, a in enumerate(its):
        for ib in tree.query(a.geom.buffer(CLR_CHASSIS + 0.05)):
            if ib <= ia:
                continue
            b = its[ib]
            if a.net == b.net or not (a.layers & b.layers):
                continue
            if a.ref and a.ref == b.ref:
                continue                                           # pads of one footprint
            d = a.geom.distance(b.geom)
            need = clr_for(a, b)
            key = tuple(sorted((a.kind, b.kind)))
            if key not in mins or d < mins[key][0]:
                mins[key] = (d, a, b)
            if d < need - 1e-6:
                if a.kind == b.kind == 'track' and a.line.intersects(b.line):
                    F('CROSSING', f'{short(a.net)} x {short(b.net)} on {"/".join(sorted(a.layers & b.layers))}.Cu ({a.name} / {b.name})')
                else:
                    F('CLEARANCE', f'{a.kind} {a.name} [{short(a.net)}] to {b.kind} {b.name} [{short(b.net)}]: {d:.3f} mm, needs {need:.2f}')
    # unplated holes
    for h in B.npth:
        for a in its:
            if a.kind != 'zone' and a.geom.distance(h) < CLR_NPTH - 1e-6:
                F('NPTH', f'{a.kind} {a.name} [{short(a.net)}] is {a.geom.distance(h):.3f} mm from an unplated jack hole')

    # 3. lanes of one net folding back on themselves (meanders): gap between non-adjacent segments
    selfmin = (9, '')
    for t in B.tracks:
        if t.role not in ('rgmii', 'mdi'):
            continue
        c = list(t.line.coords)
        segs = [LineString([c[i], c[i + 1]]) for i in range(len(c) - 1)]
        if len(segs) < 4:
            continue
        st = STRtree(segs)
        for i, sg in enumerate(segs):
            for j in st.query(sg.buffer(0.5)):
                if j > i + 2:
                    acc = sum(segs[k].length for k in range(i + 1, j))
                    d = sg.distance(segs[j]) - t.w
                    if acc > 3 * (d + t.w) and d < selfmin[0]:
                        selfmin = (d, f'{short(t.net)} {t.name}')
                    if acc > 3 * (d + t.w) and d < CLR - 1e-6:
                        F('SELF', f'{short(t.net)} {t.name}: meander legs {d:.3f} mm apart'); break

    # 4. board edge
    inner = B.outline.buffer(-EDGE)
    for a in its:
        if a.kind != 'zone' and not a.ref in ('J1',) and not inner.contains(a.geom):
            F('EDGE', f'{a.kind} {a.name} [{short(a.net)}] is closer than {EDGE} mm to the board edge')

    # 5. courtyards
    for i, (ra, sa, ga) in enumerate(B.courts):
        for rb, sb, gb in B.courts[i + 1:]:
            if sa == sb and ga.intersection(gb).area > 1e-4:
                F('COURTYARD', f'{ra} overlaps {rb} by {ga.intersection(gb).area:.3f} mm2')
    # test points on the back: pad against through-hole copper is covered by 2.; nothing else is on the back

    # 6. ground planes: no plane under the jack's signal pins; chassis island clear of ground
    sig = [B.pads[f'J1.{n}'][2].geom.buffer(0.5) for n in range(1, 10)]
    for z in B.planes:
        for n, g in enumerate(sig, 1):
            if z.geom.intersects(g):
                F('RULE4', f'{z.name} lies under jack pin J1.{n}')
        for c in B.copperzones:
            if 'CHASSIS' in c.net and z.layers & c.layers and z.geom.distance(c.geom) < 0.5 - 1e-6:
                F('CHASSIS', f'{z.name} is {z.geom.distance(c.geom):.2f} mm from {c.name}')
    # 7. plane under every RGMII lane and report for the cable pairs
    ref_plane = {'F': B.plane('In1'), 'B': B.plane('In2')}
    mdi_over_void = {}
    for t in B.tracks:
        pl = ref_plane[next(iter(t.layers))]
        if t.role == 'rgmii':
            out = t.line.difference(pl.buffer(-PLANE_MARGIN))
            if out.length > 1e-6:
                F('PLANE', f'{short(t.net)} {t.name}: {out.length:.2f} mm of the lane has no ground plane under it (margin {PLANE_MARGIN})')
        if t.role == 'mdi':
            mdi_over_void[short(t.net)] = t.line.difference(pl).length
    jack_body = box(188.42, 111.05, 204.70, 130)
    for t in B.tracks:
        if t.role == 'rgmii' and t.line.intersects(jack_body):
            F('JACK', f'{short(t.net)} runs under the jack body')

    # 8. connectivity (same net, touching copper; vias and through pads join layers; ground planes join ground)
    parent = list(range(len(its)))

    def fnd(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]; i = parent[i]
        return i
    for ia, a in enumerate(its):
        for ib in tree.query(a.geom.buffer(0.01)):
            b = its[ib]
            if ib > ia and a.net == b.net and a.layers & b.layers and a.geom.distance(b.geom) < 1e-4:
                parent[fnd(ia)] = fnd(ib)
    for grp in plan.get('offboard_joins', []):                     # pins that are one rail on the PocketBeagle
        ids = [ia for ia, a in enumerate(its) if a.name in grp]
        for ia in ids[1:]:
            parent[fnd(ia)] = fnd(ids[0])
        notes.append('joined on the PocketBeagle, not on the cape: ' + ' = '.join(grp))
    gnd_root = None
    for ia, a in enumerate(its):
        if a.net == 'GND' and len(a.layers) == 4 and B.plane('In1').contains(a.geom.centroid):
            if gnd_root is None:
                gnd_root = fnd(ia)
            parent[fnd(ia)] = gnd_root
    groups = {}
    for ia, a in enumerate(its):
        if a.kind == 'pad' and a.net and not a.net.startswith('unconnected') and not a.net.startswith('/io/'):
            groups.setdefault(a.net, {}).setdefault(fnd(ia), []).append(a.name)
    for net, g in sorted(groups.items()):
        if len(g) > 1:
            parts = sorted(g.values(), key=len)
            F('OPEN', f'{short(net)}: not all pads joined; islands: ' + ' | '.join(','.join(p[:6]) + ('...' if len(p) > 6 else '') for p in parts[:-1]))
    with_pad = {fnd(j) for j, t in enumerate(its) if t.kind == 'pad'}
    dangling = [t for ia, t in enumerate(its) if t.kind in ('track', 'via') and fnd(ia) not in with_pad]
    for t in dangling[:8]:
        F('DANGLING', f'{t.name} [{short(t.net)}] is not connected to any pad')

    # 9. vias sitting in SMD pads
    for v in B.vias:
        for a in its:
            if a.kind == 'pad' and len(a.layers) == 1 and a.name != 'U2.41' and a.geom.contains(v.geom.centroid):
                notes.append(f'via-in-pad: {v.name} in {a.name}')

    # 10. RGMII lanes: chain pad centre to pad centre, vias, lengths
    lanes = {}
    for name, (pin, res, hdr) in LANES.items():
        phy_net, hdr_net = B.padnet[('U2', str(pin))], B.pads[hdr][2].net
        ends = {}
        for pn in ('1', '2'):
            ends[B.padnet[(res, pn)]] = B.pads[f'{res}.{pn}'][:2]
        tot, nv, lay = 0, 0, set()
        for net, a, b in ((phy_net, B.pads[f'U2.{pin}'][:2], ends.get(phy_net)), (hdr_net, ends.get(hdr_net), B.pads[hdr][:2])):
            if b is None or a is None:
                F('LANE', f'{name}: resistor {res} is not between {short(phy_net)} and {short(hdr_net)}'); continue
            segs = [list(t.line.coords) for t in B.tracks if t.net == net and t.role == 'rgmii']
            lay |= {next(iter(t.layers)) for t in B.tracks if t.net == net and t.role == 'rgmii'}
            cur, n = a, 0
            while segs and n < 50:
                n += 1
                for sg in segs:
                    if math.dist(sg[0], cur) < 0.011:
                        tot += plen(sg); cur = sg[-1]; segs.remove(sg); break
                    if math.dist(sg[-1], cur) < 0.011:
                        tot += plen(sg); cur = sg[0]; segs.remove(sg); break
                else:
                    break
            if segs or math.dist(cur, b) > 0.011:
                F('LANE', f'{name}: copper of {short(net)} does not run pad centre to pad centre (stopped at {cur[0]:.3f},{cur[1]:.3f}, wanted {b[0]:.3f},{b[1]:.3f})')
            nv += sum(1 for v in B.vias if v.net == net)
        lanes[name] = dict(cape=tot, vias=nv, layers='+'.join(sorted(lay)), total=tot + MOD[name] + RES + VIA_LEN * nv)
        if nv > REVC_VIAS[name]:
            F('RULE2', f'{name}: {nv} vias, rev C has {REVC_VIAS[name]}')
    for grp, names in (('RX', [n for n in LANES if n[0] == 'R']), ('TX', [n for n in LANES if n[0] == 'T'])):
        tt = [lanes[n]['total'] for n in names]
        if max(tt) - min(tt) > 5:
            F('LENGTH', f'{grp} group spread {max(tt) - min(tt):.2f} mm is over the 5 mm limit')
        elif max(tt) - min(tt) > 0.1:
            F('LENGTH', f'{grp} group spread {max(tt) - min(tt):.2f} mm (plan aims at 0.1 mm)')
    # 11. cable pairs
    pairs = {}
    for k, ((pp, jp), (pn, jn)) in MDI.items():
        L = []
        for pin, j in ((pp, jp), (pn, jn)):
            net = B.padnet[('U2', str(pin))]
            tr = [t for t in B.tracks if t.net == net]
            ok = len(tr) == 1 and tr[0].layers == frozenset('F') and not [v for v in B.vias if v.net == net]
            if ok:
                c = list(tr[0].line.coords)
                ok = math.dist(c[0], B.pads[f'U2.{pin}'][:2]) < 0.011 and math.dist(c[-1], B.pads[j][:2]) < 0.011 and B.pads[j][2].net == net
            if not ok:
                F('RULE1', f'cable pair {k}: {short(net)} is not one F.Cu track, pad centre to pad centre, without a via'); L.append(0)
            else:
                L.append(tr[0].line.length)
        pairs[k] = L
        if abs(L[0] - L[1]) > 0.5:
            F('SKEW', f'cable pair {k}: P {L[0]:.3f}  N {L[1]:.3f}, skew over 0.5 mm')
    # 12. switcher distances from the datasheet (pad edge to pad edge)
    def gap(a, b):
        return B.pads[a][2].geom.distance(B.pads[b][2].geom)
    dist = {}
    if all(k in B.plc for k in ('L1', 'C20', 'C22', 'C21', 'C23')):
        dist = {'L1.1 to pin 30': gap('L1.1', 'U2.30'), 'C20.1 to pin 29': gap('C20.1', 'U2.29'), 'C22.1 to pin 29': gap('C22.1', 'U2.29'),
                'C21.1 to L1.2': gap('C21.1', 'L1.2'), 'C23.1 to L1.2': gap('C23.1', 'L1.2')}
        for k, v in dist.items():
            if v > 5:
                F('SWITCHER', f'{k}: {v:.2f} mm, datasheet limit 5 mm')
        for net in (B.padnet[('U2', '30')], ):
            if any(v.net == net for v in B.vias):
                F('SWITCHER', 'via on REG_OUT')
    decap = {}
    for pin, nm in SUPPLY_PINS.items():
        net = B.padnet[('U2', str(pin))]
        best = min(((B.pads[k][2].geom.distance(B.pads[f'U2.{pin}'][2].geom), k) for k in B.pads if k[0] == 'C' and B.pads[k][2].net == net and k.split('.')[0] in B.plc), default=(99, '-'))
        decap[pin] = (nm, best[1], best[0], B.val.get(best[1].split('.')[0], ''))
    res = dict(fails=fails, notes=notes, lanes=lanes, pairs=pairs, mins=mins, selfmin=selfmin, dist=dist, decap=decap, mdi_over_void=mdi_over_void, board=B)
    if not quiet:
        report(res)
    return res


def report(r):
    B = r['board']
    print(f"parts placed: {len(B.plc)}   tracks: {len(B.tracks)}   vias: {len(B.vias)}   zones: {len(B.planes) + len(B.copperzones)}")
    print('\nRGMII lanes (cape copper pad centre to pad centre + %.2f per resistor + %.1f per via + module):' % (RES, VIA_LEN))
    print('  %-8s %-5s %4s %5s %5s %8s %8s %8s' % ('lane', 'layer', 'vias', 'revC', 'old', 'cape', 'module', 'total'))
    for n, d in r['lanes'].items():
        print('  %-8s %-5s %4d %5d %5d %8.2f %8.2f %8.2f' % (n, d['layers'], d['vias'], REVC_VIAS[n], OLD_VIAS[n], d['cape'], MOD[n], d['total']))
    for grp in 'RT':
        tt = [d['total'] for n, d in r['lanes'].items() if n[0] == grp]
        print(f'  {grp}X group: {min(tt):.2f} .. {max(tt):.2f}, spread {max(tt) - min(tt):.3f} mm')
    print('  RGMII vias in total: %d (rev C %d, earlier study %d)' % (sum(d['vias'] for d in r['lanes'].values()), sum(REVC_VIAS.values()), sum(OLD_VIAS.values())))
    print('\ncable pairs (F.Cu, pad centre to pad centre):')
    for k, L in r['pairs'].items():
        nets = [short(B.padnet[('U2', str(p))]) for (p, j) in MDI[k]]
        print(f"  pair {k}: P {L[0]:.3f}  N {L[1]:.3f}  skew {L[0] - L[1]:+.3f}   over the plane void: {r['mdi_over_void'].get(nets[0], 0):.2f} / {r['mdi_over_void'].get(nets[1], 0):.2f} mm")
    print('\nsmallest gaps found (different nets, same layer):')
    for key, (d, a, b) in sorted(r['mins'].items(), key=lambda kv: kv[1][0]):
        print(f'  {key[0]:>5}-{key[1]:<5} {d:.3f} mm   {a.name} [{short(a.net)}] / {b.name} [{short(b.net)}]')
    print(f"  meander legs of one lane: {r['selfmin'][0]:.3f} mm ({r['selfmin'][1]})")
    if r['dist']:
        print('\nswitcher (datasheet: each within 5 mm):  ' + '   '.join(f'{k} {v:.2f}' for k, v in r['dist'].items()))
    print('decoupling, nearest capacitor pad of the same net to each supply pin (edge to edge):')
    for pin, (nm, cap, d, v) in sorted(r['decap'].items()):
        print(f'  pin {pin:>2} {nm:<8} {cap:<6} {v:<5} {d:.2f} mm')
    for n in r['notes']:
        print('  note:', n)
    print()
    for code, msg in r['fails']:
        print('  FAIL %-9s %s' % (code, msg))
    print('ALL CHECKS PASS' if not r['fails'] else '%d FAILURES' % len(r['fails']))


# ----------------------------------------------------------------------------------------------- deliberate faults
def faults(plan):
    def tr(p, pred):
        return next(t for t in p['tracks'] if pred(t))

    def f_swap(p):      # two neighbouring lanes change places between two header pins
        a = tr(p, lambda t: t['net'].endswith('RGMII_RD0_PHY_to_CPU') and t.get('role') == 'rgmii')
        a['points'] = [[x, y - 2.54] if x < 187.0 and i < len(a['points']) - 1 else [x, y] for i, (x, y) in enumerate(a['points'])]

    def f_pad(p):       # a series resistor moved 0.25 mm onto the lane that passes under it
        for q in p['placement']:
            if q['ref'] == 'R13':
                q['x'] += 0.25

    def f_via(p):       # a via dropped on a lane
        t = tr(p, lambda t: t['net'].endswith('RGMII_TD3_CPU_to_PHY') and t.get('role') == 'rgmii')
        x, y = t['points'][len(t['points']) // 2]
        p['vias'].append(dict(net='GND', x=x + 0.2, y=y))

    def f_court(p):     # a capacitor pushed into its neighbour
        for q in p['placement']:
            if q['ref'] == 'C20':
                q['y'] += 0.3

    def f_edge(p):      # TX_CLK's run on the west edge strip drawn 0.6 mm closer to the board edge
        t = tr(p, lambda t: t['net'].endswith('RGMII_TX_CLK_CPU_to_PHY') and t.get('role') == 'rgmii')
        t['points'] = [[x - 0.6 if x < 180.05 else x, y] for x, y in t['points']]

    def f_bcross(p):    # the 1.0 V track on the back moved 1.5 mm west, onto the INT track
        t = tr(p, lambda t: t['net'].endswith('VDD_1V0') and t['layer'] == 'B.Cu' and len(t['points']) == 6)
        t['points'] = [[x - 1.5, y] if y < 99.0 else [x, y] for x, y in t['points']]

    def f_gndvia(p):    # the ground via of a strap resistor forgotten
        p['vias'] = [v for v in p['vias'] if not (v['net'] == 'GND' and abs(v['x'] - 188.3) < 0.01 and 88 < v['y'] < 89)]

    def f_l1(p):        # the inductor placed 6 mm away from REG_OUT
        for q in p['placement']:
            if q['ref'] == 'L1':
                q['x'] -= 6.0

    def f_len(p):       # one meander leg cut out of TD3
        t = tr(p, lambda t: t['net'].endswith('RGMII_TD3_CPU_to_PHY') and t.get('role') == 'rgmii' and len(t['points']) > 20)
        k = len(t['points']) // 2
        del t['points'][k - 3:k + 3]

    def f_plane(p):     # ground pulled back 12 mm north of the jack (lanes and pairs lose their plane)
        p['zones'] = [z for z in p['zones'] if z['name'] != 'GND_In1_south']
        for z in p['zones']:
            if z['name'] == 'GND_In1':
                z['points'] = [[178.5, 54.5], [214.7, 54.5], [214.7, 99.0], [178.5, 99.0]]

    def f_void(p):      # ground poured under the jack's signal pins
        for z in p['zones']:
            if z['name'] == 'GND_In2':
                z['points'] = [[x, y + 6 if abs(y - 111.14) < 0.01 else y] for x, y in z['points']]

    def f_missing(p):   # a strap resistor forgotten
        p['placement'] = [q for q in p['placement'] if q['ref'] != 'R39']

    def f_skew(p):      # the compensation loop of pair 0 left out
        t = tr(p, lambda t: t['net'].endswith('MDI0_PHY_RJ45_N'))
        t['points'] = t['points'][:-5] + [t['points'][-1]]

    def f_via_lane(p):  # an RX lane put through a via pair (rule 2)
        t = tr(p, lambda t: t['net'].endswith('RGMII_RD2_PHY_to_CPU') and t.get('role') == 'rgmii')
        x, y = t['points'][2]
        p['vias'].append(dict(net=t['net'], x=x, y=y))

    cases = [('two lanes swapped in a header gap', f_swap, ('CROSSING', 'CLEARANCE')), ('R13 moved 0.25 mm', f_pad, ('CLEARANCE',)),
             ('via next to a lane', f_via, ('CLEARANCE',)), ('C20 pushed into C2', f_court, ('COURTYARD', 'CLEARANCE')),
             ('TX_CLK edge run 0.6 mm closer to the board edge', f_edge, ('EDGE',)), ('TD3 loses a meander leg', f_len, ('LENGTH', 'LANE', 'ANGLE')),
             ('ground plane ends at y 99', f_plane, ('PLANE',)), ('ground under the jack pins', f_void, ('RULE4',)),
             ('R39 not placed', f_missing, ('PLACE',)), ('1.0 V on the back moved onto the INT track', f_bcross, ('CROSSING', 'CLEARANCE')),
             ('ground via of R39 left out', f_gndvia, ('OPEN', 'DANGLING')), ('L1 6 mm from REG_OUT', f_l1, ('SWITCHER',)), ('pair 0 without its loop', f_skew, ('SKEW',)), ('via on RD2', f_via_lane, ('RULE2',))]
    ok = True
    print('\ndeliberate faults:')
    for name, fn, want in cases:
        p = copy.deepcopy(plan)
        fn(p)
        try:
            r = check(p, quiet=True)
            got = sorted({c for c, m in r['fails']})
        except Exception as e:                       # a broken plan may not even load
            got = ['EXC:' + type(e).__name__]
        hit = any(w in got for w in want)
        ok &= hit
        print('  %-48s -> %s  %s' % (name, 'caught' if hit else 'MISSED', ','.join(got)))
    print('all faults caught' if ok else 'SOME FAULTS MISSED')
    return ok


# ----------------------------------------------------------------------------------------------- drawing
COL = {'rx': '#1565c0', 'tx': '#c62828', 'mdi': '#2e7d32', 'p33': '#ef6c00', 'p10': '#8e24aa', 'gnd': '#607d8b', 'ch': '#795548', 'slow': '#00838f', 'x': '#444'}


def colour(net):
    n = short(net)
    if 'RX' in n or '_RD' in n: return COL['rx']
    if 'TX' in n or '_TD' in n: return COL['tx']
    if n.startswith('MDI') and 'MDIO' not in n: return COL['mdi']
    if n == 'VDD_3V3': return COL['p33']
    if n in ('VDD_1V0', 'Net-(U2-REG_OUT)'): return COL['p10']
    if n == 'GND': return COL['gnd']
    if n == 'CHASSIS': return COL['ch']
    if n.startswith('io') or net.startswith('/io/'): return '#bbb'
    return COL['slow']


def draw(plan, fn, view, scale, labels=True):
    B = Board(plan)
    x0, y0, x1, y1 = view
    W, H = (x1 - x0) * scale, (y1 - y0) * scale
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W:.0f}" height="{H:.0f}" viewBox="{x0} {y0} {x1 - x0} {y1 - y0}">',
         f'<rect x="{x0}" y="{y0}" width="{x1 - x0}" height="{y1 - y0}" fill="#fafafa"/>']
    P = lambda g: 'M ' + ' L '.join(f'{x:.3f} {y:.3f}' for x, y in g.exterior.coords) + ' Z'
    o.append(f'<path d="{P(B.outline)}" fill="#fff" stroke="#222" stroke-width="0.12"/>')
    for z in B.planes:
        if 'In1' in z.layers:
            o.append(f'<path d="{P(z.geom)}" fill="#607d8b" fill-opacity="0.07" stroke="#607d8b" stroke-width="0.06" stroke-dasharray="0.4 0.2"/>')
    o.append(f'<line x1="{x0}" y1="{PB_EDGE_Y}" x2="{x1}" y2="{PB_EDGE_Y}" stroke="#999" stroke-width="0.08" stroke-dasharray="0.6 0.3"/>')
    o.append(f'<text x="{max(x0, 179.4) + 0.2}" y="{PB_EDGE_Y - 0.25}" font-size="0.7" fill="#777" font-family="sans-serif">PocketBeagle edge y 110.2</text>')
    o.append('<rect x="188.42" y="111.05" width="16.28" height="19" fill="none" stroke="#999" stroke-width="0.08"/>')
    for z in B.copperzones:
        dash = '' if 'F' in z.layers else ' stroke-dasharray="0.3 0.15"'
        if 'F' in z.layers or 'B' in z.layers:
            o.append(f'<path d="{P(z.geom)}" fill="{colour(z.net)}" fill-opacity="0.25" stroke="{colour(z.net)}" stroke-width="0.05"{dash}/>')
    for ref, side, g in B.courts:
        o.append(f'<path d="{P(g)}" fill="none" stroke="{"#bbb" if side == "F" else "#f0a"}" stroke-width="0.04"/>')
    for t in B.tracks:
        if 'B' in t.layers:
            d = ' '.join(f'{x:.3f},{y:.3f}' for x, y in t.line.coords)
            o.append(f'<polyline points="{d}" fill="none" stroke="{colour(t.net)}" stroke-width="{t.w}" stroke-opacity="0.45" stroke-dasharray="0.5 0.25" stroke-linejoin="round"/>')
    for a in B.items:
        if a.kind == 'pad':
            op = 0.85 if 'F' in a.layers else 0.4
            if a.geom.geom_type == 'Polygon':
                o.append(f'<path d="{P(a.geom)}" fill="{colour(a.net)}" fill-opacity="{op}" stroke="none"/>')
    for t in B.tracks:
        if 'F' in t.layers:
            d = ' '.join(f'{x:.3f},{y:.3f}' for x, y in t.line.coords)
            o.append(f'<polyline points="{d}" fill="none" stroke="{colour(t.net)}" stroke-width="{t.w}" stroke-linejoin="round" stroke-linecap="round"/>')
    for v in B.vias:
        c = v.geom.centroid
        o.append(f'<circle cx="{c.x:.3f}" cy="{c.y:.3f}" r="{VIA_D / 2}" fill="#fff" stroke="{colour(v.net)}" stroke-width="0.09"/>')
    for h in B.npth:
        o.append(f'<path d="{P(h)}" fill="#ddd" stroke="#888" stroke-width="0.05"/>')
    if labels:
        fs = 0.42 if scale > 30 else 0.6
        for ref, (x, y, rot, side) in B.plc.items():
            if x0 < x < x1 and y0 < y < y1:
                o.append(f'<text x="{x:.2f}" y="{y + fs * 0.35:.2f}" font-size="{fs}" text-anchor="middle" fill="#000" font-family="sans-serif">{ref}</text>')
    o.append('</svg>')
    svg = fn[:-4] + '.svg'
    open(svg, 'w').write('\n'.join(o))
    subprocess.run(['rsvg-convert', svg, '-o', fn], check=True)
    os.remove(svg)


if __name__ == '__main__':
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    plan = json.load(open(args[0] if args else os.path.join(HERE, 'inner_plan.json')))
    r = check(plan)
    if '--faults' in sys.argv:
        faults(plan)
    if '--draw' in sys.argv:
        draw(plan, os.path.join(HERE, 'all.png'), (177.5, 53.5, 215.7, 129.3), 22, labels=False)
        draw(plan, os.path.join(HERE, 'phy.png'), (179.0, 93.5, 214.5, 117.5), 62)
        print('drawn: all.png, phy.png')
    sys.exit(1 if r['fails'] else 0)
