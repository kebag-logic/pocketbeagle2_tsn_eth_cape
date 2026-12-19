#!/usr/bin/env python3
"""Builds inner_plan.json: placement, lanes with their meanders, cable pairs, supply copper and zones of the
rev D long-board plan (jack 17.5 mm south, all parts on F.Cu, test points on B.Cu).  Checked by inner_check.py."""
import json, math, os, sys
from shapely.geometry import Point, LineString, Polygon, box
from shapely.strtree import STRtree
import inner_check as K

HERE = os.path.dirname(os.path.abspath(__file__))
CX, CY = 196.96, 105.00          # U2 centre.  0.40 mm east of the jack centre line, see plan.md
WL, WM = 0.15, 0.13              # RGMII lane, cable-pair track
F, Bc = 'F.Cu', 'B.Cu'
COMPS, VAL, PADNET = K.netlist()
PADNET = dict(PADNET)
CHANGES = [('R32.2', '/RGMII_RD3_PHY_to_CPU'), ('R33.2', '/RGMII_RD0_PHY_to_CPU'), ('R37.1', '/RGMII_RX_CLK_PHY_to_CPU'),
           ('R38.1', '/RGMII_RX_CTRL_PHY_to_CPU'), ('R39.1', '/RGMII_RD1_PHY_to_CPU'), ('R40.1', '/RGMII_RD2_PHY_to_CPU')]
NC = []
for k, to in CHANGES:
    r, p = k.split('.')
    NC.append(dict(pad=k, **{'from': PADNET[(r, p)]}, to=to)); PADNET[(r, p)] = to
FIX = json.load(open(os.path.join(K.INP, 'long_pads.json')))
PL, TR, VI, ZN = {}, [], [], []
V33, V10, GND, CH = '/VDD_3V3', '/network/phy/VDD_1V0', 'GND', '/network/rj45_connector_port0/CHASSIS'


def place(ref, x, y, rot, side='F'):
    PL[ref] = (round(x, 4), round(y, 4), rot, side)


def pad(ref, n):
    if ref[0] == 'J':
        v = FIX[f'{ref}.{n}']; return (v['x'], v['y'])
    x, y = K.pad_xy(PL, ref, n, COMPS)
    return (round(x, 4), round(y, 4))


def net(ref, n):
    return FIX[f'{ref}.{n}']['net'] if ref[0] == 'J' else PADNET[(ref, str(n))]


def T(netname, layer, w, pts, role=''):
    q = [(round(pts[0][0], 4), round(pts[0][1], 4))]
    for x, y in pts[1:]:
        p = (round(x, 4), round(y, 4))
        if math.dist(p, q[-1]) > 1e-4:
            q.append(p)
    TR.append(dict(net=netname, layer=layer, width=w, points=[list(p) for p in q], role=role))
    return K.plen(q)


def V(netname, x, y, role=''):
    VI.append(dict(net=netname, x=round(x, 4), y=round(y, 4), role=role))
    return (round(x, 4), round(y, 4))


def Z(name, netname, layer, pts):
    ZN.append(dict(name=name, net=netname, layer=layer, points=[[round(x, 4), round(y, 4)] for x, y in pts]))


def dv(a, b):
    """a -> b by one 45-degree piece then a straight piece (diagonal first)"""
    dx, dy = b[0] - a[0], b[1] - a[1]
    d = min(abs(dx), abs(dy))
    return [a, (a[0] + math.copysign(d, dx), a[1] + math.copysign(d, dy)), b]


def vd(a, b):
    """a -> b by a straight piece then one 45-degree piece (diagonal last)"""
    dx, dy = b[0] - a[0], b[1] - a[1]
    d = min(abs(dx), abs(dy))
    return [a, (b[0] - math.copysign(d, dx), b[1] - math.copysign(d, dy)), b]


def bisect(fn, lo, hi, target):
    flo = fn(lo)
    for _ in range(60):
        mid = (lo + hi) / 2
        if (fn(mid) < target) == (flo < target):
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2


def serp(x_from, xa, xb, y0, n, dy, c=0.15):
    """n horizontal legs, first from x_from to xa, then alternating between xb and xa; leg i at y0 + i*dy.
    Returns the points from the start of leg 0 to the end of leg n-1, U-turns chamfered by c."""
    pts = [(x_from, y0)]
    ends = [xa, xb]
    for i in range(n):
        y = y0 + i * dy
        xe = ends[i % 2]
        s = 1 if xe > pts[-1][0] else -1
        if i < n - 1:
            pts += [(xe - s * c, y), (xe, y + math.copysign(c, dy)), (xe, y + dy - math.copysign(c, dy)), (xe - s * c, y + dy)]
        else:
            pts.append((xe, y))
    return pts


# =============================================================================================== placement
place('U2', CX, CY, 90)
P = lambda n: pad('U2', n)
# --- RX series resistors, two staggered rows north of the PHY, 0.6 mm lane pitch (pad 1 = header side, north)
XR = {'RX_CLK': CX - 0.6, 'RX_CTRL': CX, 'RD0': CX + 0.6, 'RD1': CX + 1.2, 'RD2': CX + 1.8, 'RD3': CX + 2.4}
ROW1, ROW2 = CY - 7.41, CY - 9.27
RXR = {'RX_CLK': ('R15', ROW1), 'RX_CTRL': ('R12', ROW2), 'RD0': ('R16', ROW1), 'RD1': ('R17', ROW2), 'RD2': ('R18', ROW1), 'RD3': ('R19', ROW2)}
for n, (r, y) in RXR.items():
    place(r, XR[n], y, 270)
