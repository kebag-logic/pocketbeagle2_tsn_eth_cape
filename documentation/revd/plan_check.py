#!/usr/bin/env python3
"""Rev D (RTL8211F-CG) RGMII lane plan: geometry + coarse checker.

Board coordinates in mm, y down (as in the .kicad_pcb).  Read-only: uses only
revc_pads.json for the fixed parts (J1, J2, J3).  Everything else is the plan.

Checks per layer: lane/lane spacing and crossings, lane/pad clearance,
board edge, ground-plane coverage (In1/In2 notch under the jack), lengths.
"""
import json, math, sys

W = 0.15            # lane width
CLR = 0.15          # copper clearance (net classes RGMII_RX / RGMII_TX)
EDGE = 0.5          # copper to board edge
PLANE_MARGIN = 0.25 # lane centre inside plane edge, coarse
RES = 1.02          # length counted per series resistor (rev C convention)
VIA = 1.6           # length counted per via (rev C convention)

PADS = json.load(open(__import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)), 'revc_pads.json')))

# ------------------------------------------------------------------ geometry
def seg_pt(a, b, p):
    ax, ay = a; bx, by = b; px, py = p
    dx, dy = bx - ax, by - ay
    L2 = dx * dx + dy * dy
    t = 0 if L2 == 0 else max(0, min(1, ((px - ax) * dx + (py - ay) * dy) / L2))
    return math.hypot(px - ax - t * dx, py - ay - t * dy)

def seg_x(a, b, c, d):
    def o(p, q, r):
        return (q[0] - p[0]) * (r[1] - p[1]) - (q[1] - p[1]) * (r[0] - p[0])
    o1, o2, o3, o4 = o(a, b, c), o(a, b, d), o(c, d, a), o(c, d, b)
    return (o1 * o2 < 0) and (o3 * o4 < 0)

def seg_seg(a, b, c, d):
    if seg_x(a, b, c, d):
        return 0.0
    return min(seg_pt(a, b, c), seg_pt(a, b, d), seg_pt(c, d, a), seg_pt(c, d, b))

def seg_rect(a, b, r):
    """distance from segment to axis-aligned rectangle r=(x0,y0,x1,y1)"""
    x0, y0, x1, y1 = r
    for p in (a, b):
        if x0 <= p[0] <= x1 and y0 <= p[1] <= y1:
            return 0.0
    c = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    return min(seg_seg(a, b, c[i], c[(i + 1) % 4]) for i in range(4))

def plen(pl):
    return sum(math.dist(pl[i], pl[i + 1]) for i in range(len(pl) - 1))

# ------------------------------------------------------------------ fixed
OUT_X0, OUT_X1 = 178.9576, 214.25          # straight edges for y 65.25..100.02
def plane_limit(x):
    """lowest y covered by the In1/In2 GND plane at x (rev C zone outline)"""
    if x < 186.95 or x > 207.85: return 1e9
    if x < 190.76: return 91.2
    if x < 203.9: return 93.64
    if x < 206.2: return 98.9
    return 105.12
JACK_BODY = (188.42, 93.55, 204.70, 115.09)     # F.SilkS outline of J1

class Obj:   # a pad, via or keep-out
    def __init__(s, name, net, layers, shape, x, y, w, h=None):
        s.name, s.net, s.layers, s.shape, s.x, s.y, s.w, s.h = name, net, layers, shape, x, y, w, h or w
    def dist(s, a, b):
        if s.shape == 'c':
            return seg_pt(a, b, (s.x, s.y)) - s.w / 2
        return seg_rect(a, b, (s.x - s.w / 2, s.y - s.h / 2, s.x + s.w / 2, s.y + s.h / 2))

OBJ = []
def pad(name, net, x, y, w, h=None, shape='r', layers='F'):
    OBJ.append(Obj(name, net, layers, shape, x, y, w, h)); return (x, y)

HDR = {}   # header net short names
SHORT = {'/RGMII_RX_CTRL_PHY_to_CPU': 'RX_CTL', '/RGMII_RX_CLK_PHY_to_CPU': 'RX_CLK',
         '/RGMII_TX_CTRL_CPU_to_PHY': 'TX_CTL', '/RGMII_TX_CLK_CPU_to_PHY': 'TX_CLK'}
