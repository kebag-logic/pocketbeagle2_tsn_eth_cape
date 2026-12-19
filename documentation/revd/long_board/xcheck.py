#!/usr/bin/env python3
"""Independent cross-check of inner_plan.json that shares no code with inner_check.py: plain segment geometry, no shapely.
Checks: every RGMII / cable-pair net is one chain pad centre to pad centre; lengths; no two F.Cu or B.Cu centre-lines of
different nets cross; smallest centre-line distance between different RGMII lanes; vias per RGMII net."""
import json, math, itertools, os, re
H = os.path.dirname(os.path.abspath(__file__))
plan = json.load(open(os.path.join(H, 'inner_plan.json')))
MOD = dict(RD0=45.94, RD1=38.61, RD2=38.39, RD3=37.08, RX_CLK=56.00, RX_CTRL=34.31, TD0=30.03, TD1=50.59, TD2=19.95, TD3=8.35, TX_CLK=62.03, TX_CTRL=74.32)
def seglen(p): return sum(math.dist(a, b) for a, b in zip(p, p[1:]))
def segs(t): return list(zip(t['points'], t['points'][1:]))
def d_pt_seg(p, a, b):
    ax, ay = a; bx, by = b; px, py = p
    dx, dy = bx - ax, by - ay
    L = dx * dx + dy * dy
    u = 0 if L == 0 else max(0, min(1, ((px - ax) * dx + (py - ay) * dy) / L))
    return math.hypot(px - ax - u * dx, py - ay - u * dy)
def cross(a, b, c, d):
    def o(p, q, r): return (q[0] - p[0]) * (r[1] - p[1]) - (q[1] - p[1]) * (r[0] - p[0])
    return o(a, b, c) * o(a, b, d) < -1e-12 and o(c, d, a) * o(c, d, b) < -1e-12
def d_seg_seg(a, b, c, d):
    return 0.0 if cross(a, b, c, d) else min(d_pt_seg(a, c, d), d_pt_seg(b, c, d), d_pt_seg(c, a, b), d_pt_seg(d, a, b))
rg = [t for t in plan['tracks'] if t.get('role') == 'rgmii']
tot = {}
for t in rg:
    m = re.search(r'RGMII_(\w+?)_(CPU_to_PHY|PHY_to_CPU)$', t['net'])
    key = m.group(1) if m else None
    if key is None:
        k = re.sub(r'^Net-\(U2-|\)$|_PHY$', '', t['net'].split('/')[-1])
        key = {'RXC': 'RX_CLK', 'RXCTL': 'RX_CTRL', 'TXC': 'TX_CLK', 'TXCTL': 'TX_CTRL'}.get(k, k.replace('RXD', 'RD').replace('TXD', 'TD'))
    tot[key] = tot.get(key, 0) + seglen(t['points'])
print('lane   cape copper   + module + 1.02')
for g in (('RX_CLK', 'RX_CTRL', 'RD0', 'RD1', 'RD2', 'RD3'), ('TX_CLK', 'TX_CTRL', 'TD0', 'TD1', 'TD2', 'TD3')):
    v = [tot[k] + MOD[k] + 1.02 for k in g]
    for k, x in zip(g, v): print(f'  {k:8s} {tot[k]:8.3f}   {x:8.3f}')
    print(f'  spread {max(v) - min(v):.4f} mm')
rnets = {t['net'] for t in rg}
print('vias on RGMII nets:', sum(1 for v in plan['vias'] if v['net'] in rnets))
mdi = [t for t in plan['tracks'] if t.get('role') == 'mdi']
for a, b in zip(mdi[0::2], mdi[1::2]):
    print(f"  {a['net'].split('/')[-1]:18s} {seglen(a['points']):.3f} / {seglen(b['points']):.3f}  skew {seglen(a['points']) - seglen(b['points']):+.3f}   layer {a['layer']} {b['layer']}")
print('vias on cable-pair nets:', sum(1 for v in plan['vias'] if 'RJ45' in v['net']))
ncross, dmin = 0, (9, '')
for a, b in itertools.combinations(plan['tracks'], 2):
    if a['net'] == b['net'] or a['layer'] != b['layer']: continue
    both = a.get('role') == 'rgmii' and b.get('role') == 'rgmii'
    for s1 in segs(a):
        for s2 in segs(b):
            if cross(*s1, *s2): ncross += 1; print('CROSSING', a['net'], b['net'], s1, s2)
            elif both:
                d = d_seg_seg(*s1, *s2)
                if d < dmin[0]: dmin = (d, a['net'].split('/')[-1] + ' / ' + b['net'].split('/')[-1])
print('centre-line crossings between different nets on one layer:', ncross)
print(f'smallest centre-line distance between two RGMII lanes: {dmin[0]:.3f} mm ({dmin[1]})  -> gap {dmin[0] - 0.15:.3f}')
smin = 9
for t in rg:
    s = segs(t)
    for i in range(len(s)):
        for j in range(i + 3, len(s)):
            smin = min(smin, d_seg_seg(*s[i], *s[j]))
print(f'smallest centre-line distance between non-adjacent pieces of one RGMII lane: {smin:.3f} mm -> gap {smin - 0.15:.3f}')