# --- TX series resistors east of the PHY (pad 1 = header side)
X13 = 202.70
place('R14', X13 - 1.02, CY - 3.70, 180)      # TX_CLK
place('R13', X13, CY - 2.75, 180)             # TX_CTRL; TD0 passes north under it
place('R8', X13 - 0.51, CY - 1.80, 180)       # TD0
place('R9', X13 - 0.05, CY - 0.85, 180)       # TD1; then east under R10 and R11
place('R10', X13 + 1.35, CY - 0.85, 270)      # TD2
place('R11', X13 + 2.30, CY - 0.85, 270)      # TD3
# --- switcher at pins 28-30 (north-west corner)
XC = CX - 1.66                                # capacitor column: 3V3 pads over pins 28/29, ground pads west
place('C2', XC, CY - 3.90, 180); place('C20', XC, CY - 4.85, 180); place('C22', XC, CY - 5.80, 180)
place('L1', 191.85, CY - 4.20, 180)           # pad 1 (REG_OUT) east
place('C21', 191.26, CY - 6.05, 0); place('C23', 191.26, CY - 7.00, 0)
# --- 1.0 V pins
place('C13', CX + 1.99, CY - 4.08, 90)        # pin 21 DVDD10, pad 1 south at the pin
place('C17', CX + 3.29, CY - 4.08, 90)        # 1u next to it
place('C3', CX - 1.16, CY + 4.08, 270)        # pin 3, between pairs 0 and 1
place('C7', CX + 1.18, CY + 4.08, 270)        # pin 8, between pairs 2 and 3
place('C10', 193.28, CY + 1.61, 270)          # pin 38, pad 1 north on the pin's lane
# --- 3.3 V pins
place('C24', 192.67, CY + 3.94, 180)          # pin 40
place('C37', CX + 4.25, CY + 4.35, 0)          # 1u, on the same 3.3 V branch
place('C9', CX + 4.25, CY + 2.45, 0)          # pin 11
place('C16', CX + 4.25, CY + 3.40, 0)         # 1u
place('C12', 187.60, 76.84, 270); place('C6', 188.60, 75.88, 90)     # at the J2.14 supply pin
# --- crystal, load capacitors, RSET
XX, YX = 189.41, CY + 0.20
place('X1', XX, YX, 270)                      # pad 1 (XI) north-west, pad 3 (XO) south-east
place('C14', 187.85, YX - 2.96, 180)          # XI, pad 1 east, above the crystal's XI pad
place('C18', 189.33, CY + 3.63, 270)          # XO, pad 1 north
place('R22', 192.87, CY + 3.00, 180)          # RSET pin 39, pad 1 east
place('R41', 190.80, CY + 3.18, 180)          # second half, to ground
# --- straps on the RX lanes (header side of the 22R), LEDs, pull-ups
XS = 188.30
place('R38', XS, 95.41 - 0.51, 90); place('R33', XS, 92.87 - 0.51, 270); place('R39', XS, 90.33 - 0.51, 90)
place('R40', XS, 87.79 - 0.51, 90); place('R32', XS, 85.25 - 0.51, 270)
place('R37', 187.70 + 0.51, 98.20, 0)
place('R24', 187.90, 66.20, 180); place('R34', 187.90, 68.74, 180)        # INT, RESET pull-ups at the header pins
place('R21', CX + 6.60, CY + 0.75, 0); place('R20', CX + 6.60, CY + 1.85, 0)   # MDIO, MDC pull-ups
place('R31', 185.90, 108.00, 0)               # LED0 strap up (pad 1 = 3V3 west)
place('R35', 185.90, 108.96, 180); place('R23', 185.90, 109.92, 180)   # LED1: strap down, 470R (pad 1 = LED1 east)
place('R36', 185.90, 110.88, 180); place('R27', 185.90, 111.84, 180)   # LED2
# --- jack: centre-tap capacitor, chassis RC
place('C4', 190.95, 110.03, 0)
place('C36', 184.95, 120.30, 0); place('R29', 208.15, 120.30, 180)
# --- test points on the back
place('TP1', 195.55, 88.00, 0, 'B'); place('TP5', 192.20, 99.60, 0, 'B')

# =============================================================================================== RGMII RX
YT = 96.60                                    # RX_CLK's westward run
TOOTH = {'RX_CTRL': 95.41, 'RD0': 92.87, 'RD1': 90.33, 'RD2': 87.79, 'RD3': 85.25}
HDR = {n: v[2] for n, v in K.LANES.items()}
PHY_NET = {n: PADNET[('U2', str(v[0]))] for n, v in K.LANES.items()}
HDR_NET = {n: FIX[v[2]]['net'] for n, v in K.LANES.items()}
YTURN = {'RX_CTRL': CY - 5.4, 'RD0': CY - 5.3, 'RD1': CY - 5.2, 'RD2': CY - 5.1, 'RD3': CY - 5.0}
LEN = {}
for n, (r, row) in RXR.items():
    p, s = P(K.LANES[n][0]), pad(r, 2)
    pts = [p, s] if n == 'RX_CLK' else [p, (p[0], YTURN[n]), (s[0], YTURN[n] - (s[0] - p[0])), s]
    LEN[n] = T(PHY_NET[n], F, WL, pts, 'rgmii')


