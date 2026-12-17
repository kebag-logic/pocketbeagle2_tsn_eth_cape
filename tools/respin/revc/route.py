"""Rev C routing plan: hand-specified copper for the critical nets (MDI pairs, RGMII, trunks).
Read-only: builds a Plan from the saved board, checks it and draws it. Nothing is written to KiCad here."""
import sys, os, math
HERE = os.path.dirname(os.path.abspath(__file__))
for _p in (HERE, os.path.join(HERE, '..'), os.path.join(HERE, '..', 'topside')):
    if _p not in sys.path:
        sys.path.insert(0, _p)
from model import load, Plan, length

F, B = 'F.Cu', 'B.Cu'
MIL = 0.0254
# PocketBeagle 2 module-side lengths (mm), from LENGTH_OFFICIAL.ods
MOD = {k: v * MIL for k, v in dict(RD0=1808.5, RD1=1520.17, RD2=1511.44, RD3=1459.68, RX_CLK=2204.81, RX_CTRL=1350.87,
                                   TD0=1182.32, TD1=1991.72, TD2=785.48, TD3=328.86, TX_CLK=2442.23, TX_CTRL=2925.95).items()}
VIA_LEN = 1.6          # a via counts as the board thickness

pads, fps, tracks = load()
PM = {}
for _q in pads:
    PM.setdefault((_q.ref, _q.num), _q)
C = lambda r, n: PM[(r, str(n))].center
NET = lambda r, n: PM[(r, str(n))].net

plan = Plan()
LEN, NV = {}, {}


def seg(net, layer, pts, w, tag=''):
    q = [(round(pts[0][0], 4), round(pts[0][1], 4))]
    for x, y in pts[1:]:
        p = (round(x, 4), round(y, 4))
        if math.dist(p, q[-1]) > 1e-6:
            q.append(p)
    for a, b in zip(q, q[1:]):
        dx, dy = abs(b[0] - a[0]), abs(b[1] - a[1])
        assert dx < 2e-4 or dy < 2e-4 or abs(dx - dy) < 2e-3, ('not 45 deg', net, a, b)
    plan.seg(net, layer, q, w, tag or net)
    LEN[net] = LEN.get(net, 0) + length(q)
    return length(q)


def via(net, x, y, tag=''):
    plan.via(net, round(x, 4), round(y, 4), tag=tag or net + ' via')
    NV[net] = NV.get(net, 0) + 1


def offset(pts, d):
    """left-hand offset (map view, y down) of a polyline, mitred joins"""
    nr = []
    for a, b in zip(pts, pts[1:]):
        L = math.dist(a, b)
        ux, uy = (b[0] - a[0]) / L, (b[1] - a[1]) / L
        nr.append((uy, -ux))
    out = []
    for i, p in enumerate(pts):
        if i == 0:
            nx, ny = nr[0]
        elif i == len(pts) - 1:
            nx, ny = nr[-1]
        else:
            (ax, ay), (bx, by) = nr[i - 1], nr[i]
            dot = ax * bx + ay * by
            nx, ny = (ax + bx) / (1 + dot), (ay + by) / (1 + dot)
        out.append((p[0] + d * nx, p[1] + d * ny))
    return out


def bisect(fn, lo, hi, target, tol=1e-4):
    """fn monotonic in the parameter; returns the parameter giving fn == target"""
    flo, fhi = fn(lo), fn(hi)
    assert min(flo, fhi) - 1e-6 <= target <= max(flo, fhi) + 1e-6, (flo, fhi, target)
    for _ in range(80):
        mid = (lo + hi) / 2
        fm = fn(mid)
        if abs(fm - target) < tol:
            return mid
        if (fm < target) == (flo < fhi):
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2


# ---------------------------------------------------------------- MDI pairs
WM, HP = 0.13, 0.165          # 0.13 mm tracks, 0.2 mm gap