for i in range(4):
    SHORT['/RGMII_RD%d_PHY_to_CPU' % i] = 'RD%d' % i
    SHORT['/RGMII_TD%d_CPU_to_PHY' % i] = 'TD%d' % i
for k, v in PADS.items():
    ref, num = k.split('.')
    if ref in ('J2', 'J3') and num:
        net = SHORT.get(v['net'], ref + '.' + num)
        pad(k, net, v['x'], v['y'], 1.7, shape='c', layers='FB')
        if net in SHORT.values(): HDR[net] = (v['x'], v['y'])
    if ref == 'J1' and num:
        d = 2.5 if num.startswith('S') else 1.5
        pad(k, k, v['x'], v['y'], d, shape='c', layers='FB')

# ------------------------------------------------------------------ PHY
CX, CY = 196.56, 87.00
PIN = {}
names = {1:'MDIP0',2:'MDIN0',3:'AVDD10',4:'MDIP1',5:'MDIN1',6:'MDIP2',7:'MDIN2',8:'AVDD10',9:'MDIP3',10:'MDIN3',
         11:'AVDD33',12:'PHYRSTB',13:'MDC',14:'MDIO',15:'TXD3',16:'TXD2',17:'TXD1',18:'TXD0',19:'TXCTL',20:'TXC',
         21:'DVDD10',22:'RXD3',23:'RXD2',24:'RXD1',25:'RXD0',26:'RXCTL',27:'RXC',28:'DVDD_RG',29:'DVDD33',30:'REG_OUT',
         31:'INTB',32:'LED0',33:'LED1',34:'LED2',35:'CLKOUT',36:'XTAL_IN',37:'XTAL_OUT',38:'AVDD10',39:'RSET',40:'AVDD33'}
for n in range(1, 41):
    side, k = divmod(n - 1, 10); o = -1.8 + 0.4 * k
    if side == 0:   x, y, w, h = CX + o, CY + 2.45, 0.2, 0.85   # south, W->E
    elif side == 1: x, y, w, h = CX + 2.45, CY - o, 0.85, 0.2   # east, S->N
    elif side == 2: x, y, w, h = CX - o, CY - 2.45, 0.2, 0.85   # north, E->W
    else:           x, y, w, h = CX - 2.45, CY + o, 0.85, 0.2   # west, N->S
    PIN[names[n] if names[n] not in PIN else names[n] + '_%d' % n] = (x, y)
    PIN[n] = (x, y)
    pad('U2.%d' % n, 'phy_' + names[n], x, y, w, h)
pad('U2.41', 'GND', CX, CY, 3.7, 3.7)
# thermal-via field under the exposed pad: keep B.Cu lanes out
OBJ.append(Obj('U2 EP vias', 'GND', 'B', 'r', CX, CY, 3.7, 3.7))

LANES = []   # (name, net, layer, polyline)
def lane(name, net, layer, pl):
    LANES.append((name, net, layer, pl)); return plen(pl)

def r0402_ns(name, x, y_s, net_s, net_n):      # N-S resistor, pads 0.64 x 0.54
    pad(name + '.S', net_s, x, y_s, 0.64, 0.54); pad(name + '.N', net_n, x, y_s - 1.02, 0.64, 0.54)
def r0402_ew(name, x_w, y, net_w, net_e):      # E-W resistor, pads 0.54 x 0.64
    pad(name + '.W', net_w, x_w, y, 0.54, 0.64); pad(name + '.E', net_e, x_w + 1.02, y, 0.54, 0.64)
def c0402_ew(name, x_w, y, net_w, net_e):
    pad(name + '.W', net_w, x_w, y, 0.56, 0.62); pad(name + '.E', net_e, x_w + 0.96, y, 0.56, 0.62)
def c0402_ns(name, x, y_s, net_s, net_n):
    pad(name + '.S', net_s, x, y_s, 0.62, 0.56); pad(name + '.N', net_n, x, y_s - 0.96, 0.62, 0.56)
def via(name, net, x, y):
    OBJ.append(Obj(name, net, 'FB', 'c', x, y, 0.45)); return (x, y)