def bumps(xs, y, d, c=0.15, w=0.6):
    """points of a westward run on y with one northward bump (depth d) centred on each x in xs"""
    pts = []
    for xc in xs:
        pts += [(xc + w / 2 + c, y), (xc + w / 2, y - c), (xc + w / 2, y - d + c), (xc + w / 2 - c, y - d),
                (xc - w / 2 + c, y - d), (xc - w / 2, y - d + c), (xc - w / 2, y - c), (xc - w / 2 - c, y)]
    return pts


def rx_hdr(n, d, nb):
    a = pad(RXR[n][0], 1)
    y = TOOTH[n]
    xs = [195.4 - 1.2 * i for i in range(nb)]
    hp = pad(*HDR[n].split('.'))
    if n == 'RX_CTRL':                         # far side: between J2.28/30 and J2.27/29, north on the edge strip, into J2.19 from the west
        head = [a, (a[0] - (y - a[1]), y)]
        tail = [(181.30, y), (181.00, y - 0.30), (181.00, hp[1] + 0.59), (181.59, hp[1]), hp]
    else:
        head = [a, (a[0], y + 0.30), (a[0] - 0.30, y)]
        tail = [(183.86, y), hp]
    return head + (bumps(xs, y, d) if d > 0.31 else []) + tail


def rx_clk():
    a = pad('R15', 1)
    return [a, (a[0], YT + 0.30), (a[0] - 0.30, YT), (188.00, YT), (187.70, YT + 0.30), (187.70, 99.19), pad('J2', 34)]


LEN['RX_CLK'] += T(HDR_NET['RX_CLK'], F, WL, rx_clk(), 'rgmii')
T_RX = LEN['RX_CLK'] + K.MOD['RX_CLK']
for n in TOOTH:
    want = T_RX - K.MOD[n] - LEN[n]
    nat = K.plen(rx_hdr(n, 0, 0))
    assert want >= nat - 1e-6, (n, want, nat)
    nb = max(1, math.ceil((want - nat) / 2.9))
    d = bisect(lambda d: K.plen(rx_hdr(n, d, nb)), 0.32, 2.0, want) if want - nat > 0.05 else 0
    LEN[n] += T(HDR_NET[n], F, WL, rx_hdr(n, d, nb), 'rgmii')
    print(f'  {n}: natural {nat + LEN[n] - K.plen(rx_hdr(n, d, nb)):.2f}, {nb} bumps of {d:.3f}')

# =============================================================================================== RGMII TX
r14w, r13w, r8w, r9w, r10s, r11s = pad('R14', 2), pad('R13', 2), pad('R8', 2), pad('R9', 2), pad('R10', 2), pad('R11', 2)
p = P(20); LEN['TX_CLK'] = T(PHY_NET['TX_CLK'], F, WL, [p, (200.00, p[1]), (r14w[0], p[1] - (r14w[0] - 200.00)), r14w], 'rgmii')
p = P(19); LEN['TX_CTRL'] = T(PHY_NET['TX_CTRL'], F, WL, [p, (200.10, p[1]), (200.10 + (p[1] - r13w[1]), r13w[1]), r13w], 'rgmii')
p = P(18); LEN['TD0'] = T(PHY_NET['TD0'], F, WL, [p, (200.20, p[1]), (200.20 + (p[1] - r8w[1]), r8w[1]), r8w], 'rgmii')
p = P(17); LEN['TD1'] = T(PHY_NET['TD1'], F, WL, [p, (200.30, p[1]), (200.30 + (p[1] - r9w[1]), r9w[1]), r9w], 'rgmii')
p = P(16); LEN['TD2'] = T(PHY_NET['TD2'], F, WL, [p, (r10s[0] - (p[1] - r10s[1]), p[1]), r10s], 'rgmii')
p = P(15); LEN['TD3'] = T(PHY_NET['TD3'], F, WL, [p, (r11s[0], p[1]), r11s], 'rgmii')
XB = {'TX_CLK': 200.60, 'TD0': 201.05, 'TX_CTRL': 201.50, 'TD2': 201.95}      # the bundle going north, east of the RX rows
YJ = 100.60                                                                    # the jog from the resistors to the bundle starts here


def jog(a, x):
    return [a, (a[0], YJ), (x, YJ - (a[0] - x))]


def tx_clk():
    a = pad('R14', 1)
    hp = pad('J2', 35)
    return jog(a, XB['TX_CLK']) + [(XB['TX_CLK'], 84.01), (XB['TX_CLK'] - 1.30, 82.71), (180.30, 82.71), (180.00, 83.01),
                                   (180.00, hp[1] - 0.59), (180.59, hp[1]), hp]