def mdi():
    PX = C('U2', 1)[0]                       # west pad row centre x
    MD = [  # k, P pin, N pin, pair centre y at the PHY, vertical lane x, jack channel x, end of the diagonal y
        (0, 1, 2, 72.5, 187.22, 192.282, 93.6),
        (1, 4, 5, 74.0, 188.08, 194.4, 92.5),
        (2, 7, 8, 75.5, 188.94, 197.032, 93.6),
        (3, 10, 11, 77.0, 189.8, 199.902, 93.6),
    ]
    r = 0.5
    for k, pp, pn, yc, xc, xch, ye in MD:
        netp, netn = NET('U2', pp), NET('U2', pn)
        ys = {0: 96.05, 1: 92.7, 2: 95.6, 3: 96.05}[k]
        ctr = [(192.465, yc), (xc + r, yc), (xc, yc + r), (xc, ye - (xch - xc)), (xch, ye), (xch, ys)]
        P = [(PX, yc - 0.25), (192.55, yc - 0.25)] + offset(ctr, -HP)
        N = [(PX, yc + 0.25), (192.55, yc + 0.25)] + offset(ctr, +HP)
        c = 0.25
        if k in (0, 3):                      # P straight to the south-row pin, N curls into the north-row pin
            jp, jn = (2, 3) if k == 0 else (8, 9)
            (xp, yp), (xn, yn) = C('J1', jp), C('J1', jn)
            P += [(xp, yp)]
            x = N[-1][0]
            N += [(x + c, ys + c), (xn - c, ys + c), (xn, ys), (xn, yn)]
            seg(netp, F, P, WM); seg(netn, F, N, WM)
        elif k == 2:                         # N straight to pin 6, P curls into pin 5
            (xp, yp), (xn, yn) = C('J1', 5), C('J1', 6)
            N += [(xn, yn)]
            x = P[-1][0]
            P += [(x - c, ys + c), (xp + c, ys + c), (xp, ys), (xp, yp)]
            seg(netp, F, P, WM); seg(netn, F, N, WM)
        else:                                # pair 1: pins 4 and 7 are nested around pair 2 -> B.Cu at the jack
            vp, vn = (194.0, 93.3), (194.8, 93.3)
            P += [(vp[0], P[-1][1] + (P[-1][0] - vp[0])), vp]
            N += [(vn[0], N[-1][1] + (vn[0] - N[-1][0])), vn]
            seg(netp, F, P, WM); seg(netn, F, N, WM)
            via(netp, *vp); via(netn, *vn)
            bc = [(195.2, 93.735), (196.6, 93.735), (197.197, 94.332), (197.197, 95.95)]
            (xp, yp), (xn, yn) = C('J1', 4), C('J1', 7)
            Pb = [vp, (194.6, 93.9)] + offset(bc, -HP)
            Nb = [vn, (195.07, 93.57)] + offset(bc, +HP)
            x, y = Pb[-1]
            Pb += [(x, 96.18), (x - 0.25, 96.43), (xp + 1.27, 96.43), (xp, yp)]
            x, y = Nb[-1]
            # N wraps round the east side of pin 7: makes up for the longer P run to pin 4
            Nb += [(x, 96.1), (x + 0.33, 96.43), (198.95, 96.43), (199.35, 96.03), (199.35, yn + 0.39), (xn + 0.493, yn), (xn, yn)]
            seg(netp, B, Pb, WM); seg(netn, B, Nb, WM)
    for k, pp, pn, *_ in MD:
        a, b = LEN[NET('U2', pp)], LEN[NET('U2', pn)]
        print(f"MDI{k}: P {a:.3f}  N {b:.3f}  skew {a - b:+.3f}")


# ---------------------------------------------------------------- PHY pin escapes (F.Cu)
WR, WS, WP = 0.15, 0.2, 0.25          # RGMII, slow signals, supply-pin stubs
V42, V41 = (196.7, 72.55), (197.4, 72.4)   # ring vias of the two adjacent supply pins, staggered


def phy_escapes():
    X = lambda n: C('U2', n)[0]
    Y = lambda n: C('U2', n)[1]
    # supply pins through the pad into the ring (vias between the pad row and the exposed pad)
    for pin, vx, vy in ((3, 194.035, 73.25), (6, 194.035, 74.75), (9, 194.035, 76.25), (31, 199.085, 74.75)):
        seg(NET('U2', pin), F, [C('U2', pin), (vx, vy)], WP)
        via(NET('U2', pin), vx, vy)
    seg(NET('U2', 30), F, [C('U2', 30), (199.485, 75.25), (199.085, 75.65)], WP); via(NET('U2', 30), 199.085, 75.65)
    seg(NET('U2', 42), F, [C('U2', 42), (X(42), 72.44), V42], WP); via(NET('U2', 42), *V42)
    seg(NET('U2', 41), F, [C('U2', 41), (X(41), 72.31), V41], WP); via(NET('U2', 41), *V41)
    seg(NET('U2', 24), F, [C('U2', 24), (X(24), 78.0), (199.1, 77.79), (199.1, 77.5)], WS); via(NET('U2', 24), 199.1, 77.5)
    seg(NET('U2', 44), F, [C('U2', 44), (195.81, 72.36), (195.95, 72.5)], WR); via(NET('U2', 44), 195.95, 72.5)
    # decoupling at the pins
    for pin, cap in ((3, 'C1'), (6, 'C7'), (9, 'C5')):
        seg(NET('U2', pin), F, [C('U2', pin), C(cap, 1)], WP)
    seg(NET('U2', 30), F, [C('U2', 30), (C('C6', 1)[0], Y(30))], WP)
    seg(NET('U2', 41), F, [C('U2', 41), (X(41), C('C9', 1)[1])], WP)
    seg(NET('U2', 19), F, [C('U2', 19), (X(19), 79.3), (X(19) + 0.6, 79.9), C('C2', 1)], WP)
    # RBIAS
    seg(NET('U2', 12), F, [C('U2', 12), (C('R22', 1)[0], Y(12))], WS)
    # crystal
    x1, x3 = C('X1', 1), C('X1', 3)
    seg(NET('U2', 15), F, [C('U2', 15), (X(15), x1[1] - 0.55 - (x1[0] - X(15))), (x1[0], x1[1] - 0.55), x1], WS)
    seg(NET('U2', 15), F, [x1, C('C14', 1)], WS)
    seg(NET('U2', 14), F, [C('U2', 14), (X(14), 80.35), (194.56, 80.6), (194.56, x3[1] - (194.56 - x3[0])), x3], WS)
    c18 = C('C18', 1)
    seg(NET('U2', 14), F, [x3, (c18[0] + (x3[1] - c18[1]), x3[1]), c18], WS)
    # MDC / MDIO -> vias south of the PHY
    seg(NET('U2', 16), F, [C('U2', 16), (X(16), 79.6)], WS); via(NET('U2', 16), X(16), 79.6)
    seg(NET('U2', 17), F, [C('U2', 17), (X(17), 79.41), (196.15, 79.75)], WS); via(NET('U2', 17), 196.15, 79.75)
    # north side: LEDs, INT pull-up, RESET via, straps
    seg(NET('U2', 47), F, [C('U2', 47), (X(47), 71.02), C('R23', 1)], WR)
    seg(NET('U2', 45), F, [C('U2', 45), (X(45), 71.07), C('R27', 1)], WR)
    r24 = C('R24', 2)
    seg(NET('U2', 44), F, [C('U2', 44), (X(44), r24[1] + 0.49), (r24[0], r24[1] + 0.28), r24], WR)
    seg(NET('U2', 43), F, [C('U2', 43), (X(43), 70.6), (196.45, 70.46), (196.45, 70.2)], WR); via(NET('U2', 43), 196.45, 70.2)
    seg(NET('U2', 38), F, [C('U2', 38), C('R12', 2)], WR)                     # RX_CTRL to its series resistor
    r30, r7, r12 = C('R30', 1), C('R7', 2), C('R12', 2)
    seg(NET('U2', 38), F, [r30, (r12[0], r30[1])], WS)
    seg(NET('U2', 38), F, [r7, r30], WS)
    r13 = C('R13', 2)
    seg(NET('U2', 37), F, [C('U2', 37), (X(37), r13[1] + 0.54), (r13[0], r13[1] + 0.25), r13], WR)
    # 3V3 of the north cluster: R24.1 - R30.2 - via - C9.1
    a, b, c9 = C('R24', 1), C('R30', 2), C('C9', 1)
    seg(NET('R24', 1), F, [a, (a[0], b[1] + 0.29), (a[0] + 0.29, b[1]), b], WP)
    seg(NET('R24', 1), F, [b, (b[0], 69.31), (197.25, 69.72), (197.25, c9[1]), c9], WP)
    seg('GND', F, [C('C9', 2), (C('C9', 2)[0], 69.65)], 0.3); via('GND', C('C9', 2)[0], 69.65)


