"""Concept B ("Rams") enclosure for the PB2 Ethernet cape: printable parts + fit check.

Coordinates in mm, same frame as the KiCad exports made with --user-origin 196.6x82.64mm:
origin = cape centre, +Z = cape top side, -Y = RJ45 (J1) end, +Y = USB-C / LED end.

  cadenv/bin/python enclosure_b.py                 # FDM / SLA resin fits: build, check against board_full.step, export
  cadenv/bin/python enclosure_b.py --profile=sls   # Sculpteo SLS PA12 nylon fits (+-0.3 mm process)
  cadenv/bin/python enclosure_b.py --no-check      # build and export only

Outputs go to ../cad/: enclosure_b[_sls].step (assembly, use frame) and stl[_sls]/*.stl (print orientation).
"""
import math
import os
import sys
import time

from build123d import (Align, Axis, Box, Circle, Compound, Cone, Cylinder, Face, Kind, Plane, Pos, RectangleRounded, Rot,
                       Text, TextAlign, Vector, Vertex, chamfer, export_step, export_stl, extrude, fillet, import_step, offset)

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, '..', 'cad')
FONT = '/usr/share/fonts/TTF/DejaVuSans-Bold.ttf'   # bold: ~0.55 mm strokes, engraves cleanly with a 0.4 mm nozzle

# ---------------------------------------------------------------- process profiles: clearances that depend on the printer
PROFILES = {
    # FDM (PLA/PETG) and SLA resin, about +-0.2 mm
    'fdm': dict(fit=0.25, boss_gap=0.30, post_gap=0.25, rail_wall=0.2, rail_lips=True, usb=(13.2, 7.2),
                j1_side=0.30, j1_top=0.35, j1_relief=0.30, pipe_clear=0.10, btn_gap=0.25, btn_proud=0.0,
                clear_d=2.8, cbore_d=5.2, floor=-14.0, suffix=''),
    # Sculpteo SLS PA12: X/Y +-0.3 % (min +-0.3 mm), Z +-0.5 % (min +-0.3 mm), walls >= 1.5 mm.
    # Wider fits, no thin rail lips (the corner bosses locate the cape), slot top flush with the ceiling.
    'sls': dict(fit=0.45, boss_gap=0.45, post_gap=0.40, rail_wall=0.5, rail_lips=False, usb=(13.4, 7.4),
                j1_side=0.45, j1_top=0.50, j1_relief=0.45, pipe_clear=0.20, btn_gap=0.40, btn_proud=0.7,
                clear_d=3.0, cbore_d=5.4, floor=-14.3, suffix='_sls'),
}
PROFILE = next((a.split('=', 1)[1] for a in sys.argv if a.startswith('--profile=')), 'fdm')
P = PROFILES[PROFILE]

# ---------------------------------------------------------------- envelope
X_OUT = 21.0                  # shell half width
Y_F, Y_R = -34.6, 30.6        # shell front / rear outer faces (rear: USB-C mouth recessed 2.32 mm)
Z_B, Z_T = -11.6, 21.4        # shell bottom edge / top (ceiling 19.4 clears the USB-C plug opening)
WALL = 2.0
R_OUT = 4.5                   # outer edge radius
BED_FACET = True              # 45 deg facet on the bed side of the top radius (FDM, shell printed upside down)
YC, LEN, WID = (Y_F + Y_R) / 2, Y_R - Y_F, 2 * X_OUT

Z_BASE = -16.0                # base (plinth) bottom
Z_FLOOR = P['floor']          # base floor top; J1 bottom is at -13.835
PLINTH_INSET = 0.8            # shadow line between shell and plinth
PLINTH_WALL = 2.0

# ---------------------------------------------------------------- board facts (from board_full.step / ray casts)
CAPE_C = (0.004, 0.004)       # cape outline centre
CAPE_W, CAPE_L, CAPE_R = 35.2924, 55.2725, 10.25
CAPE_ARC = (7.4, 17.385)      # |x|,|y| of the corner arc centres
FIT = P['fit']                # board-to-cradle clearance
J1_X, J1_ZTOP = 8.1, -0.1     # J1 half width, top (bottom side part)
J1_REAR = -12.5
PB2_TOP = 14.1
LED_X, LED_Y = (-8.0, -4.3, -0.6), 25.34
LED_TOP = 2.70
USB_C = (0.0, 15.70)          # x, z centre of the PB2 USB-C receptacle mouth (top-mount, z 14.09..17.30)
USB_MOUTH_Y = 28.28           # receptacle front face
USB_OVERMOLD = (12.35, 6.5)   # USB Type-C plug overmold, largest size the spec allows
USB_SLOT = (*P['usb'], 0.5)   # opening width, height (stadium) and outer lead-in chamfer
# PB2 top spots with >=1.07 mm sideways clearance to anything rising above the PB2 top and >=0.4 mm
# inside its outline, for a r=1.0 post tip (post_search.py against board_full.step)
POSTS = ((7.75, 26.0), (5.75, -26.0), (-11.0, 25.25), (-11.25, -25.25))
POST_R, POST_GAP = 1.0, P['post_gap']
POST_FLARE = (16.5, 1.8)      # above this z nothing on the PB2 but the USB-C stands up: flare to r=1.8 at the lid