LEN['TX_CLK'] += T(HDR_NET['TX_CLK'], F, WL, tx_clk(), 'rgmii')
T_TX = LEN['TX_CLK'] + K.MOD['TX_CLK']


def tx_ctrl(yd):
    a, hp = pad('R13', 1), pad('J2', 2)
    x = XB['TX_CTRL']
    return jog(a, x) + [(x, yd), (x - (yd - hp[1]), hp[1]), hp]


yd = bisect(lambda y: K.plen(tx_ctrl(y)), 62.0, 80.0, T_TX - K.MOD['TX_CTRL'] - LEN['TX_CTRL'])
LEN['TX_CTRL'] += T(HDR_NET['TX_CTRL'], F, WL, tx_ctrl(yd), 'rgmii')
YD0 = yd + 1.40                               # TD0's diagonal, parallel to TX_CTRL's and 0.67 mm inside it


def td0(xl, nf=2):
    a, hp = pad('R8', 1), pad('J2', 4)
    x = XB['TD0']
    pts = jog(a, x)
    for i in range(nf):                        # fingers to the west, north of TX_CLK's run
        y = 81.50 - 0.90 * i
        pts += [(x, y + 0.15), (x - 0.15, y), (xl + 0.15, y), (xl, y - 0.15), (xl, y - 0.30), (xl + 0.15, y - 0.45), (x - 0.15, y - 0.45), (x, y - 0.60)]
    return pts + [(x, YD0), (x - (YD0 - hp[1]), hp[1]), hp]


xl = bisect(lambda v: K.plen(td0(v)), 200.0, 186.0, T_TX - K.MOD['TD0'] - LEN['TD0'])
LEN['TD0'] += T(HDR_NET['TD0'], F, WL, td0(xl), 'rgmii')
print(f'  TX_CTRL diagonal from y {yd:.2f}; TD0 fingers reach x {xl:.2f}')


XRET = 206.85                                  # return column of the three accordions, 0.29 mm west of the J3 pads


def td2(xw, n=15):
    """north on its bundle lane to y 72.4, accordion going north, back south on the return column, through the J3.9/J3.11 gap into J3.10"""
    a, hp = pad('R10', 1), pad('J3', 10)
    x = XB['TD2']
    s = serp(x + 0.30, 206.40, xw, 72.10, n, -0.45)
    ye = s[-1][1]
    return jog(a, x) + [(x, 72.40)] + s[:-1] + [(XRET - 0.15, ye), (XRET, ye + 0.15), (XRET, 72.25), (XRET + 0.30, 72.55), (209.26, 72.55), hp]


def td3(xw, n=23):
    """fifth lane of the bundle (x 202.40) to y 84.3, accordion going north, back south on the return column into J3.19"""
    a, hp = pad('R11', 1), pad('J3', 19)
    x = 202.40
    yk = a[1] - 2.73                             # parallel to TD2's jog, 0.45 mm from it
    s = serp(x + 0.30, 206.40, xw, 84.00, n, -0.45)
    ye = s[-1][1]
    return [a, (a[0], yk), (x, yk - (a[0] - x)), (x, 84.30)] + s[:-1] + [(XRET - 0.15, ye), (XRET, ye + 0.15), (XRET, hp[1] - (hp[0] - XRET)), hp]


def td1(xw, n=20):
    """east under R10 and R11, north, accordion going north between TD3's lane and the return column, back south into J3.31"""
    a, hp = pad('R9', 1), pad('J3', 31)
    xi = 205.85
    s = serp(xi - 0.30, xw, 206.40, 98.30, n, -0.45)
    ye = s[-1][1]
    return [a, (xi - 0.25, a[1]), (xi, a[1] - 0.25), (xi, 98.60)] + s[:-1] + [(XRET - 0.15, ye), (XRET, ye + 0.15), (XRET, hp[1] - (hp[0] - XRET)), hp]


def solve(fn, name, lo, hi, counts):
    want = T_TX - K.MOD[name] - LEN[name]
    n = next(n for n in counts if K.plen(fn(lo, n)) >= want)
    x = bisect(lambda v: K.plen(fn(v, n)), hi, lo, want)
    LEN[name] += T(HDR_NET[name], F, WL, fn(x, n), 'rgmii')
    return n, x


N2, xw2 = solve(td2, 'TD2', 202.40, 205.6, (9, 11, 13, 15, 17, 19, 21))
N3, xw3 = solve(td3, 'TD3', 202.40, 205.6, (15, 17, 19, 21, 23, 25, 27))
N1, xw1 = solve(td1, 'TD1', 202.85, 205.0, (12, 14, 16, 18, 20, 22, 24, 26))
print(f'  TD2 {N2} legs from x {xw2:.2f}; TD3 {N3} legs from x {xw3:.2f}; TD1 {N1} legs from x {xw1:.2f};  RX target {T_RX + K.RES:.2f}, TX target {T_TX + K.RES:.2f}')

# =============================================================================================== cable pairs
DY = 17.5
J = lambda n: pad('J1', n)


def mdi(pin, pts):
    T(PADNET[('U2', str(pin))], F, WM, pts, 'mdi')


def diag_to(p, ys, x):          # from pad p straight south to ys, 45 degrees to x, returns the three points
    return [p, (p[0], ys), (x, ys + abs(x - p[0]))]