# ---------------------------------------------------------------- RGMII RX: F.Cu only, no vias
LANE = dict(RX_CLK=204.98, RD0=205.36, RD1=205.74, RD2=206.12, RD3=206.50, RX_CTRL=206.88)
GAP_X = 209.26       # between the two header columns
XS2 = 206.6          # clock lane past the jack shield tab: over ground, 0.4 mm from the edge of the chassis gap


def rx():
    c = 0.3
    out = {}

    def loop(x0, y0, top, lane, pad):
        px, py = pad
        g = py - 1.27
        return [(x0, y0), (x0, top + c), (x0 + c, top), (lane - c, top), (lane, top + c), (lane, g - c), (lane + c, g),
                (px - 1.27, g), (px, py)]

    def phy_side(pin, res):
        (px, py), (rx_, ry) = C('U2', pin), C(res, 2)
        return [(px, py), (rx_ - 0.3, py), (rx_, py - 0.3), (rx_, ry)]

    # RD0: straight east, no loop -> its natural length sets the group
    r2, r1 = C('R16', 2), C('R16', 1)
    p0 = [C('U2', 33), (r2[0] - 0.45, C('U2', 33)[1]), r2]
    pad = C('J2', 27)
    q0 = [r1, (LANE['RD0'] - 0.25, r1[1]), (LANE['RD0'], r1[1] + 0.25), (LANE['RD0'], pad[1] - 1.27 - c),
          (LANE['RD0'] + c, pad[1] - 1.27), (pad[0] - 1.27, pad[1] - 1.27), pad]
    a = length(p0) + length(q0)
    T = a + MOD['RD0']
    seg(NET('U2', 33), F, p0, WR); seg(NET('R16', 1), F, q0, WR)
    out['RD0'] = a
    for name, pin, res, jpin in (('RD1', 34, 'R17', 25), ('RD2', 35, 'R18', 23), ('RD3', 36, 'R19', 21)):
        ps = phy_side(pin, res)
        r1 = C(res, 1)
        want = T - MOD[name] - length(ps)
        top = bisect(lambda t: length(loop(r1[0], r1[1], t, LANE[name], C('J2', jpin))), 58.0, r1[1] - 0.6, want)
        q = loop(r1[0], r1[1], top, LANE[name], C('J2', jpin))
        seg(NET('U2', pin), F, ps, WR); seg(NET(res, 1), F, q, WR)
        out[name] = length(ps) + length(q)
        print(f"  {name}: loop top y = {top:.3f}")
    # RX_CTRL: outermost loop
    r1 = C('R12', 1)
    strap = math.dist(C('U2', 38), C('R12', 2))

    def ctl(t):
        xc = 199.4
        return [r1, (r1[0], r1[1] - 0.19), (xc, r1[1] - 0.19 - (xc - r1[0]))] + loop(xc, r1[1] - 0.19 - (xc - r1[0]), t, LANE['RX_CTRL'], C('J2', 19))[1:]
    top = bisect(lambda t: length(ctl(t)), 57.0, 66.0, T - MOD['RX_CTRL'] - strap)
    seg(NET('R12', 1), F, ctl(top), WR)
    out['RX_CTRL'] = strap + length(ctl(top))
    print(f"  RX_CTRL: loop top y = {top:.3f}")
    # RX_CLK: straight down the corridor to the inner-column pad
    r2, r1 = C('R15', 2), C('R15', 1)
    pk = [C('U2', 32), (r2[0], C('U2', 32)[1])]
    pad = C('J2', 34)
    qk = [r1, (LANE['RX_CLK'] - 0.25, r1[1]), (LANE['RX_CLK'], r1[1] + 0.25), (LANE['RX_CLK'], 93.4), (XS2, 93.4 + XS2 - LANE['RX_CLK']),
          (XS2, pad[1] - (206.86 - XS2)), (206.86, pad[1]), pad]
    seg(NET('U2', 32), F, pk, WR); seg(NET('R15', 1), F, qk, WR)
    out['RX_CLK'] = length(pk) + length(qk)
    print("RX group (cape + module = total, mm):")
    for k, v in out.items():
        print(f"  {k:8s} {v:7.3f} + {MOD[k]:7.3f} = {v + MOD[k]:8.3f}")
    return out


