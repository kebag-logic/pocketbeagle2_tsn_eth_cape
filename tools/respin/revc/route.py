"""Rev C routing plan, PHY above the jack (rot 90): hand-specified copper for the critical nets.
Read-only: builds a Plan from the saved board, checks it and draws it. Nothing is written to KiCad here."""
import sys, os, math
HERE = os.path.dirname(os.path.abspath(__file__))
for _p in (HERE, os.path.join(HERE, '..'), os.path.join(HERE, '..', 'topside')):
    if _p not in sys.path:
        sys.path.insert(0, _p)
from model import load, Plan, length

F, B = 'F.Cu', 'B.Cu'
MIL = 0.0254
# PocketBeagle 2 module-side lengths in mils, confirmed by the owner on 2026-12-17 (same table as
# documentation/handover_revb_respin.md; LENGTH_OFFICIAL.ods holds other numbers and is not used).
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
VOID_Y = 93.64                # no plane south of this line under the jack (zones.py)
MD1_VIA = ((195.16, 92.75), (195.96, 92.75))


def mdi():
    """PHY pins 1-11 face the jack. Pairs 0, 2, 3 stay on F.Cu; pair 1 (jack pins 4 / 7 straddle pair 2) takes one
    via per leg and crosses under pair 2 on B.Cu. The leg that ends on the near pin row hooks back into its pin,
    hook depth solved so that P and N are the same length."""
    PY = C('U2', 1)[1]
    c = 0.25

    def neck(pin, x):
        px = C('U2', pin)[0]
        return [(px, PY), (px, PY + 0.5725), (x, PY + 0.5725 + abs(px - x))]

    out = {}
    # pair 0 (west) and pair 3 (east): diagonal to the jack channel, P straight to the far-row pin, N hooks
    for k, pp, pn, xc, yd, xch, jp, jn in ((0, 1, 2, 194.06, 90.1, 192.282, 2, 3), (3, 10, 11, 198.56, 92.1, 199.902, 8, 9)):
        netp, netn = NET('U2', pp), NET('U2', pn)
        (xp, yp), (xn, yn) = C('J1', jp), C('J1', jn)

        def legs(ys):
            ctr = [(xc, PY + 0.66), (xc, yd), (xch, yd + abs(xch - xc)), (xch, ys)]
            P = neck(pp, xc - HP) + offset(ctr, -HP)[1:] + [(xp, yp)]
            N = neck(pn, xc + HP) + offset(ctr, +HP)[1:]
            x = N[-1][0]
            N += [(x + c, ys + c), (xn - c, ys + c), (xn, ys), (xn, yn)]
            return P, N
        ys = bisect(lambda v: length(legs(v)[0]) - length(legs(v)[1]), 95.5, 96.4, 0.0)
        P, N = legs(ys)
        seg(netp, F, P, WM); seg(netn, F, N, WM)
        out[k] = ys
    # pair 2: straight down between C7 and C5, N to the far-row pin 6, P hooks into pin 5
    netp, netn = NET('U2', 7), NET('U2', 8)
    (xp, yp), (xn, yn) = C('J1', 5), C('J1', 6)
    xc, xch, yj = 197.06, 197.032, 92.3

    def legs2(ys):
        d = xc - xch
        ctr = [(xc, PY + 0.66), (xc, yj), (xch, yj + d), (xch, ys)]
        P = neck(7, xc - HP) + offset(ctr, -HP)[1:]
        N = neck(8, xc + HP) + offset(ctr, +HP)[1:] + [(xn, yn)]
        x = P[-1][0]
        P += [(x - c, ys + c), (xp + c, ys + c), (xp, ys), (xp, yp)]
        return P, N
    ys = bisect(lambda v: length(legs2(v)[0]) - length(legs2(v)[1]), 95.4, 96.4, 0.0)
    P, N = legs2(ys)
    seg(netp, F, P, WM); seg(netn, F, N, WM)
    out[2] = ys
    # pair 1: F.Cu between C1 and C7, via pair south of their ground vias, B.Cu through the gap between pins 5 and 7
    netp, netn = NET('U2', 4), NET('U2', 5)
    vp, vn = MD1_VIA
    xc = 195.56
    P = neck(4, xc - HP) + [(xc - HP, 92.3), (vp[0], 92.3 + (xc - HP - vp[0])), vp]
    N = neck(5, xc + HP) + [(xc + HP, 92.3), (vn[0], 92.3 + (vn[0] - xc - HP)), vn]
    seg(netp, F, P, WM); seg(netn, F, N, WM)
    via(netp, *vp); via(netn, *vn)
    bc = [(196.1, 93.035), (196.6, 93.035), (197.197, 93.632), (197.197, 95.95)]
    (xp, yp), (xn, yn) = C('J1', 4), C('J1', 7)

    def legs1(xe):
        Pb = [vp, (vp[0] + 0.57, 93.32), (vn[0] + 0.22, 93.32), (vn[0] + 0.34, 93.2)] + offset(bc, -HP)[1:]
        Nb = [vn, (vn[0] + 0.12, 92.87)] + offset(bc, +HP)
        x, y = Pb[-1]
        Pb += [(x, 96.18), (x - 0.25, 96.43), (xp + 1.27, 96.43), (xp, yp)]
        x, y = Nb[-1]
        # N wraps round the east side of pin 7: makes up for the longer P run to pin 4
        Nb += [(x, 96.1), (x + 0.33, 96.43), (xe - 0.4, 96.43), (xe, 96.03), (xe, yn + 0.39), (xe - 0.39, yn), (xn, yn)]
        return Pb, Nb
    f0 = length(P) - length(N)
    xe = bisect(lambda v: f0 + length(legs1(v)[0]) - length(legs1(v)[1]), 199.0, 199.6, 0.0)
    Pb, Nb = legs1(xe)
    seg(netp, B, Pb, WM); seg(netn, B, Nb, WM)
    for k, pp, pn in ((0, 1, 2), (1, 4, 5), (2, 7, 8), (3, 10, 11)):
        a, b = LEN[NET('U2', pp)], LEN[NET('U2', pn)]
        print(f"MDI{k}: P {a:.3f}  N {b:.3f}  skew {a - b:+.4f}")
    print('  hook depths', {k: round(v, 3) for k, v in out.items()}, ' pair 1 wrap x', round(xe, 3))