# ------------------------------------------------------------------ RX: series-R row north of the PHY
YR_S, YR_N = 80.81, 79.79                 # pad rows of R_CTL, R_D0..R_D3 (N-S 0402, 0.95 pitch)
XR = {'RX_CTL': 196.95, 'RD0': 197.90, 'RD1': 198.85, 'RD2': 199.80, 'RD3': 200.75}
XC_R = 195.80                             # R_C (RX_CLK), shifted half a body south: pads y 81.32 / 80.30
YC = 80.30                                # RX_CLK runs east at this y, under the five 0402 bodies
RXPIN = {'RX_CLK': 'RXC', 'RX_CTL': 'RXCTL', 'RD0': 'RXD0', 'RD1': 'RXD1', 'RD2': 'RXD2', 'RD3': 'RXD3'}
r0402_ns('R_RXC', XC_R, 81.32, 'phy_RXC', 'RX_CLK')
for n, x in XR.items():
    r0402_ns('R_' + n, x, YR_S, 'phy_' + RXPIN[n], n)

PHYSIDE = {}
px, py = PIN['RXC']
PHYSIDE['RX_CLK'] = lane('RXC pin-R', 'phy_RXC', 'F', [(px, py), (px, 81.9), (XC_R, 81.9 - (px - XC_R)), (XC_R, 81.32)])
for n, x in XR.items():
    px, py = PIN[RXPIN[n]]
    t = 81.2 + (x - px)
    PHYSIDE[n] = lane(n + ' pin-R', 'phy_' + RXPIN[n], 'F', [(px, py), (px, t), (x, 81.2), (x, YR_S)])

# corridor west of J2 (x of each lane), three stages: with RX_CTL, after RX_CTL left, after RD0/RD1 left
BUMP = {}
def rx_lanes(yl):
    """yl: loop height (y of the eastward run) per lane -> dict name: polyline"""
    P = {}
    P['RX_CLK'] = [(XC_R, YC), (204.3, YC), (205.4, 81.4), (205.4, 84.5), (205.7, 84.8), (205.7, 96.5), (206.3, 97.1),
                   (206.3, 98.3), (206.9, 98.9), (206.9, 100.67), HDR['RX_CLK']]
    x = XR['RX_CTL']; y = yl['RX_CTL']
    P['RX_CTL'] = [(x, YR_N), (x, y + 0.3), (x + 0.3, y), (206.6, y), (206.9, y + 0.3), (206.9, 82.4), (207.21, 82.71),
                   (209.26, 82.71), HDR['RX_CTL']]
    x = XR['RD0']; y = yl['RD0']
    P['RD0'] = [(x, YR_N), (x, y + 0.3), (x + 0.3, y), (206.3, y), (206.6, y + 0.3), (206.6, 83.3), (206.9, 83.6),
                (206.9, 94.96), (207.2, 95.26), (209.41, 95.26), HDR['RD0']]
    x = XR['RD1']; y = yl['RD1']; d = BUMP.get('RD1', 0)
    bump = [(201.6, y), (201.8, y + 0.2), (201.8, y + d - 0.2), (202.0, y + d), (202.4, y + d), (202.6, y + d - 0.2), (202.6, y + 0.2), (202.8, y)] if d > 0.5 else []
    P['RD1'] = [(x, YR_N), (x, y + 0.3), (x + 0.3, y)] + bump + [(206.0, y), (206.3, y + 0.3), (206.3, 83.6), (206.6, 83.9),
                (206.6, 95.26), (206.9, 95.56), (211.55, 95.56), (211.85, 95.26), (211.85, 92.0), (211.45, 91.6), HDR['RD1']]
    x = XR['RD2']; y = yl['RD2']
    P['RD2'] = [(x, YR_N), (x, y + 0.3), (x + 0.3, y), (205.7, y), (206.0, y + 0.3), (206.0, 83.9), (206.3, 84.2),
                (206.3, 95.9), (206.9, 96.5), (206.9, 97.5), (207.2, 97.8), (212.0, 97.8), (212.3, 97.5), (212.3, 89.46),
                (211.9, 89.06), HDR['RD2']]
    x = XR['RD3']; y = yl['RD3']
    P['RD3'] = [(x, YR_N), (x, y + 0.3), (x + 0.3, y), (205.4, y), (205.7, y + 0.3), (205.7, 84.2), (206.0, 84.5),
                (206.0, 96.2), (206.6, 96.8), (206.6, 97.8), (206.9, 98.1), (212.45, 98.1), (212.75, 97.8), (212.75, 86.92),
                (212.35, 86.52), HDR['RD3']]
    return P