YS0 = CY + 2.90
mdi(1, diag_to(P(1), YS0 - 0.067, 192.117) + [J(2)])
mdi(2, diag_to(P(2), YS0, 192.447) + [(192.447, 113.356), (192.697, 113.606), (193.137, 113.606), (193.387, 113.356), J(3)])
YS1 = CY + 4.92
mdi(4, diag_to(P(4), YS1, 194.492) + [(194.492, 113.46), (193.2, 114.752), (193.2, 116.47), (193.35, 116.62), (195.614971, 116.62), (195.764971, 116.47),
                                     (195.764971, 116.37), (195.614971, 116.22), (194.807, 116.22), (194.657, 116.07), J(4)])
mdi(5, diag_to(P(5), YS1 + 0.067, 194.822) + [(194.822, 113.46), (196.132, 114.77), (196.132, 115.641137), (196.755863, 116.265), (197.638137, 116.265), (198.467, 115.436137), J(7)])
mdi(6, diag_to(P(6), CY + 5.20, 196.867) + [(196.867, 113.800896), (196.617, 114.050896), (196.234896, 114.050896), (195.927, 113.743), J(5)])
mdi(7, diag_to(P(7), CY + 5.267, 197.197) + [(197.197, 113.65), (197.297, 113.75), (197.784408, 113.75), (197.884408, 113.85), (197.884408, 114.512592), J(6)])
mdi(9, diag_to(P(9), YS0, 199.737) + [J(8)])
mdi(10, diag_to(P(10), YS0 - 0.067, 200.067) + [(200.067, 113.356), (200.317, 113.606), (200.757, 113.606), (201.007, 113.356), J(9)])

# =============================================================================================== supplies, slow nets
def path(*pts):
    """joins the points with 45-degree-then-straight pieces"""
    out = [pts[0]]
    for q in pts[1:]:
        out += dv(out[-1], q)[1:]
    return out


def pathv(*pts):
    out = [pts[0]]
    for q in pts[1:]:
        out += vd(out[-1], q)[1:]
    return out


REG = PADNET[('U2', '30')]
# --- switcher: REG_OUT copper from pin 30 west into L1, 3.3 V strip over pins 28/29 with the three input capacitors on it
Z('REG_OUT_F', REG, F, [(192.90, 100.20), (194.30, 100.20), (194.30, 101.62), (195.26, 101.62), (195.26, 102.50), (195.06, 102.50), (195.06, 102.05), (192.90, 102.05)])
Z('V33_CIN_F', V33, F, [(195.46, 98.85), (195.30, 98.85), (195.30, 97.50), (195.85, 97.50), (195.85, 98.85), (196.06, 98.85), (196.06, 102.60), (195.46, 102.60)])
V(V33, 195.55, 97.75); V(V33, 195.55, 98.35)
T(GND, F, 0.50, [(194.82, pad('C2', 2)[1]), (194.82, 98.00)])
T(GND, F, 0.30, [(194.82, 98.35), (194.15, 98.35)])
V(GND, 194.70, 98.00); V(GND, 194.15, 98.35)
Z('V10_COUT_F', V10, F, [(189.60, 97.69), (191.06, 97.69), (191.06, 100.20), (189.60, 100.20)])
V(V10, 189.95, 98.00); V(V10, 189.95, 98.90)
for c in ('C21', 'C23'):
    g = pad(c, 2)
    T(GND, F, 0.30, path(g, (192.55, 98.47)))
V(GND, 192.55, 98.47)
# --- 3.3 V: from J2.14 on F past C12/C6 to a via, then on B down to the input capacitors (TP1 on the way)
T(V33, F, 0.80, [pad('J2', 14), (195.55, 76.36)])
V(V33, 195.55, 76.36); V(V33, 194.85, 76.36)
T(V33, Bc, 0.80, [(195.55, 76.36), (195.55, 98.35)])
T(V33, F, 0.25, [pad('R24', 1), pad('R34', 1), (188.41, 69.20), (189.40, 70.19), (189.40, 76.36)])
# west branch on B from the J2.14 pin: straps R32/R33, LED0 strap, pin 40
XW = 186.60
T(V33, Bc, 0.50, [pad('J2', 14), (186.36, 76.36), (XW, 76.60), (XW, 110.30), (187.05, 110.75), (191.50, 110.75), (192.40, 109.85)])
for r in ('R32', 'R33'):
    p1 = pad(r, 1)
    T(V33, F, 0.25, [p1, (XW, p1[1])]); V(V33, XW, p1[1])