# ---------------------------------------------------------------- PHY pin escapes (F.Cu)
WR, WS, WP = 0.15, 0.2, 0.25          # RGMII, slow signals, supply-pin stubs
# vias in the ring between the pad rows and the exposed pad: supply feeds from the rails on B.Cu, RESET, MDC, MDIO
RING = {3: (194.81, 88.325), 6: (196.31, 88.325), 9: (197.81, 88.325), 19: (199.085, 85.55), 24: (199.06, 83.26),
        31: (196.2, 83.35), 30: (196.9, 83.2), 42: (194.11, 85.66),
        43: (194.0, 86.3), 16: (199.085, 87.25), 17: (199.085, 86.55)}
RX_PIN = (('RX_CLK', 32, 'R15'), ('RD0', 33, 'R16'), ('RD1', 34, 'R17'), ('RD2', 35, 'R18'), ('RD3', 36, 'R19'))
TX_PIN = (('TX_CLK', 29, 'R14'), ('TD0', 28, 'R8'), ('TD1', 27, 'R9'), ('TD2', 26, 'R10'), ('TD3', 25, 'R11'))
STUB = {}                             # pin-side copper of every RGMII line (mm), filled by phy_escapes


def phy_escapes():
    U = lambda n: C('U2', n)
    net = lambda n: NET('U2', n)
    # south: supply pins 3 / 6 / 9 to their 100n and to the ring
    for pin, cap in ((3, 'C1'), (6, 'C7'), (9, 'C5')):
        seg(net(pin), F, [U(pin), C(cap, 1)], WP)
        seg(net(pin), F, [U(pin), RING[pin]], WP); via(net(pin), *RING[pin])
    # north: pins 31 / 30 to C10 / C6, ring vias staggered
    for pin, cap, s in ((31, 'C10', -1), (30, 'C6', 1)):
        (px, py), (cx, cy) = U(pin), C(cap, 1)
        seg(net(pin), F, [(px, py), (px, cy + 0.36 + abs(cx - px)), (cx, cy + 0.36), (cx, cy)], WP)
        vx, vy = RING[pin]
        seg(net(pin), F, [(px, py), (px, vy - abs(vx - px)), (vx, vy)], WP); via(net(pin), vx, vy)
    # west: pins 41 / 42 to C9 / C13, ring vias staggered
    (px, py), (cx, cy) = U(41), C('C9', 1)
    seg(net(41), F, [(px, py), (cx + 0.22 + (py - cy), py), (cx + 0.22, cy), (cx, cy)], WP)
    (px, py), (cx, cy) = U(42), C('C13', 1)
    seg(net(42), F, [(px, py), (cx + 0.37 + (cy - py), py), (cx + 0.37, cy), (cx, cy)], WP)
    for pin in (42,):                                 # pin 41 is fed through C9 from the west supply, no ring via
        (px, py), (vx, vy) = U(pin), RING[pin]
        seg(net(pin), F, [(px, py), (vx - abs(vy - py), py), (vx, vy)], WP); via(net(pin), vx, vy)
    # east: pin 24 to C3 + C23, pin 19 to C2 + C12
    for pin, c100, c1u in ((24, 'C3', 'C23'), (19, 'C2', 'C12')):
        seg(net(pin), F, [U(pin), C(c100, 1)], WP)
        seg(net(pin), F, [C(c100, 1), C(c1u, 1)], WP)
        seg('GND', F, [C(c100, 2), C(c1u, 2)], WP)
    (px, py), (vx, vy) = U(24), RING[24]
    seg(net(24), F, [(px, py), (vx + 0.29 + (vy - py), py), (vx + 0.29, vy), (vx, vy)], WS); via(net(24), vx, vy)
    seg(net(19), F, [U(19), RING[19]], WP); via(net(19), *RING[19])
    # RESET, MDC, MDIO drop into the ring
    (px, py), (vx, vy) = U(43), RING[43]
    seg(net(43), F, [(px, py), (vx - (vy - py), py), (vx, vy)], WR); via(net(43), vx, vy)
    (px, py), (vx, vy) = U(44), (193.98, 86.95)
    seg(net(44), F, [(px, py), (vx - (vy - py), py), (vx, vy)], WR); via(net(44), vx, vy)
    (px, py), (vx, vy) = U(16), RING[16]
    seg(net(16), F, [(px, py), (vx + 0.165 + (vy - py), py), (vx + 0.165, vy), (vx, vy)], WS); via(net(16), vx, vy)
    seg(net(17), F, [U(17), RING[17]], WS); via(net(17), *RING[17])
    # RBIAS: 1.5 mm to R22, east of pair 3
    (px, py), r = U(12), C('R22', 1)
    seg(net(12), F, [(px, py), (px, r[1] - (r[0] - px)), r], WS)
    # crystal: XI straight across, XO under the crystal body between its pads
    x1, x3 = C('X1', 1), C('X1', 3)
    (px, py) = U(15)
    seg(net(15), F, [(px, py), (x1[0] - 1.1 - (py - x1[1]), py), (x1[0] - 1.1, x1[1]), x1], WS)
    c14 = C('C14', 1)
    seg(net(15), F, [x1, (c14[0], x1[1] - (c14[0] - x1[0])), c14], WS)
    (px, py) = U(14)
    ym = C('X1', 1)[1] / 2 + C('X1', 2)[1] / 2
    seg(net(14), F, [(px, py), (200.9, py), (200.9 + (ym - py), ym), (x3[0] - (x3[1] - 0.3 - ym), ym), (x3[0], x3[1] - 0.3), x3], WS)
    c18 = C('C18', 1)
    seg(net(14), F, [x3, (x3[0], c18[1] - (x3[0] - c18[0])), c18], WS)
    # west column: TX_CTRL, INT, LED_2, LED_0 to their resistors; RX_CTRL through the gap to R12 and the straps
    for pin, res, n, w in ((37, 'R13', 2, WR), (45, 'R27', 1, WR), (47, 'R23', 1, WR)):
        (px, py), (rx_, ry) = U(pin), C(res, n)
        d = abs(ry - py)
        a = seg(net(pin), F, [(px, py), (rx_ + 0.24 + d, py), (rx_ + 0.24, ry), (rx_, ry)], w)
        if pin == 37:
            STUB['TX_CTRL'] = a
    (px, py), r = U(38), C('R12', 2)
    STUB['RX_CTRL'] = seg(net(38), F, [(px, py), (r[0] + 0.35, py), (r[0], py - 0.35), r], WR)
    seg(net(38), F, [(r[0] + 0.35, py), C('R30', 1), C('R7', 2)], WS)          # strap divider, 1.6 mm branch
    # RGMII fans: straight out of the pad, 45 degrees to the resistor's column, into its pad 2
    for name, pin, res in RX_PIN + TX_PIN:
        (px, py), (rx_, ry) = U(pin), C(res, 2)
        STUB[name] = seg(net(pin), F, [(px, py), (px, 81.8), (rx_, 81.8 - abs(rx_ - px)), (rx_, ry)], WR)