# ---------------------------------------------------------------- RGMII TX: series R at the PHY, one via, B.Cu to the header
TXV_Y = 81.5


def snake(x_e, x_w, y0, n, pitch=0.45, cc=0.15):
    """n rows running east-west, first row heads west from (x_e, y0); rows step south"""
    pts = [(x_e, y0)]
    y, west = y0, True
    for i in range(n):
        xb = x_w if west else x_e
        s = -1 if west else 1
        if i == n - 1:
            pts.append((xb, y))
        else:
            pts += [(xb - s * cc, y), (xb, y + cc), (xb, y + pitch - cc), (xb - s * cc, y + pitch)]
            y += pitch
            west = not west
    return pts


def tx():
    out = {}
    stub = {}
    # F.Cu: pin -> resistor -> via
    for name, pin, res in (('TD3', 25, 'R11'), ('TD2', 26, 'R10'), ('TD1', 27, 'R9'), ('TD0', 28, 'R8'), ('TX_CLK', 29, 'R14')):
        (px, py), r2, r1 = C('U2', pin), C(res, 2), C(res, 1)
        a = seg(NET('U2', pin), F, [(px, py), (r2[0] - 0.3, py), (r2[0], py + 0.3), r2], WR)
        b = seg(NET(res, 1), F, [r1, (r1[0], TXV_Y)], WR)
        via(NET(res, 1), r1[0], TXV_Y)
        stub[name] = a + b + VIA_LEN
    xv = {n: C(r, 1)[0] for n, r in (('TD3', 'R11'), ('TD2', 'R10'), ('TD1', 'R9'), ('TD0', 'R8'), ('TX_CLK', 'R14'))}
    # TX_CTRL: pin 37 -> R13 -> via north-east of it
    r13 = C('R13', 1)
    vtc = (200.15, 68.0)
    b = seg(NET('R13', 1), F, [r13, (r13[0], vtc[1] + (vtc[0] - r13[0])), vtc], WR)
    via(NET('R13', 1), *vtc)
    stub['TX_CTRL'] = LEN[NET('U2', 37)] + b + VIA_LEN

    # TD1: no meander, it sets the group length
    pad = C('J3', 31)
    p = [(xv['TD1'], TXV_Y), (203.3, TXV_Y + 203.3 - xv['TD1']), (203.3, 92.1), (202.7, 92.7), (189.0, 92.7), (186.3, 95.4),
         (186.3, pad[1] - (186.3 - pad[0])), pad]
    seg(NET('R9', 1), B, p, WR)
    out['TD1'] = stub['TD1'] + length(p)
    T = out['TD1'] + MOD['TD1']

    # TX_CLK: straight south, east of everything, through the last row gap to the outer pad
    pad = C('J2', 35)
    x = xv['TX_CLK']
    p = [(x, TXV_Y), (x, 93.9), (XS2, 93.9 + XS2 - x), (XS2, pad[1] - 1.27 - (206.83 - XS2)), (206.83, pad[1] - 1.27), (pad[0] - 1.27, pad[1] - 1.27), pad]
    seg(NET('R14', 1), B, p, WR)
    out['TX_CLK'] = stub['TX_CLK'] + length(p)

    # TD0: north out of the pocket, trombone under the RX corridor, row gap at 77.63, lane north, pad from the east
    pad = C('J2', 4)
    x = xv['TD0']
    legs = (205.4, 205.85, 206.3, 206.75)
    cc = 0.15

    def td0(yb):
        q = [(x, TXV_Y), (x, 78.7), (x + 0.3, 78.4), (legs[0] - cc, 78.4), (legs[0], 78.4 + cc),
             (legs[0], yb - cc), (legs[0] + cc, yb), (legs[1] - cc, yb), (legs[1], yb - cc),
             (legs[1], 78.85 + cc), (legs[1] + cc, 78.85), (legs[2] - cc, 78.85), (legs[2], 78.85 + cc),
             (legs[2], yb - cc), (legs[2] + cc, yb), (legs[3] - cc, yb), (legs[3], yb - cc),
             (legs[3], 77.93), (legs[3] + 0.3, 77.63), (GAP_X - 0.3, 77.63), (GAP_X, 77.33), (GAP_X, pad[1] + 1.27), pad]
        return q
    yb = bisect(lambda v: length(td0(v)), 79.6, 97.0, T - MOD['TD0'] - stub['TD0'])
    seg(NET('R8', 1), B, td0(yb), WR)
    out['TD0'] = stub['TD0'] + length(td0(yb))
    print(f"  TD0 trombone bottom y = {yb:.3f}")

    # TD2: west, rows 84.9.., out north-west through the row gap at 82.71, lane north to the outer pad
    pad = C('J3', 10)
    x = xv['TD2']
    n2, y2 = 5, 84.9

    def td2(xw):
        s = snake(199.2, xw, y2, n2)
        xe, ye = s[-1]
        gy = 82.71
        return ([(x, TXV_Y), (x, 81.0), (x - 0.3, 80.7), (199.8, 80.7), (199.5, 81.0), (199.5, y2 - 0.3)] + s
                + [(186.31 + (ye - gy), ye), (186.31, gy), (184.3, gy), (183.86, gy - 0.44), (183.86, pad[1] + 1.27), pad])
    xw = bisect(lambda v: length(td2(v)), 198.5, 190.3, T - MOD['TD2'] - stub['TD2'])
    seg(NET('R10', 1), B, td2(xw), WR)
    out['TD2'] = stub['TD2'] + length(td2(xw))
    print(f"  TD2 rows: {n2} from x=199.2 to {xw:.3f}")

    # TD3: west below TD2, rows 87.15.., then north along the header to the inner pad
    pad = C('J3', 19)
    x = xv['TD3']
    n3, y3 = 7, 87.15

    def td3(xw):
        s = snake(199.65, xw, y3, n3)
        xe, ye = s[-1]
        return ([(x, TXV_Y), (200.25, TXV_Y), (199.95, TXV_Y + 0.3), (199.95, y3 - 0.3)] + s
                + [(186.9, ye), (186.6, ye - 0.3), (186.6, pad[1] + 0.77), (185.83, pad[1]), pad])
    xw = bisect(lambda v: length(td3(v)), 198.9, 187.4, T - MOD['TD3'] - stub['TD3'])
    seg(NET('R11', 1), B, td3(xw), WR)
    out['TD3'] = stub['TD3'] + length(td3(xw))
    print(f"  TD3 rows: {n3} from x=199.65 to {xw:.3f}")

    # TX_CTRL: north, a diagonal of tuned length, then east into the pad
    pad = C('J2', 2)

    def tctl(d):
        return [vtc, (vtc[0], pad[1] + d), (vtc[0] + d, pad[1]), pad]
    d = bisect(lambda v: length(tctl(v)), 0.2, vtc[1] - pad[1], T - MOD['TX_CTRL'] - stub['TX_CTRL'])
    seg(NET('R13', 1), B, tctl(d), WR)
    out['TX_CTRL'] = stub['TX_CTRL'] + length(tctl(d))
    print("TX group (cape incl. via + module = total, mm):")
    for k, v in out.items():
        print(f"  {k:8s} {v:7.3f} + {MOD[k]:7.3f} = {v + MOD[k]:8.3f}")
    return out