V(V33, 192.40, 109.85)
T(V33, F, 0.25, pathv(pad('C24', 1), (193.00, 109.30), (192.40, 109.85)))
T(V33, F, 0.20, [P(40), (194.25, P(40)[1]), (194.25, 108.15), (193.46, 108.94), pad('C24', 1)])
r31 = pad('R31', 1)
V(V33, 184.60, r31[1]); T(V33, F, 0.25, [r31, (184.60, r31[1])])
T(V33, Bc, 0.30, [(XW, 106.90), (185.70, 106.90), (184.60, 108.00)])
# south-east branch on B from J3.23: MDIO/MDC pull-ups, pin 11 with C9, C16, C37
T(V33, Bc, 0.50, [pad('J3', 23), (206.90, 89.06), (206.60, 89.36), (206.60, 104.70), (205.00, 106.30), (205.00, 109.60), (204.50, 110.10), (200.30, 110.10), (199.80, 109.60), (199.80, 108.10)])
V(V33, 205.00, 106.30); V(V33, 199.80, 108.10)
T(V33, F, 0.25, [pad('R21', 2), (204.42, 106.30), pad('R20', 2)][0:1] + [(pad('R21', 2)[0], 106.30), pad('R20', 2)])
T(V33, F, 0.25, [(pad('R21', 2)[0], 106.30), (205.00, 106.30)])
T(V33, F, 0.20, [P(11), (199.75, P(11)[1]), (200.40, P(11)[1] + 0.65), pad('C9', 1)])
T(V33, F, 0.30, [pad('C9', 1), pad('C16', 1), pad('C37', 1)])
T(V33, F, 0.25, [(199.80, 108.10), (200.10, 108.40), pad('C16', 1)])
# --- 1.0 V on B: output capacitors -> east to pin 21 -> south under the east pad row -> pin 8 -> pin 3 -> pin 38 (TP5 on the first leg)
T(V10, Bc, 0.50, [(189.95, 98.00), (189.95, 98.90), (190.65, 99.60), (198.70, 99.60), (199.60, 100.50), (199.60, 101.40)])
V(V10, 199.60, 101.40)
T(V10, F, 0.30, [pad('C13', 1), pad('C17', 1)])
T(GND, F, 0.30, [pad('C13', 2), pad('C17', 2)]); T(GND, F, 0.25, [(199.60, pad('C13', 2)[1]), (199.60, 99.60)]); V(GND, 199.60, 99.60)
T(V10, F, 0.20, [P(21), (P(21)[0], pad('C13', 1)[1])])
T(V10, Bc, 0.40, [(199.60, 101.40), (199.00, 102.00), (199.00, 109.20), (198.80, 109.40), (194.00, 109.40), (192.45, 107.85), (192.45, 106.20)])
V(V10, 199.00, 109.20); V(V10, 195.00, 109.40); V(V10, 192.45, 106.20)
T(V10, F, 0.20, pathv(P(3), pad('C3', 1)))
T(V10, F, 0.20, pathv(P(8), pad('C7', 1)))
T(V10, F, 0.25, pathv(pad('C3', 1), (195.00, 109.09), (195.00, 109.40)))
T(V10, F, 0.25, pathv(pad('C7', 1), (199.00, 109.20)))
T(V10, F, 0.20, [P(38), (193.28, P(38)[1])])
T(V10, F, 0.25, [pad('C10', 1), (192.52, 106.13), (192.45, 106.20)][0:1] + [(192.45, 106.13)])
V(GND, 195.20, 110.15); T(GND, F, 0.25, pathv(pad('C3', 2), (195.20, 110.15)))
V(GND, 198.60, 110.35); T(GND, F, 0.25, pathv(pad('C7', 2), (198.60, 110.35)))
# --- crystal, RSET
x1, x3 = pad('X1', 1), pad('X1', 3)
T(net('X1', 1), F, WL, [P(36), (x1[0], P(36)[1]), x1, (x1[0], 103.00), pad('C14', 1)][0:3] + pathv(x1, pad('C14', 1))[1:], 'xtal')
T(net('X1', 3), F, WL, [P(37), (191.45, P(37)[1]), (190.95, P(37)[1] + 0.50), (x3[0], P(37)[1] + 0.50), x3], 'xtal')
T(net('X1', 3), F, WL, pathv(x3, (pad('C18', 1)[0], 107.55)) + [pad('C18', 1)], 'xtal')
T(net('U2', 39), F, WL, [P(39), (193.85, P(39)[1]), (193.85, pad('R22', 1)[1]), pad('R22', 1)])
T(net('R22', 2), F, 0.20, pathv(pad('R22', 2), pad('R41', 1)))
V(GND, 190.36, 102.85); T(GND, F, 0.30, [pad('X1', 4), (190.36, 102.85)])
V(GND, 189.41, 106.35); T(GND, F, 0.30, [pad('X1', 2), (189.41, 106.35)])
# --- straps: ground vias in line with the pad, away from the lane
for r, dy in (('R38', -0.79), ('R39', -0.71), ('R40', -0.72)):
    g = pad(r, 2)
    V(GND, g[0], g[1] + dy); T(GND, F, 0.25, [g, (g[0], g[1] + dy)])
g = pad('R37', 2)
V(GND, g[0], 97.40); T(GND, F, 0.25, [g, (g[0], 97.40)])
# --- slow nets (suggested paths; all of them checked like the rest)
NI, NR, NMC, NMD = net('J2', 6), net('J2', 8), net('J3', 1), net('J3', 3)
T(NI, F, WL, [pad('J2', 6), pad('R24', 2)], 'slow'); T(NR, F, WL, [pad('J2', 8), pad('R34', 2)], 'slow')
# INT: pin 31 -> via in the pocket west of the PHY -> B: west, north, through the header gaps to J2.6
V(NI, 193.40, 102.55)
T(NI, F, WL, [P(31), (193.95, P(31)[1]), (193.40, P(31)[1] - 0.55), (193.40, 102.55)], 'slow')
T(NI, Bc, WL, [(193.40, 102.55), (192.45, 101.60), (189.60, 101.60), (189.30, 101.30), (189.30, 70.31), (189.00, 70.01), (184.16, 70.01), (183.86, 69.71),
               (183.86, 67.47), pad('J2', 6)], 'slow')