# ---------------------------------------------------------------- RGMII: lengths as on the produced rev B board
# rev B, measured on the board file (cape copper + 1.02 mm resistor + 1.6 mm per via + module length):
T_RX_B, T_TX_B = 85.784, 100.691      # every data / control line of the group
CLK_RX_B, CLK_TX_B = 14.09, 15.40     # the clock is longer than its group by this much
RES = 1.02
RX_RES = dict(RX_CLK='R15', RD0='R16', RD1='R17', RD2='R18', RD3='R19', RX_CTRL='R12')
RX_PAD = dict(RX_CLK=34, RD0=27, RD1=25, RD2=23, RD3=21, RX_CTRL=19)
RX_LANE = dict(RX_CTRL=206.88, RD3=206.3, RD2=205.7, RD1=205.1, RD0=204.5, RX_CLK=203.9)
# the lanes close up eastwards once RX_CTRL and RD3 have left: (start y, new lane x)
RX_JOG = dict(RX_CTRL=[], RD3=[(83.2, 206.88)], RD2=[(83.25, 206.4), (85.7, 206.88)], RD1=[(83.3, 205.9), (85.84, 206.4)],
              RD0=[(83.35, 205.4), (85.98, 205.9)], RX_CLK=[(83.4, 204.9), (86.12, 205.4)])
RX_DIAG = dict(RX_CTRL=263.55, RD3=264.4, RD2=265.25, RD1=266.1)     # x + y of each diagonal
RX_TOP_MAX = 74.9                     # the innermost loop clears the TX vias
RXLEN = {}


def rx_path(name, top):
    """header-side copper of one RX line: north from the resistor, east over the TX fan, down the east lane, out
    through the gap north of its header pin. The loop top sets the length."""
    x0, y0 = C(RX_RES[name], 1)
    x = RX_LANE[name]
    inner = name in ('RX_CLK', 'RD0')         # the two lines that must be short cut their corners
    # the outer loops turn on parallel diagonals that pass south-east of the 2V5 LDO capacitors
    ch1 = max(3.0 if inner else 0.3, RX_DIAG.get(name, 0) - x0 - top)
    ch2 = 3.2 if inner else 0.3
    pts = [(x0, y0), (x0, top + ch1), (x0 + ch1, top), (x - ch2, top), (x, top + ch2)]
    for ys, xb in RX_JOG[name]:
        pts += [(x, ys), (xb, ys + xb - x)]
        x = xb
    px, py = C('J2', RX_PAD[name])
    c = 0.3
    if name == 'RX_CLK':                      # inner-column pin, reached from the lane between the columns
        g = 95.41
        pts += [(x, g - c), (x + c, g), (209.26 - c, g), (209.26, g + c), (209.26, py - 1.27), (px, py)]
    else:
        g = py - 1.27
        pts += [(x, g - c), (x + c, g), (px - 1.27, g), (px, py)]
    return pts