# ---------------------------------------------------------------- slow signals and trunks
def slow():
    # INT / RESET on B.Cu to the east inner column
    n = NET('U2', 44); pad = C('J2', 6)
    seg(n, B, [(195.95, 72.5), (195.95, 68.75), (196.1, 68.6), (pad[0] - 2.4, 68.6), pad], WR)
    n = NET('U2', 43); pad = C('J2', 8)
    seg(n, B, [(196.45, 70.2), (196.45, 69.3), (196.75, 69.0), (pad[0] - 0.26, 69.0), pad], WR)
    # MDC / MDIO on B.Cu to the north-west pads, pull-ups on F.Cu at the pads
    n = NET('U2', 16); pad = C('J3', 1)
    seg(n, B, [(C('U2', 16)[0], 79.6), (189.5, 79.6), (189.2, 79.3), (189.2, pad[1] + 0.6), (188.6, pad[1]), pad], WS)
    seg(n, F, [pad, C('R20', 1)], WS)
    n = NET('U2', 17); pad = C('J3', 3)
    seg(n, B, [(196.15, 79.75), (195.75, 80.15), (189.05, 80.15), (188.75, 79.85), (188.75, pad[1] + 0.6), (188.15, pad[1]), pad], WS)
    seg(n, F, [pad, C('R21', 1)], WS)
    # LEDs: F.Cu north of the MDI pairs, then down the strip between the west header and pair 0
    n = NET('R23', 2); a = C('R23', 2); j = C('J1', 11)
    seg(n, F, [a, (193.1, a[1]), (192.8, a[1] + 0.3), (192.8, 71.45), (192.4, 71.85), (186.88, 71.85), (186.58, 72.15),
               (186.58, 106.7), (188.83, j[1]), j], WR)
    n = NET('R27', 2); a = C('R27', 2); j = C('J1', 14)
    seg(n, F, [a, (a[0], 69.05), (a[0] - 0.3, 68.75), (192.7, 68.75), (192.4, 69.05), (192.4, 71.15), (192.1, 71.45),
               (186.58, 71.45), (186.28, 71.75), (186.28, 105.3), (186.0, 105.58), (186.0, 105.9)], WR)
    via(n, 186.0, 105.9)
    seg(n, B, [(186.0, 105.9), (187.3, 107.2), (j[0] - 1.75, 107.2), j], WR)
    # CT
    a, j = C('C4', 2), C('J1', 1)
    seg(NET('C4', 2), F, [a, (j[0], a[1] + (j[0] - a[0])), j], WP)
    # chassis: R29 / C36 to the shield pin and pin 10
    n = NET('C36', 2); a, b, s2, p10 = C('R29', 2), C('C36', 2), C('J1', 'S2'), C('J1', 10)
    seg(n, F, [a, (a[0], b[1]), (b[0], b[1])], 0.5)
    seg(n, F, [(a[0], b[1]), (a[0], s2[1] - 0.245), s2], 0.5)
    seg(n, F, [p10, (p10[0] + 0.6, p10[1] + 0.6), (p10[0] + 0.6, s2[1] - 1.43), (p10[0] + 2.03, s2[1]), s2], 0.5)