MOD = {'RD0': 45.94, 'RD1': 38.61, 'RD2': 38.39, 'RD3': 37.08, 'RX_CLK': 56.00, 'RX_CTL': 34.31,
       'TD0': 30.03, 'TD1': 50.59, 'TD2': 19.95, 'TD3': 8.35, 'TX_CLK': 62.03, 'TX_CTL': 74.32}

# shortest nested loops first (0.3 mm pitch just above the resistor row), then solve the loop heights for equal totals
YMIN = {'RD3': 79.19, 'RD2': 78.89, 'RD1': 78.59, 'RD0': 78.29, 'RX_CTL': 77.99}
nat = rx_lanes(YMIN)
def total(n, pl, vias=0):
    return MOD[n] + PHYSIDE.get(n, 0) + plen(pl) + RES + VIA * vias
T_RX = total('RX_CLK', nat['RX_CLK'])
print('RX natural (shortest) totals, module + cape + %.2f per resistor:' % RES)
for n in ('RX_CLK', 'RD0', 'RD1', 'RD2', 'RD3', 'RX_CTL'):
    c = PHYSIDE[n] + plen(nat[n])
    print('  %-7s module %6.2f  cape %6.2f  total %7.2f  short of RX_CLK by %6.2f' % (n, MOD[n], c, total(n, nat[n]), T_RX - total(n, nat[n])))
yl = dict(YMIN)
for n in ('RD3', 'RD2', 'RD1', 'RD0', 'RX_CTL'):
    lo, hi = 58.0, YMIN[n]
    for _ in range(60):
        mid = (lo + hi) / 2; yl[n] = mid
        if total(n, rx_lanes(yl)[n]) > T_RX: lo = mid
        else: hi = mid
    yl[n] = round((lo + hi) / 2, 2)
print('loop heights (y of each eastward run) for equal totals:', yl)
order = ['RD3', 'RD2', 'RD1', 'RD0', 'RX_CTL']
nest_ok = all(yl[order[i]] - yl[order[i + 1]] >= 0.3 for i in range(4))
print('nested without extra trombone:', nest_ok)
if not nest_ok:
    # keep the nest: a lane that would need a lower loop than its inner neighbour takes the nest position and the
    # remainder as a trombone (reported), so the drawn geometry stays planar
    for i in range(1, 5):
        if yl[order[i - 1]] - yl[order[i]] < 0.3:
            yl[order[i - 1]] = round(yl[order[i]] + 0.3, 2) if yl[order[i]] + 0.3 <= YMIN[order[i - 1]] else YMIN[order[i - 1]]
    for i in range(1, 5):
        if yl[order[i - 1]] - yl[order[i]] < 0.3:
            yl[order[i]] = round(yl[order[i - 1]] - 0.3, 2)
    print('adjusted loop heights:', yl)
RX = rx_lanes(yl)
for n in order:                      # remainder as a trombone between this run and the next inner one
    miss = T_RX - total(n, RX[n])
    if n == 'RD1' and miss > 0.3:
        lo, hi = 0.6, 3.0
        for _ in range(50):
            BUMP[n] = (lo + hi) / 2
            if total(n, rx_lanes(yl)[n]) > T_RX: hi = BUMP[n]
            else: lo = BUMP[n]
        print('trombone on %s: depth %.2f mm (towards the %s run at y=%.2f)' % (n, BUMP[n], 'RD2', yl['RD2']))
RX = rx_lanes(yl)
for n, pl in RX.items():
    lane(n, n, 'F', pl)

# ------------------------------------------------------------------ TX: resistor column east of the PHY, vias, B.Cu
XW, XE = 201.60, 202.62
YT = {'TX_CLK': 83.825, 'TX_CTL': 84.775, 'TD0': 85.725, 'TD1': 86.675, 'TD2': 87.625, 'TD3': 88.575}
TXPIN = {'TX_CLK': 'TXC', 'TX_CTL': 'TXCTL', 'TD0': 'TXD0', 'TD1': 'TXD1', 'TD2': 'TXD2', 'TD3': 'TXD3'}
START = {'TX_CLK': 200.15, 'TX_CTL': 200.4, 'TD0': 200.9, 'TD1': 200.9, 'TD2': 200.4, 'TD3': 200.15}
for n, y in YT.items():
    r0402_ew('R_' + n, XW, y, 'phy_' + TXPIN[n], n)
    px, py = PIN[TXPIN[n]]
    s = START[n]
    PHYSIDE[n] = lane(n + ' pin-R', 'phy_' + TXPIN[n], 'F', [(px, py), (s, py), (s + abs(y - py), y), (XW, y)])