def rx():
    order = ('RX_CLK', 'RD0', 'RD1', 'RD2', 'RD3', 'RX_CTRL')
    nat = {n: STUB[n] + RES + length(rx_path(n, RX_TOP_MAX - 0.45 * k)) for k, n in enumerate(order)}
    # group length: rev B's, or longer by the same amount on every line if a line cannot be that short here
    d = max(0.0, max(nat[n] + MOD[n] - T_RX_B for n in order[1:]), nat['RX_CLK'] + MOD['RX_CLK'] - T_RX_B - CLK_RX_B)
    T = T_RX_B + d
    lim = RX_TOP_MAX
    for n in order:
        want = T + (CLK_RX_B if n == 'RX_CLK' else 0.0) - MOD[n] - STUB[n] - RES
        top = bisect(lambda t: length(rx_path(n, t)), 62.0, lim, want)
        assert top <= lim + 1e-3, (n, top, lim)
        q = rx_path(n, top)
        seg(NET(RX_RES[n], 1), F, q, WR)
        RXLEN[n] = STUB[n] + RES + length(q)
        print(f"  {n:8s} loop top {top:7.3f}  cape {RXLEN[n]:7.3f} + module {MOD[n]:6.3f} = {RXLEN[n] + MOD[n]:8.3f}")
        lim = top - 0.45
    print(f"RX group {T:.3f} mm (rev B {T_RX_B}, {d:+.3f}); RX_CLK {RXLEN['RX_CLK'] + MOD['RX_CLK'] - T:+.3f} (rev B +{CLK_RX_B})")


TOT = {}


def cham(pts, c):
    """cut the 90 degree corners of a rectilinear polyline by c"""
    out = [pts[0]]
    for a, b, d in zip(pts, pts[1:], pts[2:]):
        la, lb = math.dist(a, b), math.dist(b, d)
        if la > 1e-6 and lb > 1e-6 and abs((b[0] - a[0]) * (d[0] - b[0]) + (b[1] - a[1]) * (d[1] - b[1])) < 1e-9:
            k = min(c, la / 2, lb / 2)
            out += [(b[0] + (a[0] - b[0]) * k / la, b[1] + (a[1] - b[1]) * k / la), (b[0] + (d[0] - b[0]) * k / lb, b[1] + (d[1] - b[1]) * k / lb)]
        else:
            out.append(b)
    return out + [pts[-1]]


def serp(p0, p1, depth, n, side=1, c=0.15):
    """serpentine from p0 to p1 (same x or same y): n dips of the given depth towards +side, legs evenly spaced"""
    (xa, ya), (xb, yb) = p0, p1
    horiz = abs(ya - yb) < 1e-9
    out = [p0]
    for j in range(n):
        for t, d in (((2 * j + 0.5) / (2 * n), (0, 1)), ((2 * j + 1.5) / (2 * n), (1, 0))):
            x, y = xa + (xb - xa) * t, ya + (yb - ya) * t
            out += [(x, y + side * depth * k) if horiz else (x + side * depth * k, y) for k in d]
    return cham(out + [p1], c)


VY = 77.33                            # row of the TX data vias, north of the TX resistors