def power():
    W = 0.3
    # 1V1 on B.Cu: trunk from the LDO cap bank, bar through the thermal-via grid, ring stubs
    n = NET('U2', 42)
    c10 = C('C10', 1)
    seg(n, F, [c10, (c10[0], 66.69), (195.36, 67.15)], W)
    via(n, 195.36, 67.15)
    seg(n, B, [(195.36, 67.15), (195.36, 75.0)], W)
    seg(n, B, [(194.035, 74.75), (194.285, 75.0), (198.835, 75.0), (199.085, 74.75)], W)
    seg(n, B, [V42, (196.56, 72.69), (196.56, 75.0)], W)
    seg(n, B, [(197.76, 75.0), (197.76, 77.275), (197.985, 77.5), (199.1, 77.5)], W)
    # 2V5 on B.Cu: via at the LDO output cap, trunk under the west pad row
    n = NET('U2', 3)
    c33 = C('C33', 1)
    seg(n, F, [c33, (c33[0], 69.95)], W)
    via(n, c33[0], 69.95)
    u5 = C('U4', 5)
    seg(n, F, [(u5[0], c33[1]), c33], W)                                           # LDO output to its capacitor
    c39 = C('C39', 1)
    seg(n, F, [(c33[0], 69.95), (c39[0], 69.95 + c39[0] - c33[0]), c39], W)
    c11, c8 = C('C11', 1), C('C8', 1)
    seg(n, F, [u5, (u5[0], 69.4), (c11[0], 69.4 + u5[0] - c11[0]), c11], W)
    seg(n, F, [c11, c8], W)
    g1, g2 = C('C11', 2), C('C39', 2)
    seg('GND', F, [g1, g2], W); seg('GND', F, [(190.3, g1[1]), (190.3, 70.2)], W); via('GND', 190.3, 70.2)
    g = C('C8', 2)
    seg('GND', F, [g, (g[0], 70.05)], W); via('GND', g[0], 70.05)
    seg(n, B, [(c33[0], 69.95), (193.0, 69.95 + 193.0 - c33[0]), (193.0, 76.25), (194.035, 76.25)], W)
    seg(n, B, [(193.0, 73.25), (194.035, 73.25)], W)
    # 3V3
    n = NET('U2', 30)
    e, w = C('J2', 14), C('J3', 23)
    # east pad -> ring via of pin 30, and on to the north cluster via (B.Cu, south of the RESET line)
    seg(n, B, [e, (200.2, e[1]), (200.2 - (e[1] - 75.65), 75.65), (199.085, 75.65)], W)
    # pins 41 and 30 joined under the package (ring via to ring via)
    seg(n, B, [V41, (198.9, V41[1]), (199.6, V41[1] + 0.7), (199.6, 75.135), (199.085, 75.65)], WP)
    # east pad -> F.Cu lane between the header columns -> along the north edge -> TP5
    tp5 = C('TP5', 1)
    seg(n, F, [e, (e[0] + 0.61, e[1]), (GAP_X, e[1] - 0.66), (GAP_X, 59.3), (GAP_X - 2.5, 56.8), (tp5[0] + 0.8, 56.8), (tp5[0], 57.6), tp5], W)
    # west pad -> F.Cu lane between the header columns -> LDO input caps
    c35 = C('C35', 1)
    seg(n, F, [w, (w[0] - 0.53, w[1]), (183.86, w[1] - 0.74), (183.86, 65.67), (184.6, 64.93), (c35[0] - 0.77, 64.93), (c35[0] - 0.5, c35[1]), c35], 0.4)
    # west pad -> B.Cu: down the lane, east below the TX rows, up to the bulk caps
    c20 = C('C20', 1)
    seg(n, B, [w, (w[0] - 0.53, w[1]), (183.86, w[1] + 0.74), (183.86, 92.2), (184.53, 92.87), (186.4, 92.87), (187.27, 92.0),
               (200.15, 92.0), (200.45, 91.7), (200.45, c20[1])], W)
    via(n, 200.45, c20[1])
    seg(n, F, [(200.45, c20[1]), c20], W)



# ---------------------------------------------------------------- automatic stage: local supply stubs and ground vias
from shapely.ops import unary_union
from shapely.geometry import box as _box, Point


OVERLAP = 0.02      # copper counts as joined only when it overlaps by this much: a grazing contact is not a connection


def _touch(p, q):
    return bool(p[1] & q[1]) and p[2].intersects(q[2])


_ITEM = {}


def _item(key, kind, layers, geom, pts, pad, tied):
    if key not in _ITEM:
        _ITEM[key] = (kind, layers, geom.buffer(-OVERLAP), (), pad, tied, geom)
    return _ITEM[key]


def comps(net):
    """connected groups of one net: list of dict(pads, geom={layer: geometry}, plane)"""
    from shapely.strtree import STRtree
    its = []       # (kind, layers, grown geometry, anchor points, pad, tied to the planes, geometry)
    for p in pads:
        if p.net == net:
            ly = set(p.layers) & {F, B}
            if ly:
                its.append(_item(('p', id(p)), 'pad', ly, p.poly, (), p, bool(p.drill)))
    for it in plan.items:
        if it['net'] == net:
            if it['kind'] == 'seg':
                its.append(_item(('i', id(it)), 'seg', {it['layers'][0]}, it['geom'], (it['a'], it['b']), None, False))
            else:
                its.append(_item(('i', id(it)), 'via', {F, B}, it['geom'], ((it['x'], it['y']),), None, True))
    n = len(its)
    par = list(range(n + 1))

    def f(a):
        while par[a] != a:
            par[a] = par[par[a]]; a = par[a]
        return a
    tree = STRtree([it[2] for it in its])
    for i in range(n):
        for j in tree.query(its[i][2]):
            j = int(j)
            if j > i and _touch(its[i][:4], its[j][:4]):
                par[f(i)] = f(j)
        if net == 'GND' and its[i][5]:
            par[f(i)] = f(n)
    out = {}
    for i, it in enumerate(its):
        c = out.setdefault(f(i), dict(pads=[], geom={F: [], B: []}, plane=False))
        if it[4] is not None:
            c['pads'].append(it[4])
        for L in it[1]:
            c['geom'][L].append(it[6])
    if net == 'GND' and f(n) in out:
        out[f(n)]['plane'] = True
    return list(out.values())