c0402_ew('C_DVDD10', 199.10, 84.35, 'phy_DVDD10', 'GND')
XV = 203.40
VIAS = {'TX_CTL': via('via TX_CTL', 'TX_CTL', XV, YT['TX_CTL']), 'TD0': via('via TD0', 'TD0', XV, YT['TD0']),
        'TD2': via('via TD2', 'TD2', XV, YT['TD2']), 'TD3': via('via TD3', 'TD3', XV, YT['TD3']),
        'TD1': via('via TD1', 'TD1', XV, 89.45)}
TXF = {}
for n in ('TX_CTL', 'TD0', 'TD2', 'TD3'):
    TXF[n] = lane(n + ' R-via', n, 'F', [(XE, YT[n]), VIAS[n]])
TXF['TD1'] = lane('TD1 R-via', 'TD1', 'F', [(XE, YT['TD1']), (204.0, YT['TD1']), (204.3, YT['TD1'] + 0.3), (204.3, 89.2), (204.05, 89.45), VIAS['TD1']])
# TX_CLK stays on F.Cu, innermost lane of the corridor (west of RX_CLK), no via
XA = 201.65     # west end of the TX_CLK accordion (solved below)
def txc(xa):
    return [(XE, YT['TX_CLK']), (204.2, YT['TX_CLK']), (205.4, 85.025), (205.4, 91.3), (205.2, 91.5), (xa + 0.2, 91.5), (xa, 91.7),
         (xa + 0.2, 91.95), (204.8, 91.95), (205.0, 92.175), (204.8, 92.4), (xa + 0.2, 92.4), (xa, 92.625), (xa + 0.2, 92.85),
         (205.2, 92.85), (205.4, 93.05), (205.4, 96.8), (206.0, 97.4), (206.0, 98.45),
         (206.6, 99.05), (206.6, 102.35), (207.28, 103.03), (209.26, 103.03), HDR['TX_CLK']]
TXC_F = txc(205.0)
TXC_NAT = PHYSIDE['TX_CLK'] + plen(txc(205.0)) - 4 * 0 - (plen(txc(205.0)) - plen([(XE, YT['TX_CLK']), (204.2, YT['TX_CLK']), (205.4, 85.025), (205.4, 96.8), (206.0, 97.4), (206.0, 98.45), (206.6, 99.05), (206.6, 102.35), (207.28, 103.03), (209.26, 103.03), HDR['TX_CLK']]))
# B.Cu, shortest (un-meandered) routes
TXB = {}
TXB['TX_CTL'] = [VIAS['TX_CTL'], (XV, 65.71), HDR['TX_CTL']]
TXB['TD0'] = [VIAS['TD0'], (204.0, YT['TD0']), (204.3, YT['TD0'] - 0.3), (204.3, 67.35), HDR['TD0']]
TXB['TD2'] = [VIAS['TD2'], (202.7, YT['TD2']), (202.4, YT['TD2'] - 0.3), (202.4, 83.5), (191.45, 72.55), (183.86, 72.55), HDR['TD2']]
TXB['TD3'] = [VIAS['TD3'], (202.4, YT['TD3']), (201.8, YT['TD3'] - 0.6), (201.8, 83.5), (197.5, 79.2), (189.91, 79.2), HDR['TD3']]
TXB['TD1'] = [VIAS['TD1'], (203.4, 92.6), (202.9, 93.1), (193.6, 93.1), (191.3, 90.8), (187.0, 90.8), (186.45, 91.35), (186.45, 97.9), HDR['TD1']]
for n, pl in TXB.items():
    lane(n + ' B', n, 'B', pl)

print('\nTX natural totals (module + cape + resistor + %.1f per via):' % VIA)
TT = {}
for n in ('TX_CTL', 'TX_CLK', 'TD0', 'TD1', 'TD2', 'TD3'):
    if n == 'TX_CLK': c, v = TXC_NAT, 0
    else: c, v = PHYSIDE[n] + TXF[n] + plen(TXB[n]), 1
    TT[n] = MOD[n] + c + RES + VIA * v
    print('  %-7s module %6.2f  cape %6.2f  vias %d  total %7.2f' % (n, MOD[n], c, v, TT[n]))