def tx():
    """TX_CTRL sets the group length: longest on the module and its header pin is in the far corner. It dips under the RX
    loops once and runs outside them on the front. TD1-TD3 go west, TD0 east, all on the back with one via each."""
    def done(n, net, nv):
        TOT[n] = STUB[n] + RES + LEN[net] + nv * VIA_LEN + MOD[n]
        return TOT[n]
    net = NET('R13', 1)
    (x0, y0), (xh, yh) = C('R13', 1), C('J2', 2)
    v1, v2, yc = (190.86, 80.2), (193.3, 69.3), 66.2
    seg(net, F, [(x0, y0), (x0, v1[1] + x0 - v1[0]), v1], WR); via(net, *v1)
    seg(net, B, [v1, (v1[0], v2[1] + v2[0] - v1[0]), v2], WR); via(net, *v2)
    seg(net, F, [v2, (v2[0], 68.0), (v2[0] + 68.0 - yc, yc), (xh - (yc - yh), yc), (xh, yh)], WR)
    T = done('TX_CTRL', net, 2)
    R = dict(TX_CLK='R14', TD0='R8', TD1='R9', TD2='R10', TD3='R11')
    net, (x, y) = NET('R14', 1), C('R14', 1)
    xh, yh = C('J2', 35)
    vc = (203.2, 80.6)
    seg(net, F, [(x, y), (x, 76.85), (x + 0.5, 76.35), (201.5, 76.35), (vc[0], 76.35 + vc[0] - 201.5), vc], WR); via(net, *vc)
    # small dips along the header column bring the clock to the length of its data
    def clk(d):
        return ([vc, (206.1, vc[1] + 2.9)] + serp((206.1, 84.3), (206.1, 94.5), d, 5)
                + [(206.1, 94.91), (206.6, 95.41), (208.86, 95.41), (209.26, 95.81), (209.26, yh - (xh - 209.26)), (xh, yh)])
    need = T - MOD['TX_CLK'] - STUB['TX_CLK'] - RES - LEN[net] - VIA_LEN
    seg(net, B, clk(bisect(lambda d: length(clk(d)), -1.6, -0.35, need)), WR)
    done('TX_CLK', net, 1)
    N = {n: NET(R[n], 1) for n in R}
    X = {n: C(R[n], 1)[0] for n in R}
    for n in ('TD0', 'TD1', 'TD2', 'TD3'):
        seg(N[n], F, [C(R[n], 1), (X[n], VY)], WR); via(N[n], X[n], VY)

    def put(n, path, lo, hi):
        need = T - MOD[n] - STUB[n] - RES - LEN[N[n]] - VIA_LEN
        a, b = length(path(lo)), length(path(hi))
        print(f"  {n}: back-side copper needed {need:.2f}, reachable {min(a, b):.2f}..{max(a, b):.2f}", end='')
        v = bisect(lambda q: length(path(q)), lo, hi, need) if min(a, b) <= need <= max(a, b) else (lo if abs(a - need) < abs(b - need) else hi)
        print(f'  parameter {v:.2f}')
        seg(N[n], B, path(v), WR); done(n, N[n], 1)
        return v
    # TD0: south of the other vias, then north along the east side
    xh, yh = C('J2', 4); x = X['TD0']; xc = 202.5
    put('TD0', lambda d: [(x, VY), (x, 79.4), (x + 0.5, 79.9), (xc - 0.5, 79.9), (xc, 79.4)] + serp((xc, 78.9), (xc, 64.8), d, 10)
        + [(xc, yh + 0.5), (xc + 0.5, yh), (xh, yh)], 0.35, 4.1)
    # TD1: innermost of the west lines, round the head of the TX_CTRL dip, down the west side, between the header columns to row 31
    xh1, yh1 = C('J3', 31); x1 = X['TD1']
    W1, W2, W3 = 187.8, 187.1, 186.4
    def td1(y):
        p = [(x1, VY), (x1, 75.6), (x1 - 5.4, 70.2), (x1 - 5.4, y + 0.5), (x1 - 5.9, y), (193.0, y), (W1, y + 193.0 - W1)]
        return p + [(W1, 87.29), (W1 - 0.5, 87.79), (184.26, 87.79), (183.86, 88.19), (183.86, yh1 - (xh1 - 183.86)), (xh1, yh1)]
    ya = put('TD1', td1, 63.5, 68.5)
    # TD2: next lane out, passes south of TD3's pin and comes back up between the columns to row 10
    xh2, yh2 = C('J3', 10); x2 = X['TD2']; y2 = ya - 0.65
    def td2(d):
        return ([(x2, VY), (x2, y2 + 0.9), (x2 - 0.9, y2)] + serp((199.4, y2), (189.2, y2), d, 8, side=-1)
                + [(W2 + 0.7, y2), (W2, y2 + 0.7), (W2, 84.75), (W2 - 0.5, 85.25), (184.26, 85.25), (183.86, 84.85), (183.86, yh2 + 183.86 - xh2), (xh2, yh2)])
    d = put('TD2', td2, 0.35, 5.0)
    xh3, yh3 = C('J3', 19); x3 = X['TD3']; y3 = y2 - d - 0.6
    def td3(e):
        return ([(x3, VY), (x3, y3 + 0.9), (x3 - 0.9, y3)] + serp((200.4, y3), (189.2, y3), e, 9, side=-1)
                + [(W3 + 0.7, y3), (W3, y3 + 0.7), (W3, yh3 - (W3 - xh3)), (xh3, yh3)])
    e = put('TD3', td3, 0.35, 7.0)
    # ground return via within 1 mm of every TX signal via
    for gx in (199.395, 200.345, 201.295):
        via('GND', gx, 76.8)
    for gx, gy in ((191.55, 80.75), (192.6, 69.0)):
        via('GND', gx, gy)
    g = C('C23', 2); via('GND', 202.35, 81.1); seg('GND', F, [(202.35, 81.1), (202.35, 81.85), g], 0.3) if abs(g[0] - 202.1) > 0.3 else seg('GND', F, [(202.35, 81.1), (g[0], 81.1 + 202.35 - g[0]), g], 0.3)
    print(f'  TD2 rows y {y2 - d:.1f}..{y2:.1f}, TD3 rows y {y3 - e:.1f}..{y3:.1f}')
    print('  TX totals: ' + '  '.join(f'{n} {TOT[n]:.3f} ({TOT[n] - T:+.3f})' for n in ('TD0', 'TD1', 'TD2', 'TD3', 'TX_CTRL', 'TX_CLK')))


STAGES = [('MDI pairs', mdi), ('PHY pin escapes', phy_escapes), ('RGMII RX', rx), ('RGMII TX', tx), ('supply trunks', lambda: trunks())]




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


def link(net, pad, target, widths=(0.3, 0.25, 0.2), spans=(1.5, 3.0, 5.0), via_goal=False, allow_via=True, keepout=None, tag='auto', src=None, quiet=False):
    """route from a pad to the target copper ({layer: geometry}); with via_goal a ground via also ends the route"""
    cx, cy = (src['x'], src['y']) if src else pad.center
    geo = src['geom'] if src else pad.poly
    tg = unary_union([g for L in (F, B) for g in ([target[L]] if target.get(L) is not None else [])]) if target else None
    for m in spans:
        if tg is not None and not tg.is_empty and not via_goal:
            from shapely.ops import nearest_points
            q = nearest_points(geo, tg)[1]
            win = (min(cx, q.x) - m, min(cy, q.y) - m, max(cx, q.x) + m, max(cy, q.y) + m)
        else:
            win = (cx - m, cy - m, cx + m, cy + m)
        for w in widths:
            try:
                res = route(WORLD, net, (cx, cy), B if src else F, w, win, start_geom=geo, target=target, via_goal=via_goal,
                            allow_via=allow_via, keepout=keepout)
            except ValueError:
                res = None
            if res is not None and (res[0] or res[1]):
                _commit(net, res, w, tag)
                return w
    if not quiet:
        FAILED.append(f"{net} {pad.ref}.{pad.num}")
    return None