# RESET: pin 12 -> via -> B north, west along the gap between the J2.6 and J2.8 rows
V(NR, 200.75, 106.65)
T(NR, F, WL, [P(12), (200.50, P(12)[1]), (200.75, 106.65)], 'slow')
T(NR, Bc, WL, [(200.75, 106.65), (200.75, 67.77), (200.45, 67.47), (186.40, 67.47), pad('J2', 8)], 'slow')
# MDC, MDIO: pins 13/14 -> vias with the pull-ups behind them -> B north to J3.1 / J3.3
V(NMD, 202.20, 105.70); V(NMC, 201.55, 106.35)
r21, r20 = pad('R21', 1), pad('R20', 1)
T(NMD, F, WL, [P(14), (202.10, P(14)[1]), (202.20, 105.70), (r21[0] - 0.05, r21[1]), r21][0:2] + [(202.20, 105.70)], 'slow')
T(NMD, F, WL, pathv((202.20, 105.70), r21), 'slow')
T(NMC, F, WL, [P(13), (201.20, P(13)[1]), (201.55, 106.35)], 'slow')
T(NMC, F, WL, [(201.55, 106.35), (r20[0] - 0.50, 106.35), r20], 'slow')
T(NMD, Bc, WL, [(202.20, 105.70), (202.20, 63.96), (202.50, 63.66), pad('J3', 3)], 'slow')
T(NMC, Bc, WL, [(201.55, 106.35), (201.55, 61.42), (201.85, 61.12), pad('J3', 1)], 'slow')
# LEDs: pins 32-34 -> vias in the pocket -> B under the crystal -> vias south-west -> F to the resistors
L0, L1n, L2 = net('U2', 32), net('U2', 33), net('U2', 34)
V(L0, 192.90, 103.45); V(L1n, 192.55, 104.25); V(L2, 193.35, 104.55)
T(L0, F, WL, [P(32), (193.05, P(32)[1]), (192.90, 103.45)], 'slow')
T(L1n, F, WL, [P(33), (192.80, P(33)[1]), (192.55, 104.25)], 'slow')
T(L2, F, WL, [P(34), (193.50, P(34)[1]), (193.35, 104.55)], 'slow')
XL = (187.45, 188.10, 188.75)
YL = (108.00, 108.70, 109.40)
T(L0, Bc, WL, [(192.90, 103.45), (XL[0] + 0.30, 103.45), (XL[0], 103.75), (XL[0], YL[0])], 'slow')
T(L1n, Bc, WL, [(192.55, 104.25), (XL[1] + 0.30, 104.25), (XL[1], 104.55), (XL[1], YL[1] - 0.30), (XL[1] - 0.30, YL[1]), (XL[0], YL[1])], 'slow')
T(L2, Bc, WL, [(193.35, 104.55), (192.90, 105.00), (XL[2] + 0.30, 105.00), (XL[2], 105.30), (XL[2], YL[2] - 0.30), (XL[2] - 0.30, YL[2]), (XL[0], YL[2])], 'slow')
for n_, y in zip((L0, L1n, L2), YL):
    V(n_, XL[0], y)
T(L0, F, WL, [(XL[0], YL[0]), pad('R31', 2)], 'slow')
T(L1n, F, WL, pathv((XL[0], YL[1]), pad('R35', 1)) + [pad('R23', 1)], 'slow')
r36 = pad('R36', 1)
T(L2, F, WL, [(XL[0], YL[2]), (XL[0], r36[1] - 0.55), (XL[0] - 0.55, r36[1]), r36, pad('R27', 1)], 'slow')
NL, NA = net('J1', 11), net('J1', 14)
a = pad('R23', 2)
T(NL, F, WL, [a, (182.50, a[1]), (182.10, a[1] + 0.40), (182.10, 121.45), (185.95, 125.30), (188.787, 125.30), pad('J1', 11)], 'slow')
a = pad('R27', 2)
T(NA, F, WL, [a, (182.85, a[1]), (182.45, a[1] + 0.40), (182.45, 121.30), (186.00, 124.85), (201.587, 124.85), pad('J1', 14)], 'slow')
for r in ('R35', 'R36'):
    g = pad(r, 2)
    V(GND, 184.55, g[1]); T(GND, F, 0.25, [g, (184.55, g[1])])
# centre tap
V(GND, 189.62, pad('C4', 1)[1]); T(GND, F, 0.25, [pad('C4', 1), (189.62, pad('C4', 1)[1])])
g = pad('C14', 2)
V(GND, g[0], 101.45); T(GND, F, 0.25, [g, (g[0], 101.45)])
c42 = pad('C4', 2)
T(net('J1', 1), F, 0.20, [c42, (c42[0], 111.00), (190.847, 111.583), pad('J1', 1)])