def open_nets():
    """nets whose pads are not all joined by copper the way KiCad will see it"""
    out = {}
    for net in sorted({p.net for p in pads if p.net and p.net != '<NPTH>' and not p.net.startswith('unconnected')}):
        cs = [c for c in comps(net) if c['pads']]
        if len(cs) > 1:
            out[net] = [[f"{p.ref}.{p.num}" for p in c['pads']] for c in cs]
    return out


WORLD = None
FAILED = []


def _commit(net, res, w, tag):
    runs, vias = res
    n0 = len(plan.items)
    for L, pts in runs:
        plan.seg(net, L, pts, w, tag)
    for v in vias:
        plan.via(net, v[0], v[1], tag=tag + ' via')
        NV[net] = NV.get(net, 0) + 1
    WORLD.add_plan(plan, n0)


def link(net, pad, target, widths=(0.3, 0.25, 0.2), spans=(1.5, 3.0, 5.0), via_goal=False, allow_via=True, keepout=None, tag='auto'):
    """route from a pad to the target copper ({layer: geometry}); with via_goal a ground via also ends the route"""
    cx, cy = pad.center
    tg = unary_union([g for L in (F, B) for g in ([target[L]] if target.get(L) is not None else [])]) if target else None
    for m in spans:
        if tg is not None and not tg.is_empty and not via_goal:
            from shapely.ops import nearest_points
            q = nearest_points(pad.poly, tg)[1]
            win = (min(cx, q.x) - m, min(cy, q.y) - m, max(cx, q.x) + m, max(cy, q.y) + m)
        else:
            win = (cx - m, cy - m, cx + m, cy + m)
        for w in widths:
            try:
                res = route(WORLD, net, pad.center, F, w, win, start_geom=pad.poly, target=target, via_goal=via_goal,
                            allow_via=allow_via, keepout=keepout)
            except ValueError:
                res = None
            if res is not None and (res[0] or res[1]):
                _commit(net, res, w, tag)
                return w
    FAILED.append(f"{net} {pad.ref}.{pad.num}")
    return None


def join(net, anchor, order=None, **kw):
    """connect every group of a supply net to the group that holds the anchor pad, nearest first"""
    skip = set()
    while True:
        cs = comps(net)
        main = [c for c in cs if any((p.ref, p.num) == anchor for p in c['pads'])][0]
        tgt = {L: (unary_union(main['geom'][L]) if main['geom'][L] else None) for L in (F, B)}
        allg = unary_union([g for L in (F, B) for g in main['geom'][L]])
        rest = [c for c in cs if c is not main and c['pads'] and not all((p.ref, p.num) in skip for p in c['pads'])]
        rest = [c for c in rest if not all(p.ref == 'U1' for p in c['pads'])]
        if not rest:
            return
        if order:
            rank = lambda c: min((order.index(p.ref) if p.ref in order else 999) for p in c['pads'])
            best = min(rest, key=lambda c: (rank(c), min(p.poly.distance(allg) for p in c['pads'])))
        else:
            best = min(rest, key=lambda c: min(p.poly.distance(allg) for p in c['pads']))
        pad = min((p for p in best['pads'] if p.layers != [B]), key=lambda p: p.poly.distance(allg))
        if link(net, pad, tgt, tag=f'auto {pad.ref}.{pad.num}', **kw) is None:
            skip.update((p.ref, p.num) for p in best['pads'])


def ground(order=None, keepout=None):
    """every ground pad that is not yet on the planes gets a short track to a via (or to copper that already has one)"""
    done = set()
    while True:
        cs = comps('GND')
        main = [c for c in cs if c['plane']][0]
        tgt = {L: (unary_union(main['geom'][L]) if main['geom'][L] else None) for L in (F, B)}
        rest = [c for c in cs if not c['plane'] and c['pads'] and not all((p.ref, p.num) in done for p in c['pads'])]
        if not rest:
            return
        if order:
            rest.sort(key=lambda c: min((order.index(p.ref) if p.ref in order else 999) for p in c['pads']))
        c = rest[0]
        pad = c['pads'][0]
        link('GND', pad, tgt, widths=(0.3, 0.25, 0.2), spans=(1.2, 2.0, 3.5), via_goal=True, keepout=keepout, tag=f'gnd {pad.ref}.{pad.num}')
        done.update((p.ref, p.num) for p in c['pads'])