def join(net, anchor, order=None, only=None, **kw):
    """connect every group of a supply net to the group that holds the anchor pad, nearest first"""
    skip = set()
    while True:
        cs = comps(net)
        main = [c for c in cs if any((p.ref, p.num) == anchor for p in c['pads'])][0]
        tgt = {L: (unary_union(main['geom'][L]) if main['geom'][L] else None) for L in (F, B)}
        allg = unary_union([g for L in (F, B) for g in main['geom'][L]])
        rest = [c for c in cs if c is not main and c['pads'] and not all((p.ref, p.num) in skip for p in c['pads'])]
        rest = [c for c in rest if not all(p.ref == 'U1' for p in c['pads'])]
        if only:
            rest = [c for c in rest if any((p.ref, p.num) in only for p in c['pads'])]
        if not rest:
            return
        if order:
            rank = lambda c: min((order.index(p.ref) if p.ref in order else 999) for p in c['pads'])
            best = min(rest, key=lambda c: (rank(c), min(p.poly.distance(allg) for p in c['pads'])))
        else:
            best = min(rest, key=lambda c: min(p.poly.distance(allg) for p in c['pads']))
        pad = min((p for p in best['pads'] if p.layers != [B]), key=lambda p: p.poly.distance(allg))
        gg = {L: unary_union(best['geom'][L]) for L in (F, B) if best['geom'][L]}
        vs = [i for i in plan.items if i['kind'] == 'via' and i['net'] == net and any(g.intersects(i['geom']) for g in gg.values())]
        ok = None
        for i in sorted(vs, key=lambda i: i['geom'].distance(allg)):
            ok = ok or link(net, pad, tgt, tag=f'auto {pad.ref}.{pad.num}', src=i, quiet=True, **kw)
        if not ok and link(net, pad, tgt, tag=f'auto {pad.ref}.{pad.num}', **kw) is None:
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


# chassis island with its tab to C36 and the lobes to J1.10 and R29; the empty area under the jack's signal pins
CHASSIS = [(187.5, 91.75), (189.25, 91.75), (189.25, 99.7), (201.5, 99.7), (201.5, 96.9), (203.05, 96.9), (203.05, 99.7), (205.7, 99.7),
           (205.7, 105.9), (207.1, 105.9), (207.1, 107.4), (205.7, 107.4), (205.7, 106.5), (187.5, 106.5)]
VOID = (189.25, 93.4, 203.9, 99.7)


def trunks():
    """supply links stated by hand: the 1V1 feed through the RX loops, the PHY ring, the ground vias of the MDI capacitors"""
    n1, n2 = NET('U3', 5), NET('U4', 5)
    W = 0.3
    # 1V1: regulator output to its capacitors, via south of them, back side between TD1 and TD2, over TD1 on the front, down the middle
    o = C('U3', 5); c31, c26, c38, c27 = C('C31', 1), C('C26', 1), C('C38', 1), C('C27', 1)
    X1 = 198.045
    seg(n1, F, [o, (197.8, o[1]), (197.8 + o[1] - c31[1], c31[1]), c31], W)
    seg(n1, F, [(X1, o[1]), (X1, c26[1]), c26], W)
    seg(n1, F, [(X1, 64.6), (c27[0] + 0.3, 64.6), (c27[0], 64.9), c27], W)
    seg(n1, F, [(X1, c26[1]), (X1, 64.6)], W)
    va = (199.4, 65.45)
    seg(n1, F, [c26, (c26[0] + 0.3, c26[1]), (va[0], c26[1] + 0.4), va], W); via(n1, *va)
    seg(n1, F, [(va[0], c38[1]), c38], W)
    g = (196.7, 65.4)                                       # ground via shared by C27 and C38
    seg('GND', F, [C('C27', 2), (C('C27', 2)[0] + 0.05, g[1]), g], W); seg('GND', F, [g, (C('C38', 2)[0] - 0.05, g[1]), C('C38', 2)], W); via('GND', *g)
    # over TD1 on the front, in the gap between the RD0 and RD1 loops, both vias more than 1 mm from any RGMII line
    h1, h2 = (198.9, 71.95), (195.3, 73.0)
    seg(n1, B, [va, (va[0], 70.6), (h1[0], 70.6 + va[0] - h1[0]), h1], W); via(n1, *h1)
    seg(n1, F, [h1, (h2[0] + h2[1] - h1[1], h1[1]), h2], W); via(n1, *h2)
    c21, r31, r6 = C('C21', 1), RING[31], RING[6]
    vb = (196.7, 77.3)
    seg(n1, B, [h2, (h2[0], 75.6), (vb[0], 75.6 + vb[0] - h2[0]), vb, (vb[0], 77.6), (196.56, 77.74), (196.56, 82.2), (r31[0], 82.56), r31], W); via(n1, *vb)
    seg(n1, F, [vb, (c21[0], vb[1] + vb[0] - c21[0]), c21], W)
    seg(n1, B, [r31, (196.56, r31[1] + 0.36), (196.56, r6[1] - 0.25), r6], W)
    # 2V5: pins 3 and 9 joined on the back, south of the 1V1 ring via
    a, b = RING[3], RING[9]
    seg(n2, B, [a, (a[0], 88.65), (a[0] + 0.3, 88.95), (b[0] - 0.3, 88.95), (b[0], 88.65), b], W)
    # ground vias of the capacitors between the pairs; two of them flank the pair 1 via pair
    for r in ('C1', 'C7', 'C5'):
        g = C(r, 2)
        seg('GND', F, [g, (g[0], 92.05)], W); via('GND', g[0], 92.05)
    g = C('R22', 2)
    seg('GND', F, [g, (g[0] + 0.5, g[1] + 0.5)], W); via('GND', g[0] + 0.5, g[1] + 0.5)
    # 1u of pin 30 on the ring
    n30 = NET('U2', 30); c20, r30 = C('C20', 1), RING[30]
    vd = (197.3, 77.05)
    seg(n30, F, [c20, (vd[0], c20[1] - (vd[0] - c20[0])), vd], W); via(n30, *vd)
    xd = 197.75
    seg(n30, B, [vd, (xd, vd[1] + xd - vd[0]), (xd, r30[1] - (xd - r30[0])), r30], W)
    g20 = C('C20', 2)                                       # second ground via for the four capacitors north of the PHY
    seg('GND', F, [g20, (197.1, g20[1] + 197.1 - g20[0]), (197.1, 79.56)], W); via('GND', 197.1, 79.56)
    # 3V3 from header pin J3.23 up the west edge on the front
    n3 = NET('C35', 1); j, c35, c16 = C('J3', 23), C('C35', 1), C('C16', 1)
    xl = 186.36
    seg(n3, F, [j, (j[0] + 0.76, 88.3), (xl, 88.3), (xl, 65.9), (c35[0], 65.9 - (c35[0] - xl)), c35], W)
    c22, c24, c32, r21 = C('C22', 1), C('C24', 1), C('C32', 1), C('R21', 2)
    seg(n3, F, [(xl, 88.3), (c22[0] - 0.3, 88.3), (c22[0], 88.0), c22], W); seg(n3, F, [c22, c16], W)
    seg(n3, F, [c22, (c24[0], c22[1])], W)
    seg(n1, F, [C('C13', 1), C('C17', 1)], W)
    seg(n3, F, [c35, (c35[0], 64.75), (c35[0] + 0.3, 64.45), (c32[0] - 0.3, 64.45), (c32[0], 64.75), c32], W)
    seg(n3, F, [r21, (r21[0], 64.45)], W)