# ---------------------------------------------------------------- fasteners: M2.5 x 8, socket or pan head, from below
BOSS_R = 2.25
BOSS_D = CAPE_R + P['boss_gap'] + BOSS_R  # boss centre distance from the corner arc centre
_bo = BOSS_D / math.sqrt(2)
BOSSES = [(sx * (CAPE_ARC[0] + _bo), sy * (CAPE_ARC[1] + _bo)) for sx in (1, -1) for sy in (1, -1)]
PILOT_D = 2.2                 # self-tapping M2.5 in PLA/PETG (shell.stl); shell_resin.stl uses 2.05, tap M2.5
PILOT_D_RESIN = 2.05
PILOT_DEPTH = 8.0
CLEAR_D, CBORE_D, CBORE_H = P['clear_d'], P['cbore_d'], 2.7

# ---------------------------------------------------------------- name, its lit letter and the light pipe
NAME = ('baguette', 'beagle')    # engraved on the front in two lines, centred on NAME_X
NAME_SIZE, NAME_X, NAME_Z, NAME_GAP, NAME_DEPTH = 4.4, -1.6, 8.6, 5.5, 0.5   # font, centre x, bottom-line z, pitch
LIT = (1, 0)                     # (line, character) that glows: the 'b' of "beagle" (roundest: fits a 1.9 mm pipe)
BRAND = 'kebag logic'            # engraved under the base
PIPE_CLR = P['pipe_clear']       # gap around the lit letter in its hole
PIPE_MARGIN = 0.15               # pipe body stays this far inside the letter outline (it slides in through it)
PIPE_LED_GAP = 0.2               # pipe body above the LED top

# ---------------------------------------------------------------- PB2 user buttons: flexure pads in the lid
BUTTONS = ((-7.86, 16.84), (-7.86, 21.26))   # the PB2's two SW_4P user switches (board.glb), tops at z 16.60
BTN_SW_TOP, BTN_SW_TRAVEL = 16.60, 0.25
# Each button is a domed cap on a round pad at the end of an 8 mm arm, cut free by a 0.5 mm slot and hinged towards
# the left edge of the lid. The switches are only 4.42 mm apart, so the pads sit pad_dy away from the switch centres
# (the nubs stay exactly over the switches), leaving a web of about 1 mm between the two slots.
BTN = dict(pad_r=1.6, pad_dy=(-0.5, 0.3), arm_w=2.0, arm_t=1.0, root_x=-16.0, slot=0.5,
           cap_r=1.35, cap_h=0.7, cap_fillet=0.45, nub_r=0.8, web=0.8)
BTN_GAP = P['btn_gap']           # nub above the switch top
BTN_PROUD = P['btn_proud']       # cap above the lid; 0 = flush in a well (FDM prints the lid face-down)

# ---------------------------------------------------------------- face details
GRILLE = dict(cols=11, rows=18, pitch=2.6, d=1.6)
# The orange dot is the head of the activity light pipe from LED D2 (orange, PHY LED_1). It sits right of "beagle",
# under the end of "baguette": far enough left that a straight pipe from D2 clears the PB2's right header row.
DOT = dict(x=10.6, z=9.9, r=2.2, proud=0.6, edge=0.4, depth=1.0)
ACT_LED_X, ACT_R = -4.3, 0.95     # D2 x, activity pipe body radius


def cyl_y(r, x, z, y0, y1):
    return Pos(x, (y0 + y1) / 2, z) * Rot(90, 0, 0) * Cylinder(r, abs(y1 - y0))


def cyl_z(r, x, y, z0, z1):
    return Pos(x, y, (z0 + z1) / 2) * Cylinder(r, z1 - z0)