def hand_power():
    """supply links that are easier to state than to search for"""
    n = NET('U2', 30)
    W = 0.3
    # bulk capacitors: two facing columns, 3V3 on the outer pads, ground bar between them
    a, b = C('C22', 1), C('C20', 1)
    seg(n, F, [a, b], W)
    a2, b2 = C('C24', 1), C('C37', 1)
    seg(n, F, [a2, b2], W)
    seg(n, F, [b, (b[0], 86.2), (b[0] + 0.3, 86.5), (b2[0] - 0.3, 86.5), (b2[0], 86.2), b2], W)
    for r1, r2 in (('C22', 'C24'), ('C12', 'C16'), ('C20', 'C37')):
        seg('GND', F, [C(r1, 2), C(r2, 2)], W)
    xm = (C('C22', 2)[0] + C('C24', 2)[0]) / 2
    seg('GND', F, [(xm, 82.5), (xm, a[1]), (xm, C('C12', 2)[1]), (xm, b[1]), (xm, 85.85)], W)     # a node at every crossing
    via('GND', xm, 82.5); via('GND', xm, 85.85)
    # pin 19 / C2: between C2 and the crystal load capacitor, down past the TX vias to the bulk capacitors
    c2 = C('C2', 1)
    seg(n, F, [c2, (c2[0], 80.375), (c2[0] + 0.3, 80.675), (199.6, 80.675), (199.9, 80.975), (199.9, 82.1), (200.2, 82.4),
               (a[0] - 0.3, 82.4), (a[0], 82.7), a], 0.25)
    # 1V1: LDO output down the east side of the regulator to the capacitor bank, north bus to the other three
    n1 = NET('U3', 5)
    o = C('U3', 5); XT = 198.045
    seg(n1, F, [o, (XT, o[1]), (XT, 64.275), (197.72, 64.6), (193.92, 64.6), C('C3', 1)], W)
    for r in ('C10', 'C38'):
        seg(n1, F, [(C(r, 1)[0], 64.6), C(r, 1)], W)
    c26, c31 = C('C26', 1), C('C31', 1)
    seg(n1, F, [(XT, c26[1]), c26], W)
    seg(n1, F, [(XT, o[1]), (XT + o[1] - c31[1], c31[1]), c31], W)
    seg(n1, F, [o, (o[0], 60.85)], W)
    c17, c27, c13 = C('C17', 1), C('C27', 1), C('C13', 1)
    seg(n1, F, [c13, (c13[0], 60.85), (c17[0] + 0.45, 60.85), (c17[0], 60.4), c17], W)
    seg(n1, F, [(c27[0], 60.85), c27, (c27[0], 59.3), (196.3, 59.3 - (196.3 - c27[0])), C('TP8', 1)], W)
    # ground vias of the three capacitors that sit between the differential pairs: centred between the pairs
    for r in ('C1', 'C7', 'C5'):
        g = C(r, 2)
        seg('GND', F, [g, (190.42, g[1])], W); via('GND', 190.42, g[1])
    seg(n, F, [C('C34', 1), C('C30', 1)], W)                       # the two LDO input capacitors
    # shield tabs joined on the back
    s1, s2 = C('J1', 'S1'), C('J1', 'S2')
    seg(NET('J1', 'S1'), B, [s1, s2], 0.5)


def auto_stage():
    global WORLD
    from router import World
    WORLD = World(pads, [])
    WORLD.add_plan(plan)
    join('/VDD_1V1', ('U3', '5'))
    join('/VDD_2V5', ('U4', '5'), order=['C40', 'C15', 'C19', 'TP1', 'TP6'])
    join('/VDD_3V3', ('C35', '1'), order=['U4', 'C32', 'TP7', 'R21', 'R20', 'C30', 'C34', 'U3'])
    # ground vias stay clear of the differential pairs and of the RGMII tracks
    crit = [i['geom'].buffer(0.225 + (0.35 if 'MDI' in i['net'] else 0.25)) for i in plan.items
            if i['kind'] == 'seg' and ('MDI' in i['net'] or 'RGMII' in i['net'] or 'Net-(U2-' in i['net'])]
    ground(keepout={'via': unary_union(crit)})


from router import route

def build(auto=True):
    """run every stage; returns [(stage name, first item, end item)]"""
    stages = []
    for name, fn in (('MDI pairs', mdi), ('PHY pin escapes', phy_escapes), ('RGMII RX', rx), ('RGMII TX', tx),
                     ('MDIO, INT, RESET, LEDs, chassis', slow), ('supply trunks', power), ('supply trees', hand_power)):
        n0 = len(plan.items); fn(); stages.append((name, n0, len(plan.items)))
    if auto:
        n0 = len(plan.items); auto_stage(); stages.append(('local supply stubs and ground vias', n0, len(plan.items)))
    return stages


if __name__ == '__main__':
    stages = build(auto='--hand' not in sys.argv)
    errs = plan.check(pads, verbose=False)
    for e in errs[:60]:
        print(' ', e)
    print(len(errs), 'issues /', len(plan.items), 'items;', sum(1 for i in plan.items if i['kind'] == 'via'), 'vias')
    print('auto-route failures:', FAILED)
    isl = open_nets()
    print(len(isl), 'nets still open:')
    for net, cs in sorted(isl.items()):
        print(f"  {net}: " + ' | '.join(','.join(c) for c in sorted(cs, key=len)[:-1] if not all(x.startswith('U1.') for x in c))[:600] + f"  (+ main group of {max(len(c) for c in cs)})")
    from view import view
    out = os.environ.get('OUT', '/tmp/revc_route')
    view(out + '_all', (178.5, 54.5, 214.7, 110.8), pads, plan, scale=28)
    view(out + '_n', (185.5, 55.5, 211.5, 80.5), pads, plan, scale=62)
    view(out + '_s', (185.5, 78.0, 211.5, 110.5), pads, plan, scale=50)
    view(out + '_nw', (185.5, 56.0, 200.5, 72.0), pads, plan, scale=100)
    if '--json' in sys.argv:
        import json
        json.dump(dict(stages=stages,
                       items=[dict(kind=i['kind'], net=i['net'], layer=i['layers'][0], w=i.get('w'), a=i.get('a'), b=i.get('b'),
                                   x=i.get('x'), y=i.get('y'), d=i.get('d'), drill=i.get('drill')) for i in plan.items]),
                  open(out + '.json', 'w'))
        print('plan written to', out + '.json')
        for st in stages:
            print('  stage', st)