VIA_KEEP = float(os.environ.get('VIA_KEEP', 0.675))       # via centre to RGMII track edge: 0.45 mm of free space


def keep(net, vk=VIA_KEEP, xt=0.4):
    """areas a slow or supply track must stay out of, per layer"""
    from shapely.geometry import Polygon
    k = {F: [], B: []}
    for i in plan.items:
        if i['net'] == net or i['kind'] != 'seg':
            continue
        m = 0.45 if 'MDI' in i['net'] and 'MDIO' not in i['net'] else xt if 'XTAL' in i['net'] else 0.15 if 'RGMII' in i['net'] else 0
        if m:
            k[i['layers'][0]].append(i['geom'].buffer(m))
    if 'CHASSIS' not in net and 'J1-CT' not in net:
        z = [Polygon(CHASSIS).buffer(0.6, join_style=2), _box(*VOID)]
        k[F] += z; k[B] += z
    if net not in ('GND', '/VDD_1V1'):                  # nothing foreign around the crystal
        k[F].append(_box(200.7, 86.6, 205.0, 92.1)); k[B].append(_box(201.1, 86.6, 205.0, 92.1))
    k = {L: unary_union(v) for L, v in k.items()}
    lanes = [i['geom'].buffer(vk) for i in plan.items if i['net'] != net and i['kind'] == 'seg' and 'RGMII' in i['net']]
    k['via'] = unary_union([k[F].buffer(0.1), k[B].buffer(0.1)] + lanes)
    return k


def wire(net, widths, spans=(1.5, 4.0, 9.0), order=None, only=None, anchor=None):
    import time
    t = time.time()
    anchor = anchor and [PM[anchor]] or [p for p in pads if p.net == net and p.ref in ('J1', 'J2', 'J3')] or [p for p in pads if p.net == net]
    # full spacing first; a line that finds no path then gets 0.25 mm between its vias and the RGMII lanes, then 0.17 mm
    step = 0
    for step, (vk, xt) in enumerate(((VIA_KEEP, 0.4), (0.475, 0.3), (0.4, 0.15))):
        n0 = len(FAILED)
        join(net, (anchor[0].ref, anchor[0].num), order=order, only=only, widths=widths, spans=spans, keepout=keep(net, vk, xt))
        if len(FAILED) == n0:
            break
        if step < 2:
            del FAILED[n0:]
    net = f'{net} (spacing step {step})' if step else net
    print(f'  {net}: {len([c for c in comps(net.split(" ")[0]) if c["pads"]])} group(s), {time.time() - t:.0f} s', flush=True)