def box(x0, x1, y0, y1, z0, z1):
    return Pos((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2) * Box(x1 - x0, y1 - y0, z1 - z0)


def compound(shapes):
    return Compound(list(shapes))


def _text_faces(txt, size=NAME_SIZE):
    # left/baseline aligned, so a prefix lays its glyphs out exactly where the full string does
    return list(Text(txt, font_size=size, font_path=FONT, text_align=(TextAlign.LEFT, TextAlign.BOTTOM)).faces())


_NAME_CACHE = {}


def name_layout():
    """Place the name on the front face (plane y = Y_F, x right, z up). Returns the engraved glyph faces, the lit
    glyph's outer and counter faces, the pipe exit point (centre of the largest circle inside the lit glyph) and that
    circle's radius."""
    if 'v' in _NAME_CACHE:
        return _NAME_CACHE['v']
    engraved, lit = [], None
    for li, line in enumerate(NAME):
        faces = _text_faces(line)
        bb = Compound(faces).bounding_box()
        cx, cy = (bb.min.X + bb.max.X) / 2, (bb.min.Y + bb.max.Y) / 2
        zc = NAME_Z + (len(NAME) - 1 - li) * NAME_GAP
        plane = Plane(origin=(NAME_X - cx, Y_F, zc - cy), x_dir=(1, 0, 0), z_dir=(0, -1, 0))
        lit_local = None
        if li == LIT[0]:      # the lit glyph = right-most glyph of the text up to and including the lit character
            ref = max(_text_faces(line[:LIT[1] + 1]), key=lambda f: f.center().X).center()
            lit_local = min(faces, key=lambda f: (f.center() - ref).length)
        for f in faces:
            (lit_set := plane * f) if f is lit_local else engraved.append(plane * f)
            if f is lit_local:
                lit = lit_set
    outer = Face(lit.outer_wire())
    counters = [Face(w) for w in lit.inner_wires()]
    q = outer.bounding_box()
    best = (0.0, None)
    n = 40
    for i in range(n + 1):
        for k in range(n + 1):
            pt = Vector(q.min.X + (q.max.X - q.min.X) * i / n, Y_F, q.min.Z + (q.max.Z - q.min.Z) * k / n)
            if not outer.is_inside(pt):
                continue
            r = lit.outer_wire().distance_to(Vertex(pt))
            if r > best[0]:
                best = (r, pt)
    _NAME_CACHE['v'] = (engraved, outer, counters, best[1], best[0])
    return _NAME_CACHE['v']


def act_pipe_axis():
    """Activity pipe: start point over LED D2, unit direction to the dot's centre on the front face, body radius."""
    a = Vector(ACT_LED_X, LED_Y, LED_TOP + PIPE_LED_GAP + ACT_R)
    c = Vector(DOT['x'], Y_F, DOT['z'])
    return a, (c - a).normalized(), ACT_R, c


def pipe_axis():
    """Start point over the LED nearest the lit letter, unit direction towards the exit point, body radius."""
    _, _, _, exit_pt, r_in = name_layout()
    r = r_in - PIPE_MARGIN
    lx = min(LED_X, key=lambda x: abs(x - exit_pt.X))
    a = Vector(lx, LED_Y, LED_TOP + PIPE_LED_GAP + r)
    return a, (exit_pt - a).normalized(), r, exit_pt


# ================================================================ user buttons
def _tongue(px, py, grow=0.0, root_extra=0.0):
    """Plan shape of one flexure (arm from the root to a round pad), grown by `grow`, as a prism through the lid."""
    b, z0, z1 = BTN, Z_T - WALL - 1, Z_T + 1
    hw = b['arm_w'] / 2 + grow
    return box(b['root_x'] - root_extra, px, py - hw, py + hw, z0, z1) + cyl_z(b['pad_r'] + grow, px, py, z0, z1)


def button_pads():
    return [(bx, by + dy) for (bx, by), dy in zip(BUTTONS, BTN['pad_dy'])]


def add_buttons(shell):
    b, ceil, top = BTN, Z_T - WALL, Z_T
    pads = button_pads()
    # fill the grille holes that would come within `web` of a slot
    zone = compound(_tongue(px, py, grow=b['slot'] + b['web'] + GRILLE['d'] / 2) for px, py in pads)
    zb = zone.bounding_box()
    g = GRILLE
    y0, x0 = YC - (g['rows'] - 1) * g['pitch'] / 2, -(g['cols'] - 1) * g['pitch'] / 2
    for i in range(g['cols']):
        for j in range(g['rows']):
            hx, hy = x0 + i * g['pitch'], y0 + j * g['pitch']
            if zb.min.X - 1 < hx < zb.max.X + 1 and zb.min.Y - 1 < hy < zb.max.Y + 1:
                plug = cyl_z(g['d'] / 2 + 0.02, hx, hy, ceil, top)
                if (plug & zone).volume > 1e-6:
                    shell += plug
    for (bx, by), (px, py) in zip(BUTTONS, pads):
        shell -= _tongue(px, py, grow=b['slot']) - _tongue(px, py, root_extra=1.0)              # the slot
        hw = b['arm_w'] / 2 + b['slot']
        shell -= box(b['root_x'] - 0.5, px - b['pad_r'] + 0.2, py - hw, py + hw, ceil - 1, top - b['arm_t'])  # thin arm
        shell += cyl_z(b['nub_r'], bx, by, BTN_SW_TOP + BTN_GAP, ceil + 0.01)                     # nub
        if BTN_PROUD > 0:
            cap = cyl_z(b['cap_r'], px, py, top - 0.01, top + BTN_PROUD)
            shell += fillet(cap.edges().sort_by(Axis.Z)[-1:], min(b['cap_fillet'], BTN_PROUD - 0.05))
        else:
            shell -= cyl_z(b['pad_r'] + 0.01, px, py, top - b['cap_h'], top + 1)                    # well
            cap = cyl_z(b['cap_r'], px, py, top - b['cap_h'] - 0.01, top)
            shell += fillet(cap.edges().sort_by(Axis.Z)[-1:], b['cap_fillet'])
    return shell


def button_mechanics():
    """Cantilever estimate for one arm: force to bring the nub onto the switch and the bending stress it causes."""
    b = BTN
    (bx, by), (px, py) = BUTTONS[0], button_pads()[0]
    L = bx - (b['root_x'] - 0.5)
    i_ = b['arm_w'] * b['arm_t'] ** 3 / 12
    d = BTN_GAP + BTN_SW_TRAVEL
    out = []
    for name, e_mod in (('PA12', 1700.0), ('PETG', 2000.0), ('PLA', 3500.0)):
        k = 3 * e_mod * i_ / L ** 3
        f = k * d
        out.append((name, f, f * L * (b['arm_t'] / 2) / i_))
    return L, d, out


# ================================================================ shell
def build_shell(pilot_d=PILOT_D):
    blk = Pos(0, YC, Z_T - 30) * Box(WID, LEN, 60)
    blk = fillet(blk.edges(), R_OUT)
    outer = blk & box(-X_OUT - 1, X_OUT + 1, Y_F - 1, Y_R + 1, Z_B, Z_T + 1)
    if BED_FACET:
        cham = extrude(Pos(0, YC, Z_B) * RectangleRounded(WID, LEN, R_OUT), amount=Z_T - Z_B)
        cham = chamfer(cham.edges().group_by(Axis.Z)[-1], R_OUT * (2 - math.sqrt(2)))
        z_tan = Z_T - R_OUT + R_OUT / math.sqrt(2)
        outer = cham & (outer + box(-X_OUT - 1, X_OUT + 1, Y_F - 1, Y_R + 1, z_tan, Z_T + 1))

    cav = box(-X_OUT + WALL, X_OUT - WALL, Y_F + WALL, Y_R - WALL, Z_B - 1, Z_T - WALL)
    cav = fillet(list(cav.edges().filter_by(Axis.Z)) + list(cav.edges().group_by(Axis.Z)[-1]), R_OUT - WALL)
    shell = outer - cav

    # corner screw pillars, tied into the nearest walls; their round side faces the cape corner arc
    z_top = Z_T - WALL + 0.5
    xin, yfin, yrin = X_OUT - WALL + 0.5, Y_F + WALL - 0.5, Y_R - WALL + 0.5
    for bx, by in BOSSES:
        sx, sy = math.copysign(1, bx), math.copysign(1, by)
        p = cyl_z(BOSS_R, bx, by, Z_B, z_top)
        p += box(min(bx, sx * xin), max(bx, sx * xin), by - BOSS_R, by + BOSS_R, Z_B, z_top)
        if sy > 0:   # rear pillars also reach the rear wall
            p += box(bx - BOSS_R, bx + BOSS_R, min(by, yrin), max(by, yrin), Z_B, z_top)
        shell += p & outer          # clipped: the tie-ins must not poke through the rounded corners
    for px, py in POSTS:
        shell += cyl_z(POST_R, px, py, PB2_TOP + POST_GAP, POST_FLARE[0] + 0.01)
        shell += Pos(px, py, POST_FLARE[0]) * Cone(POST_R, POST_FLARE[1], Z_T - WALL - POST_FLARE[0],
                                                     align=(Align.CENTER, Align.CENTER, Align.MIN))
        shell += cyl_z(POST_FLARE[1], px, py, Z_T - WALL - 0.01, z_top)

    cuts = [
        box(-J1_X - P['j1_side'], J1_X + P['j1_side'], Y_F - 1, Y_F + WALL + 1, Z_B - 1, J1_ZTOP + P['j1_top']),  # J1 notch
        # starts at y=28.0: clears the ceiling-to-wall inner fillet in front of the receptacle, stays behind the
        # rear-right post flare (y <= 27.8)
        fillet(box(USB_C[0] - USB_SLOT[0] / 2, USB_C[0] + USB_SLOT[0] / 2, 28.0, Y_R + 1,
                   USB_C[1] - USB_SLOT[1] / 2, USB_C[1] + USB_SLOT[1] / 2).edges().filter_by(Axis.Y),
               USB_SLOT[1] / 2 - 0.05),                                                 # USB-C plug slot
    ]
    g = GRILLE
    y0 = YC - (g['rows'] - 1) * g['pitch'] / 2
    x0 = -(g['cols'] - 1) * g['pitch'] / 2
    cuts += [cyl_z(g['d'] / 2, x0 + i * g['pitch'], y0 + j * g['pitch'], Z_T - WALL - 0.5, Z_T + 1)
             for i in range(g['cols']) for j in range(g['rows'])]
    # relief for J1's side shield tabs (x up to 9.4, just behind the jack face), open at the bottom
    cuts.append(box(-9.8, 9.8, Y_F + WALL - P['j1_relief'], Y_F + WALL + 0.1, Z_B - 1, -2.5))
    cuts += [cyl_z(pilot_d / 2, bx, by, Z_B - 1, Z_B + PILOT_DEPTH) for bx, by in BOSSES]
    shell -= compound(cuts)
    shell = add_buttons(shell)

    engraved, outer, _, _, _ = name_layout()
    shell -= compound(extrude(Pos(0, -0.2, 0) * f, amount=NAME_DEPTH + 0.2, dir=(0, 1, 0)) for f in engraved)
    # the lit letter is cut through, along the pipe axis, so the pipe slides in from outside
    _, u, _, _ = pipe_axis()
    hole = extrude(offset(outer, amount=PIPE_CLR, kind=Kind.ARC), amount=(WALL + 3) / abs(u.Y), dir=(-u.X, -u.Y, -u.Z))
    shell -= Pos(u.X * 1.0, u.Y * 1.0, u.Z * 1.0) * hole
    # the orange dot: a counterbore that seats the activity pipe's head, and a hole along the pipe for its body
    _, u2, r2, c2 = act_pipe_axis()
    k = 1.0 / abs(u2.Y)                                  # length along the pipe per mm of wall depth
    dot_face = Plane(origin=(DOT['x'], Y_F, DOT['z']), x_dir=(1, 0, 0), z_dir=(0, -1, 0)) * Circle(DOT['r'] + PIPE_CLR)
    shell -= Pos(u2 * k) * extrude(dot_face, amount=(DOT['depth'] + 1.0) * k, dir=(-u2.X, -u2.Y, -u2.Z))
    a2 = act_pipe_axis()[0]
    shell -= Plane(origin=c2 + u2 * k, z_dir=-u2) * Cylinder(r2 + PIPE_CLR, (WALL + 4) * k,
                                                             align=(Align.CENTER, Align.CENTER, Align.MIN)) \
        - _act_key_cutter(a2, u2, 0.6 * r2 + PIPE_CLR)                     # D-shaped: keys the pipe's rotation
    # lead-in chamfer on the outside edge of the USB-C opening
    w, h = USB_SLOT[0] / 2 + 0.01, USB_SLOT[1] / 2 + 0.01
    rim = [e for e in shell.edges() if (lambda q: q.min.Y > Y_R - 0.05 and q.max.X < USB_C[0] + w and q.min.X > USB_C[0] - w
                                         and q.min.Z > USB_C[1] - h and q.max.Z < USB_C[1] + h)(e.bounding_box())]
    try:
        shell = chamfer(rim, USB_SLOT[2])
    except Exception as ex:
        print("USB-C lead-in chamfer skipped:", ex)
    return shell


def usb_plug():
    # spec-maximum USB-C plug, fully mated: overmold stadium from the receptacle face outwards
    w, h = USB_OVERMOLD
    om = box(USB_C[0] - w / 2, USB_C[0] + w / 2, USB_MOUTH_Y, USB_MOUTH_Y + 15, USB_C[1] - h / 2, USB_C[1] + h / 2)
    return fillet(om.edges().filter_by(Axis.Y), h / 2 - 0.01)


# ================================================================ base (plinth + cradle)
def build_base():
    w, l, r = WID - 2 * PLINTH_INSET, LEN - 2 * PLINTH_INSET, R_OUT - PLINTH_INSET
    base = extrude(Pos(0, YC, Z_BASE) * RectangleRounded(w, l, r), amount=Z_B - Z_BASE)
    base = chamfer(base.edges().group_by(Axis.Z)[0], 0.5)
    base = chamfer(base.edges().group_by(Axis.Z)[-1], 0.3)
    pocket = extrude(Pos(0, YC, Z_FLOOR) * RectangleRounded(w - 2 * PLINTH_WALL, l - 2 * PLINTH_WALL, r - PLINTH_WALL),
                     amount=Z_B - Z_FLOOR + 1)
    base -= pocket

    # side rails: the cape rests on them (top at z=0); in the fdm profile a lip also locates it in x
    cape_keepout = extrude(Pos(*CAPE_C, 0) * RectangleRounded(CAPE_W + 2 * FIT, CAPE_L + 2 * FIT, CAPE_R + FIT), amount=4)
    xo = X_OUT - WALL - P['rail_wall']
    for s in (1, -1):
        rail = box(min(s * 15.9, s * xo), max(s * 15.9, s * xo), -21.5, 21.5, Z_FLOOR - 0.5, 1.5 if P['rail_lips'] else 0.0)
        base += (rail - cape_keepout) if P['rail_lips'] else rail
    base += box(-6.0, 6.0, J1_REAR + 0.3, J1_REAR + 2.1, Z_FLOOR - 0.5, -9.0)       # J1 push-in stop
    for bx, by in BOSSES:                                                            # screw pads under the pillars
        base += cyl_z(BOSS_R + 0.35, bx, by, Z_FLOOR - 0.5, Z_B)
    base -= box(-J1_X - P['j1_side'], J1_X + P['j1_side'], Y_F - 2, Y_F + PLINTH_INSET + PLINTH_WALL + 0.5, Z_FLOOR, Z_B + 1)  # J1 notch
    brand = Plane(origin=(0, YC, Z_BASE - 0.2), x_dir=(1, 0, 0), z_dir=(0, 0, -1)) * \
        Text(BRAND, font_size=4.0, font_path=FONT, align=(Align.CENTER, Align.CENTER))
    base -= extrude(brand, amount=0.5, dir=(0, 0, 1))                               # 0.3 mm deep, readable from below
    holes = [cyl_z(CLEAR_D / 2, bx, by, Z_BASE - 1, Z_B + 1) for bx, by in BOSSES]
    holes += [cyl_z(CBORE_D / 2, bx, by, Z_BASE - 1, Z_BASE + CBORE_H) for bx, by in BOSSES]
    base -= compound(holes)
    return base


# ================================================================ small parts
def build_lightpipes():
    """One light pipe from LED D-x to the lit letter. The head is the letter itself (its counter recessed 0.5 mm),
    flush with the front; the body is the largest round rod that fits through the letter; the rear end is a TIR face
    that turns the LED's upward light along the pipe."""
    _, outer, counters, _, _ = name_layout()
    a, u, r, exit_pt = pipe_axis()
    length = (exit_pt - a).length
    back = a - u * 3.0
    body = Plane(origin=back, z_dir=u) * Cylinder(r, length + 3.0 - 0.3, align=(Align.CENTER, Align.CENTER, Align.MIN))
    head = extrude(outer, amount=(WALL + 0.4) / abs(u.Y), dir=(-u.X, -u.Y, -u.Z))
    pipe = body + head
    for c in counters:
        pipe -= extrude(Pos(0, -0.1, 0) * c, amount=0.6, dir=(0, 1, 0))
    m = (Vector(0, 0, 1) - u).normalized()        # mirror normal: light going +Z leaves along u
    pipe -= Plane(origin=a, z_dir=m) * Box(40, 40, 40, align=(Align.CENTER, Align.CENTER, Align.MIN))
    return pipe


def _act_key_cutter(a, u, offset):
    """Slab beyond a plane parallel to the activity pipe, `offset` beside its axis: cuts the flat that keys the pipe.
    The flat is on the side, so it doesn't touch the underside where the LED light enters or the mirror face."""
    n = u.cross(Vector(0, 0, 1)).normalized()
    return Plane(origin=a + n * offset, z_dir=n) * Box(300, 300, 20, align=(Align.CENTER, Align.CENTER, Align.MIN))


def build_act_pipe():
    """Activity light pipe from LED D2 (orange) to the dot. Its head is the dot itself: Ø4.4, 0.6 mm proud with a
    rounded edge, seated in a 1 mm counterbore that sets the insertion depth. Slid in from outside like the b pipe."""
    a, u, r, c = act_pipe_axis()
    back = a - u * 3.0
    k = 1.0 / abs(u.Y)
    body = Plane(origin=back, z_dir=u) * Cylinder(r, (c - back).length - DOT['depth'] * k + 0.3,
                                                    align=(Align.CENTER, Align.CENTER, Align.MIN))
    body -= _act_key_cutter(a, u, 0.6 * r)       # flat side: with the D-shaped wall hole it only fits one way
    face = Plane(origin=(DOT['x'], Y_F, DOT['z']), x_dir=(1, 0, 0), z_dir=(0, -1, 0)) * Circle(DOT['r'])
    head = extrude(face, amount=DOT['depth'] * k, dir=(-u.X, -u.Y, -u.Z))
    cap = cyl_y(DOT['r'], DOT['x'], DOT['z'], Y_F - DOT['proud'], Y_F + 0.01)
    pipe = body + head + fillet(cap.edges().sort_by(Axis.Y)[0:1], DOT['edge'])
    m = (Vector(0, 0, 1) - u).normalized()
    pipe -= Plane(origin=a, z_dir=m) * Box(40, 40, 40, align=(Align.CENTER, Align.CENTER, Align.MIN))
    return pipe


# ================================================================ checks
def check(parts):
    t = time.time()
    board = import_step(os.path.join(HERE, 'board_full.step'))
    solids = board.solids()
    print(f"board: {len(solids)} solids loaded in {time.time() - t:.0f}s")
    cav_lo = (-X_OUT + WALL, Y_F + WALL, Z_B)
    cav_hi = (X_OUT - WALL, Y_R - WALL, Z_T - WALL)
    feat_boxes = [((px - POST_R, py - POST_R, PB2_TOP), (px + POST_R, py + POST_R, Z_T)) for px, py in POSTS]
    feat_boxes += [((bx - 3, by - 3, Z_B), (bx + 3, by + 3, Z_T)) for bx, by in BOSSES]

    def bb(s):
        b = s.bounding_box()
        return (b.min.X, b.min.Y, b.min.Z), (b.max.X, b.max.Y, b.max.Z)

    def overlap(a, b, tol=0.01):
        return all(a[0][i] < b[1][i] - tol and b[0][i] < a[1][i] - tol for i in range(3))

    def inside(a, lo, hi):
        return all(lo[i] < a[0][i] and a[1][i] < hi[i] for i in range(3))

    worst = []
    for name, part in parts.items():
        pbb = bb(part)
        n, hits = 0, []
        for s in solids:
            sbb = bb(s)
            if not overlap(pbb, sbb):
                continue
            if name == 'shell' and inside(sbb, cav_lo, cav_hi) and not any(overlap(sbb, f) for f in feat_boxes):
                continue
            n += 1
            v = (part & s).volume
            if v > 1e-3:
                hits.append((round(v, 4), [round(c, 2) for c in sbb[0]], [round(c, 2) for c in sbb[1]]))
        print(f"{name:11s}: {n:4d} board solids tested, {len(hits)} interfering")
        for h in hits[:10]:
            print("     ", h)
        worst += hits
    names = list(parts)
    for i in range(len(names)):
        for j in range(i + 1, len(names)):
            v = (parts[names[i]] & parts[names[j]]).volume
            print(f"{names[i]} x {names[j]}: overlap {v:.4f} mm3")
    # each lid post must land on the PB2 board (a closed shell in the STEP, not a solid) with nothing beside it
    pb2 = [s for s in board.shells() if (lambda q: q.size.X > 30 and q.size.Y > 50 and 12.5 < q.min.Z < 12.7)(s.bounding_box())][0]
    top = max(pb2.faces(), key=lambda f: f.center().Z if f.area > 1000 else -1e9)
    tall = [s for s in solids if s.bounding_box().max.Z > top.center().Z + 0.05 and s.bounding_box().min.Z > 1.7]
    for px, py in POSTS:
        ring = [(px + (POST_R + 0.3) * math.cos(a), py + (POST_R + 0.3) * math.sin(a)) for a in [k * math.pi / 8 for k in range(16)]]
        on = all(top.find_intersection_points(Axis((x, y, 20), (0, 0, -1))) for x, y in ring)
        post = parts['shell'] & cyl_z(POST_FLARE[1] + 0.5, px, py, PB2_TOP - 1, Z_T - WALL)
        side = min(post.distance_to(s) for s in tall if overlap(bb(post), bb(s), tol=-3))
        print(f"post ({px:6.2f},{py:6.2f}): on board (+0.3 mm ring) {on}, gap to PB2 top {post.distance_to(top):.3f}, "
              f"nearest part {side:.3f}")
    plug = usb_plug()
    side = Pos(0, 0.8, 0) * plug                    # same plug starting inside the wall: sideways clearance only
    print("USB-C plug (12.35 x 6.5 overmold, fully mated): overlap with shell %.4f mm3, sideways clearance %.3f mm" % (
        (parts['shell'] & plug).volume, parts['shell'].distance_to(side)))
    # light pipes: slid in from outside, so each whole body path must be clear; report the tightest neighbours
    for name, (a, u, r, exit_pt) in (('link (D1 -> b)', pipe_axis()), ('activity (D2 -> dot)', act_pipe_axis())):
        back = a - u * 3.0
        sweep = Plane(origin=back, z_dir=u) * Cylinder(r, (exit_pt - back).length - WALL / abs(u.Y),
                                                         align=(Align.CENTER, Align.CENTER, Align.MIN))
        near = [s for s in solids if overlap(bb(sweep), bb(s), tol=-1.0)]
        hit = sum((sweep & s).volume for s in near)
        dist = sorted(((sweep.distance_to(s), [round(c, 1) for c in bb(s)[0]]) for s in near), key=lambda t: t[0])[:3]
        print("light pipe %s: LED x %.1f -> exit (%.2f, %.2f), body r %.2f, rise %.1f deg, sideways %.1f deg; "
              "insertion sweep overlap %.4f mm3" % (name, a.X, exit_pt.X, exit_pt.Z, r, math.degrees(math.asin(u.Z)),
                                                    math.degrees(math.asin(u.X)), hit))
        print("  nearest board parts along the path:", [(round(d, 2), lo) for d, lo in dist],
              " PB2 board %.2f" % sweep.distance_to(pb2))
    # user buttons: each nub must stop BTN_GAP above its switch, and the arms must be free
    for k, (bx, by) in enumerate(BUTTONS):
        sw = [s for s in solids if (lambda q: abs((q.min.X + q.max.X) / 2 - bx) < 3 and abs((q.min.Y + q.max.Y) / 2 - by) < 2.5
                                    and q.min.Z > 13.5 and q.max.Z > 15)(s.bounding_box())]
        nub = cyl_z(BTN['nub_r'], bx, by, BTN_SW_TOP + BTN_GAP, Z_T - WALL)
        print("button %d: nub gap to its switch %.3f mm (%d switch solids)" % (k, min(nub.distance_to(s) for s in sw), len(sw)))
    L, d, mech = button_mechanics()
    print("button arm %.1f mm, nub travel to click %.2f mm:" % (L, d),
          ", ".join("%s %.1f N / %.0f MPa" % m for m in mech), "(plus the switch's own ~2 N)")
    print("shell is %d solid(s)" % len(parts['shell'].solids()))
    # key gaps
    cape = max(solids, key=lambda s: s.volume if s.bounding_box().size.Z < 2 else 0)
    j1 = [s for s in solids if s.bounding_box().max.Z < 0.5 and s.bounding_box().min.Y < -30]
    print("gap shell-cape %.3f, shell-PB2 board %.3f, base-cape %.3f, pipes-cape %.3f" % (
        parts['shell'].distance_to(cape), parts['shell'].distance_to(pb2), parts['base'].distance_to(cape),
        min(parts['pipe_link'].distance_to(cape), parts['pipe_act'].distance_to(cape))))
    print("gap shell-J1 %.3f, base-J1 %.3f (over %d J1 solids)" % (
        min(parts['shell'].distance_to(s) for s in j1), min(parts['base'].distance_to(s) for s in j1), len(j1)))
    return worst


def main():
    t = time.time()
    parts = {'shell': build_shell(), 'base': build_base(), 'pipe_link': build_lightpipes(), 'pipe_act': build_act_pipe()}
    for k, v in parts.items():
        b = v.bounding_box()
        print(f"{k:11s} volume {v.volume / 1000:6.2f} cm3  bbox {b.min.X:.1f}..{b.max.X:.1f} {b.min.Y:.1f}..{b.max.Y:.1f} "
              f"{b.min.Z:.1f}..{b.max.Z:.1f}  valid={v.is_valid}")
    print(f"built in {time.time() - t:.0f}s")
    if '--no-check' not in sys.argv:
        check(parts)
    sfx = P['suffix']
    stl_dir = os.path.join(OUT, 'stl' + sfx)
    os.makedirs(stl_dir, exist_ok=True)
    export_step(compound(parts.values()), os.path.join(OUT, f'enclosure_b{sfx}.step'))
    if sfx:
        print(f"profile {PROFILE}: STLs to {os.path.abspath(stl_dir)}")
    for k, v in parts.items():
        if not sfx:
            export_step(v, os.path.join(OUT, f'{k}.step'))
    flip = {'shell': Rot(0, 180, 0), 'base': Rot(0, 0, 0), 'pipe_link': Rot(0, 0, 0), 'pipe_act': Rot(0, 0, 0)}
    for k, v in parts.items():
        p = flip[k] * v
        b = p.bounding_box()
        p = Pos(-(b.min.X + b.max.X) / 2, -(b.min.Y + b.max.Y) / 2, -b.min.Z) * p
        export_stl(p, os.path.join(stl_dir, f'{k}.stl'), tolerance=0.01, angular_tolerance=0.15)
    for k, v in parts.items():                   # Sculpteo needs X+Y+Z > 30 mm per part
        b = v.bounding_box()
        print("%-11s %.1f x %.1f x %.1f mm (X+Y+Z = %.1f)" % (k, b.size.X, b.size.Y, b.size.Z, b.size.X + b.size.Y + b.size.Z))
    if sfx:
        asm = os.path.join(HERE, '_asm', PROFILE)
        os.makedirs(asm, exist_ok=True)
        for k, v in parts.items():
            export_stl(v, os.path.join(asm, f'{k}.stl'), tolerance=0.01, angular_tolerance=0.15)
        export_stl(usb_plug(), os.path.join(asm, 'usb_plug.stl'), tolerance=0.01, angular_tolerance=0.15)
        print("exported to", os.path.abspath(OUT))
        return
    p = Rot(0, 180, 0) * build_shell(PILOT_D_RESIN)          # resin variant: pilots for tapping M2.5
    b = p.bounding_box()
    p = Pos(-(b.min.X + b.max.X) / 2, -(b.min.Y + b.max.Y) / 2, -b.min.Z) * p
    export_stl(p, os.path.join(OUT, 'stl', 'shell_resin.stl'), tolerance=0.01, angular_tolerance=0.15)
    asm = os.path.join(HERE, '_asm')            # assembly-frame meshes for the Blender renders (not committed)
    os.makedirs(asm, exist_ok=True)
    for k, v in parts.items():
        export_stl(v, os.path.join(asm, f'{k}.stl'), tolerance=0.01, angular_tolerance=0.15)
    export_stl(usb_plug(), os.path.join(asm, 'usb_plug.stl'), tolerance=0.01, angular_tolerance=0.15)
    print("exported to", os.path.abspath(OUT))


if __name__ == '__main__':
    main()