T_TX = max(TT.values())
lo, hi = 199.5, 204.6
for _ in range(50):
    XA = (lo + hi) / 2
    if MOD['TX_CLK'] + PHYSIDE['TX_CLK'] + plen(txc(XA)) + RES > T_TX: lo = XA
    else: hi = XA
TXC_F = txc(XA); lane('TX_CLK', 'TX_CLK', 'F', TXC_F)
print('  TX_CLK accordion on F.Cu: 4 legs, y 91.50..92.85, x %.2f..205.2 -> total %.2f' % (XA, MOD['TX_CLK'] + PHYSIDE['TX_CLK'] + plen(TXC_F) + RES))
print('  TX target = %.2f (set by %s); meander to add:' % (T_TX, max(TT, key=TT.get)),
      {n: round(T_TX - t, 1) for n, t in TT.items()})

# ------------------------------------------------------------------ parts next to the lanes (regulator, crystal): boxes
c0402_ew('Cin2', 194.34, 83.45, 'GND', '3V3')              # 100n at DVDD33/DVDD_RG (pins 29/28), 3V3 pad over the pins
pad('Cin1.E', '3V3', 195.25, 82.45, 0.8, 0.95); pad('Cin1.W', 'GND', 193.70, 82.45, 0.8, 0.95)   # 4.7u 0603, E-W
pad('3V3 column', '3V3', 194.80, 80.55, 1.0, 2.9)          # 1.0 mm feed coming down from y=79.1 to Cin1
pad('3V3 feed', '3V3', 191.2, 79.6, 7.2, 1.0)              # 1.0 mm, from J3.23 round the west side, F.Cu only
pad('L1.1', 'phy_REG_OUT', 192.50, 83.70, 0.8, 2.0); pad('L1.2', '1V0', 190.80, 83.70, 0.8, 2.0)  # 2.2 uH, 2520
pad('REG_OUT pour', 'phy_REG_OUT', 193.78, 84.42, 1.76, 0.9)   # pin 30 leaves west at its outer end, 0.9 mm wide
pad('Cout1.N', 'GND', 189.60, 82.90, 0.95, 0.8); pad('Cout1.S', '1V0', 189.60, 84.45, 0.95, 0.8)  # 4.7u 0603
pad('X1', 'xtal', 191.0, 87.6, 3.4, 2.7)                     # 3225 crystal body, pins 36/37 are 2.4 mm away

# slow signals on pins 12-14 (not RGMII): short F.Cu stubs to vias, then B.Cu
for nm, pin, xs, xv, yv in (('MDIO', 'MDIO', 200.10, 200.90, 89.40), ('MDC', 'MDC', 199.90, 200.35, 89.95), ('RSTB', 'PHYRSTB', 199.60, 199.90, 90.75)):
    px, py = PIN[pin]
    v = via('via ' + nm, 'phy_' + pin, xv, yv)
    lane(nm + ' stub', 'phy_' + pin, 'F', [(px, py), (xs, py), (xv, py + (xv - xs)), v])
c0402_ns('C_AVDD33', 199.2, 90.2, 'GND', 'phy_AVDD33')     # pin 11 decoupling, SE corner (east of MDI pair 3)
# ------------------------------------------------------------------ checks
bad = 0
def report(msg):
    global bad; bad += 1; print('  FAIL', msg)