# --- the remaining ground pads: one via each, found by search (nearest free spot, stub at 0/45/90 degrees)
def ground_vias():
    plan = dict(placement=[dict(ref=r, x=x, y=y, rot=rot, side=s) for r, (x, y, rot, s) in PL.items()], tracks=TR, vias=VI, zones=ZN, netlist_changes=NC)
    Bd = K.Board(plan)
    in1 = Bd.plane('In1').buffer(-0.5)
    edge = Bd.outline.buffer(-0.7)
    gnd = [i for i in Bd.items if i.net == GND and i.kind in ('track', 'via')]
    todo = []
    for it in Bd.items:
        if it.kind == 'pad' and it.net == GND and len(it.layers) == 1 and it.ref != 'U2' and not it.ref.startswith('TP'):
            if not any(g.geom.intersects(it.geom) for g in gnd):
                todo.append(it)
    dirs = [(1, 0), (-1, 0), (0, 1), (0, -1), (.7071, .7071), (-.7071, .7071), (.7071, -.7071), (-.7071, -.7071)]
    added = []
    for it in todo:
        others = [o for o in Bd.items if o.net != GND] + added
        smd = [o for o in Bd.items if o.kind == 'pad' and len(o.layers) == 1 and o is not it]
        c = it.geom.centroid
        best = None
        for margin in (0.25, 0.16):
            for k in range(6, 30):
                for dx, dy in dirs:
                    d = k * 0.1
                    vx, vy = round(c.x + dx * d, 3), round(c.y + dy * d, 3)
                    v = Point(vx, vy).buffer(0.225, 16)
                    if not in1.contains(v) or not edge.contains(v) or v.distance(it.geom) < 0.12:
                        continue
                    if any(v.distance(h) < 0.35 for h in Bd.npth) or any(v.distance(o.geom) < 0.10 for o in smd):
                        continue
                    stub = LineString([(c.x, c.y), (vx, vy)]).buffer(0.125, 8)
                    ok = True
                    for o in others:
                        need = (0.35 if 'CHASSIS' in o.net else margin)
                        if o.geom.distance(v) < need or ('F' in o.layers and o.geom.distance(stub) < need):
                            ok = False; break
                    if ok:
                        best = (vx, vy); break
                if best:
                    break
            if best:
                break
        if not best:
            print('  NO GROUND VIA FOUND for', it.name); continue
        V(GND, *best); T(GND, F, 0.25, [(round(c.x, 4), round(c.y, 4)), best])
        added.append(K.Item('via', '~gndvia', K.LAYERS, Point(*best).buffer(0.225, 16).buffer(-0.0), 'gv'))
        Bd.items.append(K.Item('via', GND, K.LAYERS, Point(*best).buffer(0.225, 16), 'gv'))
        print(f'  ground via for {it.name}: ({best[0]:.2f}, {best[1]:.2f})')


# =============================================================================================== zones
for ln in ('F.Cu', 'In1.Cu', 'In2.Cu', 'B.Cu'):
    s = ln.split('.')[0]
    xw, xe = (185.20, 207.90) if s == 'F' else (186.95, 206.20)     # the component side also clears the tabs to C36 and R29
    # main ground: the whole board, with a slot round the void (no plane under the jack's signal pins and the chassis island)
    Z(f'GND_{s}', GND, ln, [(178.5, 54.5), (214.7, 54.5), (214.7, 128.3), (xe, 128.3), (xe, 116.40), (203.90, 116.40), (203.90, 111.14),
                            (189.30, 111.14), (189.30, 116.40), (xw, 116.40), (xw, 128.3), (178.5, 128.3)])
    Z(f'GND_{s}_south', GND, ln, [(xw - 0.2, 124.40), (xe + 0.2, 124.40), (xe + 0.2, 128.3), (xw - 0.2, 128.3)])
    isl = [(187.50, 117.20), (201.50, 117.20), (201.50, 114.40), (203.05, 114.40), (203.05, 117.20), (205.70, 117.20), (205.70, 123.40), (187.50, 123.40)]
    if s == 'F':   # tabs to C36 (west) and R29 (east) on the component side only
        isl = [(187.50, 117.20), (201.50, 117.20), (201.50, 114.40), (203.05, 114.40), (203.05, 117.20), (205.70, 117.20), (205.70, 119.30), (207.35, 119.30),
               (207.35, 121.30), (205.70, 121.30), (205.70, 123.40), (187.50, 123.40), (187.50, 121.30), (185.75, 121.30), (185.75, 119.30), (187.50, 119.30)]
    Z(f'CHASSIS_{s}', CH, ln, isl)

ground_vias()
json.dump(dict(placement=[dict(ref=r, x=x, y=y, rot=rot, side=s) for r, (x, y, rot, s) in PL.items()], tracks=TR, vias=VI, zones=ZN,
               netlist_changes=NC, offboard_joins=[['J2.14', 'J3.23']], meta=dict(CX=CX, CY=CY)), open(os.path.join(HERE, 'inner_plan.json'), 'w'), indent=0)
print('written', len(PL), 'parts', len(TR), 'tracks')