def stitch():
    """ground of the jack's LED pins, then ground vias wherever there is free room: 0.45 mm from the RGMII lanes, 1.3 mm from
    the MDI pairs, none under the connector or near the chassis copper"""
    a, b, c = C('J1', 12), C('J1', 13), C('R29', 1)
    seg('GND', F, [a, b, (b[0] + 1.3, b[1] - 1.3), (204.3, b[1] - 1.3), (204.85, 108.2), (c[0] - (108.2 - c[1]), 108.2), c], 0.3)
    from shapely.geometry import Polygon
    from model import outline
    W = [(i['layers'], i['net'], i['geom']) for i in plan.items] + [(list(p.layers), p.net, p.poly) for p in pads]
    ban = []
    for ly, net, g in W:
        m = 1.3 if 'MDI' in net and 'MDIO' not in net else 0.45 if 'RGMII' in net or 'XTAL' in net or 'Net-(U2-' in net else 0.2
        ban.append(g.buffer(m + 0.225))
    ban += [Polygon(CHASSIS).buffer(1.2), _box(186.9, 91.0, 207.8, 111)]
    ban += [_box(*p.poly.bounds).buffer(0.3) for p in pads if p.ref in ('C1', 'C5', 'C7')]
    free = outline().buffer(-0.8).difference(unary_union(ban))
    have = [Point(i['x'], i['y']) for i in plan.items if i['kind'] == 'via' and i['net'] == 'GND'] + [Point(p.center) for p in pads if p.net == 'GND' and p.drill]
    n = 0
    x0, y0, x1, y1 = outline().bounds
    step = 0.1
    for iy in range(int((y1 - y0) / step)):
        for ix in range(int((x1 - x0) / step)):
            q = Point(x0 + ix * step, y0 + iy * step)
            if free.contains(q) and all(q.distance(h) > 2.6 for h in have):
                have.append(q); via('GND', q.x, q.y, tag='stitch'); n += 1
    print('  stitching vias:', n)
    g, q = C('C36', 1), min((i for i in plan.items if i['kind'] == 'via' and i['net'] == 'GND'), key=lambda i: math.dist((i['x'], i['y']), (C('C24', 2)[0], 88.2)))
    seg('GND', F, [(q['x'], q['y']), (q['x'], g[1])], 0.3)   # C36 shares the neighbour's ground via as a second one
    # shell copper: solid links inside the island to C36, J1.10 and R29
    ch = NET('J1', 'S1'); s1, s2, p10, c36, r29 = C('J1', 'S1'), C('J1', 'S2'), C('J1', 10), C('C36', 2), C('R29', 2)
    seg(ch, F, [c36, (c36[0], s1[1])], 0.6)
    seg(ch, F, [p10, (p10[0], s2[1] - (s2[0] - p10[0])), s2], 1.0)
    seg(ch, F, [r29, (204.85, r29[1] - (r29[0] - 204.85)), (204.85, s2[1] + 0.2)], 0.6)


def auto_stage():
    global WORLD
    from router import World
    WORLD = World(pads, [])
    WORLD.add_plan(plan)
    near = ['C9', 'C13', 'C10', 'C6', 'C3', 'C2', 'C21', 'C20', 'X1', 'C14', 'C18', 'C25', 'R7']
    ground(order=near, keepout=dict(via=keep('GND')['via']))
    wire('/VDD_3V3', (0.3, 0.25), only={('C9', '1')}, anchor=('C16', '1'))
    wire('/VDD_3V3', (0.3, 0.25, 0.2), only={('R30', '2')}, anchor=('C16', '1'))
    for n in ('/network/phy/LED_LINK_PHY_to_RJ45', '/network/phy/LED_ACT_PHY_to_RJ45', '/RESET_N_CPU_to_PHY', '/INT_PWDN_N_CPU_PHY'):
        wire(n, (0.2, 0.15))
    wire('/VDD_1V1', (0.3, 0.25))
    wire('/VDD_2V5', (0.3, 0.25, 0.2))
    wire('/VDD_3V3', (0.3, 0.25), only={('C2', '1')}, anchor=('C20', '1'))
    wire('/VDD_3V3', (0.3, 0.25), only={('J2', '14')}, anchor=('C20', '1'))
    for n in ('/MDIO_MDC_CPU_PHY', '/MDIO_DIO_CPU_PHY'):
        wire(n, (0.2, 0.15))
    wire('/VDD_3V3', (0.3, 0.25, 0.2))
    wire('Net-(J1-CT)', (0.2,))
    ground(keepout=dict(via=keep('GND')['via']))


from router import route

def build(auto=True):
    """run every stage; returns [(stage name, first item, end item)]"""
    stages = []
    for name, fn in STAGES:
        n0 = len(plan.items); fn(); stages.append((name, n0, len(plan.items)))
    if auto:
        n0 = len(plan.items); auto_stage(); stages.append(('local supply stubs and ground vias', n0, len(plan.items)))
        n0 = len(plan.items); stitch(); stages.append(('LED ground and stitching vias', n0, len(plan.items)))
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
    view(out + '_phy', (186.0, 76.0, 207.5, 94.5), pads, plan, scale=80)
    view(out + '_jack', (186.0, 88.0, 207.5, 110.5), pads, plan, scale=70)
    if '--json' in sys.argv:
        import json
        json.dump(dict(stages=stages,
                       items=[dict(kind=i['kind'], net=i['net'], layer=i['layers'][0], w=i.get('w'), a=i.get('a'), b=i.get('b'),
                                   x=i.get('x'), y=i.get('y'), d=i.get('d'), drill=i.get('drill')) for i in plan.items]),
                  open(out + '.json', 'w'))
        print('plan written to', out + '.json')
        for st in stages:
            print('  stage', st)