print('\nChecks (lane width %.2f, clearance %.2f):' % (W, CLR))
minll = (9, None); minlp = (9, None)
for i, (n1, net1, l1, p1) in enumerate(LANES):
    # lane to lane
    for n2, net2, l2, p2 in LANES[i + 1:]:
        if l1 != l2 or net1 == net2: continue
        d = min(seg_seg(p1[a], p1[a + 1], p2[b], p2[b + 1]) for a in range(len(p1) - 1) for b in range(len(p2) - 1))
        if d - W < minll[0]: minll = (d - W, n1 + ' / ' + n2)
        if d == 0: report('CROSSING %s x %s on %s.Cu' % (n1, n2, l1))
        elif d - W < CLR - 1e-6: report('%s to %s: gap %.3f' % (n1, n2, d - W))
    # lane to pad / via
    for o in OBJ:
        if l1 not in o.layers or o.net == net1: continue
        d = min(o.dist(p1[a], p1[a + 1]) for a in range(len(p1) - 1)) - W / 2
        if d < minlp[0]: minlp = (d, n1 + ' / ' + o.name)
        if d < CLR - 1e-6: report('%s to %s (%s): gap %.3f' % (n1, o.name, o.net, d))
    # edge, plane, jack body
    for a in range(len(p1) - 1):
        (x0, y0), (x1, y1) = p1[a], p1[a + 1]
        m = max(2, int(math.dist(p1[a], p1[a + 1]) / 0.05))
        for k in range(m + 1):
            x = x0 + (x1 - x0) * k / m; y = y0 + (y1 - y0) * k / m
            if not (OUT_X0 + EDGE + W / 2 <= x <= OUT_X1 - EDGE - W / 2):
                report('%s outside edge clearance at %.2f,%.2f' % (n1, x, y)); break
            if y > plane_limit(x) - PLANE_MARGIN or (186.95 <= x + PLANE_MARGIN and x - PLANE_MARGIN <= 207.85 and y > min(plane_limit(x - PLANE_MARGIN), plane_limit(x + PLANE_MARGIN))):
                report('%s leaves the GND plane at %.2f,%.2f' % (n1, x, y)); break
            if l1 == 'F' and JACK_BODY[0] - 0.3 < x < JACK_BODY[2] + 0.3 and y > JACK_BODY[1] - 0.2:
                report('%s under the jack body at %.2f,%.2f' % (n1, x, y)); break
print('  smallest lane-to-lane gap: %.3f mm (%s)' % minll)
print('  smallest lane-to-pad gap:  %.3f mm (%s)' % minlp)
# pad to pad overlap among the planned parts (coarse courtyard check by pad boxes, 0.15 mm)
for i, a in enumerate(OBJ):
    for b in OBJ[i + 1:]:
        if a.net == b.net or not set(a.layers) & set(b.layers) or 'J' in a.name[:1] and 'J' in b.name[:1]: continue
        if a.shape == 'r' and b.shape == 'r':
            gx = max(a.x - a.w / 2 - (b.x + b.w / 2), b.x - b.w / 2 - (a.x + a.w / 2))
            gy = max(a.y - a.h / 2 - (b.y + b.h / 2), b.y - b.h / 2 - (a.y + a.h / 2))
            g = max(gx, gy) if max(gx, gy) > 0 and min(gx, gy) <= 0 else (math.hypot(max(gx, 0), max(gy, 0)) if max(gx, gy) > 0 else -1)
        else:
            r, c = (a, b) if a.shape == 'r' else (b, a)
            if r.shape == 'c': g = math.dist((a.x, a.y), (b.x, b.y)) - a.w / 2 - b.w / 2
            else: g = seg_rect((c.x, c.y), (c.x, c.y), (r.x - r.w / 2, r.y - r.h / 2, r.x + r.w / 2, r.y + r.h / 2)) - c.w / 2
        if g < CLR - 1e-6 and not (a.name.startswith('U2.') and b.name.startswith('U2.')):
            report('pads %s (%s) / %s (%s): gap %.3f' % (a.name, a.net, b.name, b.net, g))

print('\nFinal lanes:')
print('  %-8s %-6s %5s %8s %8s %8s' % ('lane', 'layer', 'vias', 'cape', 'module', 'total'))
for n in ('RX_CLK', 'RX_CTL', 'RD0', 'RD1', 'RD2', 'RD3'):
    c = PHYSIDE[n] + plen(RX[n])
    print('  %-8s %-6s %5d %8.2f %8.2f %8.2f' % (n, 'F', 0, c, MOD[n], c + MOD[n] + RES))
for n in ('TX_CLK', 'TX_CTL', 'TD0', 'TD1', 'TD2', 'TD3'):
    v = 0 if n == 'TX_CLK' else 1
    print('  %-8s %-6s %5d %8.2f %8.2f %8.2f  (+%.1f meander to reach %.2f)' % (n, 'F' if v == 0 else 'F+B', v, T_TX - MOD[n] - RES - VIA * v, MOD[n], T_TX, T_TX - TT[n], T_TX))
print('\n%s' % ('ALL CHECKS PASS' if bad == 0 else '%d FAILURES' % bad))
if '--dump' in sys.argv:
    json.dump({'lanes': [(n, net, l, pl) for n, net, l, pl in LANES],
               'objs': [(o.name, o.net, o.layers, o.shape, o.x, o.y, o.w, o.h) for o in OBJ]}, open(sys.argv[sys.argv.index('--dump') + 1], 'w'))
