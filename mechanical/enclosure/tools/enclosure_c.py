"""Rev C enclosure "bosphorus bridge" (sleeve): a one-piece printed sleeve the board stack slides into, and a rear cap.

Two printed parts, two hidden screws, no light pipes: the rev C magjack (HR911130A) has its own link and activity
LEDs on its face, so the front only needs a window around the jack.

Frame ("box frame", mm): the rev C KiCad export made with --user-origin 196.6x82.64mm, turned upside down
(Rot(0,180,0): x -> -x, z -> -z). The box stands with the PocketBeagle on top:
  +Z = up (PB2 far face, its user buttons and USB-C), -Y = front (RJ45 face), +Y = rear (USB-C).
  cape z -1.6..0 (its component side faces down, J1 hangs down to z -14.89), PB2 board z 11.08..12.62.

  cadenv/bin/python enclosure_c.py                  # FDM / resin fits: build, check against board_revc.step, export
  cadenv/bin/python enclosure_c.py --profile=sls    # SLS / MJF nylon fits (JLC3DP, Sculpteo: +-0.3 mm)
  cadenv/bin/python enclosure_c.py --no-check       # build and export only
  cadenv/bin/python enclosure_c.py --fan            # variant with a 20 x 20 x 6 mm fan under the top (combine with --profile)

Outputs: ../cad/revc/enclosure_c[_sls][_fan].step (assembly, box frame), ../cad/revc/stl[_sls][_fan]/*.stl (print
orientation).
"""
import json
import math
import os
import sys
import time

from build123d import (Align, Axis, Box, Circle, Compound, Cylinder, Cone, Plane, Pos, RectangleRounded, Rot, Text,
                       TextAlign, chamfer, export_step, export_stl, extrude, fillet, import_step)

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, '..', 'cad', 'revc')
FONT = '/usr/share/fonts/TTF/DejaVuSans-Bold.ttf'
BOARD_STEP = os.path.join(HERE, 'board_revc.step')

PROFILES = {
    # FDM (PETG) and SLA resin, about +-0.2 mm
    'fdm': dict(fit=0.25, slot=0.15, gy=0.15, jack=0.30, usb=(13.2, 7.2), btn_gap=0.25, btn_proud=0.0,
                tongue=0.10, pilot=2.2, suffix=''),
    # SLS / MJF nylon PA12 (JLC3DP 3301PA / PA12-HP, Sculpteo PA12): +-0.3 mm
    'sls': dict(fit=0.40, slot=0.30, gy=0.30, jack=0.45, usb=(13.4, 7.4), btn_gap=0.40, btn_proud=0.7,
                tongue=0.20, pilot=2.2, suffix='_sls'),
}
PROFILE = next((a.split('=', 1)[1] for a in sys.argv if a.startswith('--profile=')), 'fdm')
P = PROFILES[PROFILE]
FAN_MODE = '--fan' in sys.argv
SUFFIX = P['suffix'] + ('_fan' if FAN_MODE else '')

# ---------------------------------------------------------------- board facts (rev C, box frame; probed on the GLB)
CAPE_W, CAPE_L, CAPE_R = 35.2924, 55.2725, 10.25     # outline, corner arcs centred at (+-7.4, +-17.385)
CAPE_HALF_W, CAPE_HALF_L = 17.646, 27.636
CAPE_Z = (-1.6, 0.0)
PB2_Z = (11.08, 12.62)
J1_X = (-7.96, 8.04)          # magjack body; its face is at y = -32.21 (overhangs the cape edge by 4.6 mm)
J1_ZMIN = -14.89              # lowest point of the jack (it hangs below the cape)
J1_OVERHANG_ZMAX = -1.6        # the part ahead of the cape edge sits on the cape (z -1.6) and below
J1_FACE_Y = -32.21
HEADER_X = 15.28              # header bodies and pins between and under the boards stay inside |x| <= this
PB2_TOP_PARTS = 15.79         # highest point on the PB2 far face (USB-C shell)
USB_C = (0.06, 14.2)          # x, z of the receptacle mouth centre; its face is at y = 28.28
USB_MOUTH_Y = 28.28
USB_OVERMOLD = (12.35, 6.5)   # largest plug overmold the USB Type-C spec allows
USB_SHELL = (8.94, 3.17)      # receptacle shell, box x -4.41..4.53, z 12.62..15.79 (it sits on the PB2 far face)
PB2_REAR_EDGE = 27.6          # PB2 board rear edge (y); the receptacle overhangs it to 28.28
BUTTONS = ((-7.785, 16.835), (-7.785, 21.255))       # PB2 user switches SW1/SW2, actuator tops at z 15.09
BTN_SW_TOP, BTN_SW_TRAVEL = 15.09, 0.25
SOC = dict(x=(-7.25, 5.86), y=(-6.47, 6.64), top=13.48)  # AM62x BGA425 on the PB2 far face
PB2_SWEPT_TOP = 13.79         # tallest PB2 far-face part ahead of y 12 (L1008 inductor; DDR 13.67): all of it slides
                              # under the fan on the way in, so the fan bottom must clear this

# ---------------------------------------------------------------- envelope
WALL = 1.6
FIT = P['fit']
XI = CAPE_HALF_W + FIT                  # inner half width
XO = XI + WALL                          # outer half width
Z_IB = J1_ZMIN - 0.35                   # inner floor (under the hanging jack)
Z_B = Z_IB - WALL                       # bottom face
# fan variant: a 20 x 20 x 6 mm 5 V fan (Sunon MF20060V1 class) taped to the ceiling over the SoC, blowing down. It
# stays clear of the button nubs (x -8.6..-7.0, y > 15) and the PB2 header pin tails (|x| >= 11.1), and the box grows
# only until the stack slides under it: fan bottom 0.96 mm above PB2_SWEPT_TOP.
FAN = dict(s=20.0, t=6.0, x=0.3, y=0.1, tape=0.25, tab_w=4.0, tab_t=1.2, tab_h=2.0, tab_gap=0.25, grille_r=9.4)
Z_T = 22.6 if FAN_MODE else 20.3        # top face: 2.5 mm of cap above the USB-C opening (room for a soft lead-in)
Z_IT = Z_T - WALL                       # ceiling, 1.5 mm above the USB-C shell
Y_F = J1_FACE_Y                         # front face, flush with the jack face
SKIN = 2.0                              # front wall
Y_S = CAPE_HALF_L + P['gy']             # sleeve rear end = cap inner face, just behind the cape's rear edge
CAP_T = 2.0
Y_R = Y_S + CAP_T                       # rear face; the USB-C mouth sits 1.5 mm inside it
R_OUT, R_END = 4.5, 1.5                 # long-edge radius, end-face edge radius
SEAM = 0.35                             # V-groove at the sleeve/cap joint

# board guides, constant along y, so the stack slides in from the rear
SLOT = P['slot']
RIB_M = dict(x=HEADER_X + 0.6, z0=CAPE_Z[1] + SLOT, z1=2.6)     # between the boards, over the cape's back face
RIB_L = dict(x=14.9, z0=-6.0, z1=CAPE_Z[0] - SLOT)              # under the cape (its component side)
LUG_Y1 = -22.0                                                  # front stops: hug the cape's front corner arcs

# rear cap: a tongue on the floor, two countersunk M2.5 x 6 screws from below
TONGUE = dict(x=11.0, depth=6.5, h=4.5)
SCREWS = ((-7.0, Y_S - 3.25), (7.0, Y_S - 3.25))
CLEAR_D, CSK_D = 2.8, 5.0
SURROUND_Y0 = 26.6                      # USB-C port surround depth (inner end)
SURROUND_RIM = 1.5                      # its overlap with the cap's inner face
USB_LEADIN = 0.9                        # 45 deg lead-in around the USB-C opening

# PB2 user buttons: flexures in the top, as on rev B
BTN = dict(pad_r=1.6, pad_dy=(-0.5, 0.3), arm_w=2.0, arm_t=1.0, root_x=-16.0, slot=0.5,
           cap_r=1.35, cap_h=0.7, cap_fillet=0.45, nub_r=0.8, web=0.8)
BTN_GAP, BTN_PROUD = P['btn_gap'], P['btn_proud']

# dead-front light windows over the PB2 LEDs next to the USB-C: the top is thinned from inside to `skin`, so the white
# nylon glows there when an LED is lit and looks like plain wall when it is off. Windows are (x0, x1, y0, y1):
# left = the row of four at x -8.67..-5.43, y 24.49..25.50; right = the pair at x 11.45..12.46, y 22.99..24.43.
# The left one gets a light shield (front wall and sides) so it does not shine out of the button slots; it is open to
# the rear for powder removal and ends above the switches (15.09) that slide under it. Needs a white sleeve.
# Fanless box only (user choice, 2026-12-19).
LED_MODE = not FAN_MODE
LEDWIN = dict(skin=0.8, left=(-9.2, -4.9, 24.55, 25.75), right=(11.2, 12.7, 22.6, 24.8), wall=0.8, shield_z0=15.75)

GRILLE = dict(cols=11, rows=18, pitch=2.6, d=1.6, yc=-2.5)
# side vents: the cape and the PB2 each fill the width, so the box is three air layers. The top one has the grille;
# these two rows of pill slots open the other two: under the cape (PHY, LDOs: the 0-70 C parts) and between the boards.
# Webs between slots are 1.6 mm (SLS minimum wall 1.5).
VENTS = dict(w=1.3, pitch=2.9, n=15, yc=0.0, rows=((-13.6, -7.2), (3.4, 10.2)))
NAME = ('bosphorus', 'bridge')
NAME_SIZE, NAME_GAP, NAME_DEPTH = 4.4, 5.5, 0.5
NAME_ZC = 6.9 + (Z_T - 20.3) / 2         # centre of the two-line block, between the jack window and the top radius
DOT = dict(x=12.6, r=2.0, proud=0.5, edge=0.35)   # painted orange bump right of the second line
BRAND = 'kebag logic'


def box(x0, x1, y0, y1, z0, z1):
    return Pos((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2) * Box(x1 - x0, y1 - y0, z1 - z0)


def cyl_z(r, x, y, z0, z1):
    return Pos(x, y, (z0 + z1) / 2) * Cylinder(r, z1 - z0)


def cyl_y(r, x, z, y0, y1):
    return Pos(x, (y0 + y1) / 2, z) * Rot(90, 0, 0) * Cylinder(r, abs(y1 - y0))


def compound(shapes):
    return Compound(list(shapes))


def rounded_block(y0, y1, end_edges):
    """Outer body between y0 and y1: long edges R_OUT, the end faces named in end_edges ('f', 'r') rounded R_END."""
    b = fillet(box(-XO, XO, y0, y1, Z_B, Z_T).edges().filter_by(Axis.Y), R_OUT)
    for side in end_edges:
        y = y0 if side == 'f' else y1
        b = fillet([e for e in b.edges() if abs(e.center().Y - y) < 1e-3], R_END)
    return b


def cape_keepout(grow, z0, z1):
    return extrude(Pos(0, 0, z0) * RectangleRounded(CAPE_W + 2 * grow, CAPE_L + 2 * grow, CAPE_R + grow), amount=z1 - z0)


def jack_window(c):
    return box(J1_X[0] - c, J1_X[1] + c, Y_F - 1, Y_F + SKIN + 0.5, Z_IB - 0.01, J1_OVERHANG_ZMAX + c)


# ================================================================ name and dot on the front
def name_faces():
    faces = []
    for li, line in enumerate(NAME):
        t = list(Text(line, font_size=NAME_SIZE, font_path=FONT, text_align=(TextAlign.LEFT, TextAlign.BOTTOM)).faces())
        bb = Compound(t).bounding_box()
        cx, cy = (bb.min.X + bb.max.X) / 2, (bb.min.Y + bb.max.Y) / 2
        zc = NAME_ZC + (0.5 - li) * NAME_GAP
        plane = Plane(origin=(-cx, Y_F, zc - cy), x_dir=(1, 0, 0), z_dir=(0, -1, 0))
        faces += [plane * f for f in t]
    return faces


def dot_pos():
    # right of the second line, on its baseline row
    return DOT['x'], NAME_ZC - 0.5 * NAME_GAP


# ================================================================ light windows
def led_shield():
    """Left shield: front wall and two side fins hanging from the ceiling. FDM gets the fins only (the front wall would
    be an unsupported shelf when the sleeve prints on its front face)."""
    (x0, x1, y0, y1), w = LEDWIN['left'], LEDWIN['wall']
    z0, z1 = LEDWIN['shield_z0'], Z_IT + 0.01
    solids = [box(x0 - w, x0, y0 - w, y1, z0, z1), box(x1, x1 + w, y0 - w, y1, z0, z1)]
    if PROFILE == 'sls':
        solids.append(box(x0 - w, x1 + w, y0 - w, y0, z0, z1))
    return solids


def led_pockets():
    cuts = []
    for k in ('left', 'right'):
        x0, x1, y0, y1 = LEDWIN[k]
        c = box(x0, x1, y0, y1, Z_IT - 0.01, Z_T - LEDWIN['skin'])
        cuts.append(fillet(c.edges().filter_by(Axis.Z), min(x1 - x0, y1 - y0) / 2 - 0.05))
    return cuts


# ================================================================ user buttons (ported from enclosure_b.py)
def _tongue_plan(px, py, grow=0.0, root_extra=0.0):
    b, z0, z1 = BTN, Z_IT - 1, Z_T + 1
    hw = b['arm_w'] / 2 + grow
    return box(b['root_x'] - root_extra, px, py - hw, py + hw, z0, z1) + cyl_z(b['pad_r'] + grow, px, py, z0, z1)


def button_pads():
    return [(bx, by + dy) for (bx, by), dy in zip(BUTTONS, BTN['pad_dy'])]


def grille_holes():
    g = GRILLE
    if FAN_MODE:   # the same dot lattice, centred on the fan and clipped to its disc: the only opening in the top, so
        # the fan pressurises the box and the air leaves through the side vents (past the PB2 and the cape)
        n, p = 5, g['pitch']
        return [(FAN['x'] + i * p, FAN['y'] + j * p) for i in range(-n, n + 1) for j in range(-n, n + 1)
                if math.hypot(i * p, j * p) <= FAN['grille_r'] - g['d'] / 2]
    y0, x0 = g['yc'] - (g['rows'] - 1) * g['pitch'] / 2, -(g['cols'] - 1) * g['pitch'] / 2
    return [(x0 + i * g['pitch'], y0 + j * g['pitch']) for i in range(g['cols']) for j in range(g['rows'])]


def fan_body():
    """The fan itself (reference body for checks and renders, not printed)."""
    f = FAN
    z1 = Z_IT - f['tape']
    return box(f['x'] - f['s'] / 2, f['x'] + f['s'] / 2, f['y'] - f['s'] / 2, f['y'] + f['s'] / 2, z1 - f['t'], z1)


def fan_tabs():
    """Four locating tabs at the middle of the fan's sides (the corners stay free for its lead)."""
    f = FAN
    h, o, tw, tt = f['s'] / 2 + f['tab_gap'], f['tab_w'] / 2, f['tab_w'], f['tab_t']
    z0, z1 = Z_IT - f['tab_h'], Z_IT + 0.01
    x, y = f['x'], f['y']
    return [box(x - h - tt, x - h, y - o, y + o, z0, z1), box(x + h, x + h + tt, y - o, y + o, z0, z1),
            box(x - o, x + o, y - h - tt, y - h, z0, z1), box(x - o, x + o, y + h, y + h + tt, z0, z1)]


def add_buttons(shell):
    b, ceil, top = BTN, Z_IT, Z_T
    pads = button_pads()
    for (bx, by), (px, py) in zip(BUTTONS, pads):
        shell -= _tongue_plan(px, py, grow=b['slot']) - _tongue_plan(px, py, root_extra=1.0)            # the slot
        hw = b['arm_w'] / 2 + b['slot']
        shell -= box(b['root_x'] - 0.5, px - b['pad_r'] + 0.2, py - hw, py + hw, ceil - 1, top - b['arm_t'])  # thin arm
        shell += cyl_z(b['nub_r'], bx, by, BTN_SW_TOP + BTN_GAP, ceil + 0.01)                           # nub
        if BTN_PROUD > 0:
            cap = cyl_z(b['cap_r'], px, py, top - 0.01, top + BTN_PROUD)
            shell += fillet(cap.edges().sort_by(Axis.Z)[-1:], min(b['cap_fillet'], BTN_PROUD - 0.05))
        else:
            shell -= cyl_z(b['pad_r'] + 0.01, px, py, top - b['cap_h'], top + 1)                          # well
            cap = cyl_z(b['cap_r'], px, py, top - b['cap_h'] - 0.01, top)
            shell += fillet(cap.edges().sort_by(Axis.Z)[-1:], b['cap_fillet'])
    return shell


def button_mechanics():
    b = BTN
    (bx, _), _ = BUTTONS[0], button_pads()[0]
    L = bx - (b['root_x'] - 0.5)
    i_ = b['arm_w'] * b['arm_t'] ** 3 / 12
    d = BTN_GAP + BTN_SW_TRAVEL
    return L, d, [(n, 3 * e * i_ / L ** 3 * d, 3 * e * i_ / L ** 3 * d * L * (b['arm_t'] / 2) / i_)
                  for n, e in (('PA12', 1700.0), ('PETG', 2000.0))]


# ================================================================ sleeve
def build_sleeve():
    outer = rounded_block(Y_F, Y_S, 'f')
    cav = box(-XI, XI, Y_F + SKIN, Y_S + 1, Z_IB, Z_IT)
    cav = fillet(cav.edges().filter_by(Axis.Y), R_OUT - WALL)
    s = outer - cav

    # board guides: the cape's long edges run in a slot between two ribs on each side wall
    for sx in (1, -1):
        for r in (RIB_M, RIB_L):
            s += box(min(sx * r['x'], sx * (XI + 0.5)), max(sx * r['x'], sx * (XI + 0.5)), Y_F + SKIN - 0.01, Y_S,
                     r['z0'], r['z1'])
    s = s & outer  # (keeps rib roots inside the rounded walls)

    # front stops: fill the slot ahead of the cape's corner arcs, so cable pull-out lands on the cape edge
    lug = box(-XI - 0.1, XI + 0.1, Y_F + SKIN - 0.01, LUG_Y1, CAPE_Z[0] - SLOT, CAPE_Z[1] + SLOT)
    lug -= cape_keepout(P['gy'], CAPE_Z[0] - 1, CAPE_Z[1] + 1)
    lug -= box(J1_X[0] - P['jack'], J1_X[1] + P['jack'], Y_F - 1, 0, -20, 5)
    s += lug

    # jack window, flush with the jack face; small lead-in chamfer on the outside
    s -= jack_window(P['jack'])

    # rear-cap screws from below: countersunk clearance through the floor
    for x, y in SCREWS:
        s -= cyl_z(CLEAR_D / 2, x, y, Z_B - 1, Z_IB + 1)
        s -= Pos(x, y, Z_B - 0.01) * Cone(CSK_D / 2, 0.01, CSK_D / 2, align=(Align.CENTER, Align.CENTER, Align.MIN))

    # side vents, both walls
    v = VENTS
    for z0, z1 in v['rows']:
        for k in range(v['n']):
            y = v['yc'] + (k - (v['n'] - 1) / 2) * v['pitch']
            for sx in (1, -1):
                cut = box(sx * (XI - 1.0), sx * (XO + 1.0), y - v['w'] / 2, y + v['w'] / 2, z0, z1) if sx > 0 else \
                    box(-XO - 1.0, -XI + 1.0, y - v['w'] / 2, y + v['w'] / 2, z0, z1)
                s -= fillet(cut.edges().filter_by(Axis.X), v['w'] / 2 - 0.01)

    # top: Rams dot grille, keeping clear of the button flexures
    pads = button_pads()
    zone = compound(_tongue_plan(px, py, grow=BTN['slot'] + BTN['web'] + GRILLE['d'] / 2) for px, py in pads)
    holes = []
    for hx, hy in grille_holes():
        h = cyl_z(GRILLE['d'] / 2, hx, hy, Z_IT - 0.5, Z_T + 1)
        if (h & zone).volume < 1e-6:
            holes.append(h)
    s -= compound(holes)
    s = add_buttons(s)
    if LED_MODE:
        for sh in led_shield():
            s += sh
        s -= compound(led_pockets())
    if FAN_MODE:
        s += compound(fan_tabs())

    # name engraved on the front, orange dot raised beside the second line
    s -= compound(extrude(Pos(0, -0.2, 0) * f, amount=NAME_DEPTH + 0.2, dir=(0, 1, 0)) for f in name_faces())
    dx, dz = dot_pos()
    dot = cyl_y(DOT['r'], dx, dz, Y_F - DOT['proud'], Y_F + 0.3)
    s += fillet(dot.edges().sort_by(Axis.Y)[0:1], DOT['edge'])

    # brand under the floor, readable from below
    brand = Plane(origin=(0, -6.0, Z_B - 0.2), x_dir=(-1, 0, 0), z_dir=(0, 0, -1)) * \
        Text(BRAND, font_size=4.0, font_path=FONT, align=(Align.CENTER, Align.CENTER))
    s -= extrude(brand, amount=0.5, dir=(0, 0, 1))

    try:   # half of the seam groove
        s = chamfer([e for e in s.edges() if abs(e.center().Y - Y_S) < 1e-3 and _on_outer_ring(e)], SEAM)
    except Exception as ex:
        print("sleeve seam chamfer skipped:", ex)
    return s


def _on_outer_ring(e):
    b = e.bounding_box()
    return max(abs(b.min.X), abs(b.max.X)) > XO - 1e-3 or b.min.Z < Z_B + 1e-3 or b.max.Z > Z_T - 1e-3 or \
        (min(abs(b.min.X), abs(b.max.X)) > XO - R_OUT - 1e-3 and (b.max.Z > Z_T - R_OUT or b.min.Z < Z_B + R_OUT))


# ================================================================ rear cap
def build_cap():
    c = rounded_block(Y_S, Y_R, 'r')
    tg = TONGUE
    g = P['tongue']
    c += box(-tg['x'], tg['x'], Y_S - tg['depth'], Y_S + 0.01, Z_IB + g, Z_IB + tg['h'])
    for x, y in SCREWS:
        c -= cyl_z(P['pilot'] / 2, x, y, Z_IB - 1, Z_IB + tg['h'] + 1)     # right through: the screw enters from below
    w, h = P['usb']
    slot = fillet(box(USB_C[0] - w / 2, USB_C[0] + w / 2, Y_S - 1, Y_R + 1, USB_C[1] - h / 2, USB_C[1] + h / 2)
                  .edges().filter_by(Axis.Y), h / 2 - 0.05)
    c -= slot
    # port surround: set back at the receptacle face, an arch that hugs the receptacle shell above the PB2 board. It is
    # SURROUND_Y0..USB_MOUTH_Y thick and overlaps the cap's inner face by SURROUND_RIM at the sides. Nothing goes in
    # front of the board edge: only 0.68 mm is free between it and a mated plug, less than JLC's 0.8 mm minimum.
    sw, sh = USB_SHELL[0] + 2 * P['jack'], USB_SHELL[1] + 2 * P['jack']
    stad = lambda ww, hh, y0, y1: fillet(box(USB_C[0] - ww / 2, USB_C[0] + ww / 2, y0, y1, USB_C[1] - hh / 2,
                                              USB_C[1] + hh / 2).edges().filter_by(Axis.Y), hh / 2 - 0.05)
    z_arch = PB2_Z[1] + P['slot'] + 0.15                    # clears the board even when it sits high in its slot
    rim = stad(w + 2 * SURROUND_RIM, h + 2 * SURROUND_RIM, SURROUND_Y0, Y_S + 0.01) & \
        box(-20, 20, SURROUND_Y0 - 1, Y_S + 1, z_arch, Z_IT - 0.2)
    plug_in = stad(w + 0.2, h + 0.2, SURROUND_Y0, USB_MOUTH_Y) & box(-20, 20, SURROUND_Y0 - 1, Y_R, z_arch, Z_IT - 0.2)
    c += (rim + plug_in) - stad(sw, sh, SURROUND_Y0 - 1, USB_MOUTH_Y + 1)
    # 45 deg lead-in: a tapered stadium cut (robust where an edge chamfer fails in OCCT)
    L = USB_LEADIN + 0.02
    face = Plane(origin=(USB_C[0], Y_R + 0.02, USB_C[1]), x_dir=(1, 0, 0), z_dir=(0, -1, 0)) * \
        RectangleRounded(w + 2 * L, h + 2 * L, (h + 2 * L) / 2 - 0.02)
    c -= extrude(face, amount=L, taper=45)
    try:
        c = chamfer([e for e in c.edges() if abs(e.center().Y - Y_S) < 1e-3 and _on_outer_ring(e)], SEAM)
    except Exception as ex:
        print("cap seam chamfer skipped:", ex)
    return c


def usb_plug():
    w, h = USB_OVERMOLD
    om = box(USB_C[0] - w / 2, USB_C[0] + w / 2, USB_MOUTH_Y, USB_MOUTH_Y + 15, USB_C[1] - h / 2, USB_C[1] + h / 2)
    return fillet(om.edges().filter_by(Axis.Y), h / 2 - 0.01)


# ================================================================ checks
def load_board():
    t = time.time()
    board = Rot(0, 180, 0) * import_step(BOARD_STEP)
    print(f"board: {len(board.solids())} solids, {len(board.shells())} shells, loaded in {time.time() - t:.0f}s")
    return board


def bb(s):
    b = s.bounding_box()
    return (b.min.X, b.min.Y, b.min.Z), (b.max.X, b.max.Y, b.max.Z)


def overlap(a, b, tol=0.01):
    return all(a[0][i] < b[1][i] - tol and b[0][i] < a[1][i] - tol for i in range(3))


def check(parts, board):
    solids = board.solids()
    sbbs = [bb(s) for s in solids]
    cav = ((-XI + 0.01, Y_F + SKIN + 0.01, Z_IB + 0.01), (XI - 0.01, Y_S, Z_IT - 0.01))
    feats = [((-XI, Y_F, Z_IB), (XI, LUG_Y1, Z_IT)),                         # front lugs, window
             ((-XI, -50, -7), (-RIB_L['x'] + 0.01, 50, 10)), ((RIB_L['x'] - 0.01, -50, -7), (XI, 50, 10)),  # ribs
             ((-12, Y_S - 8, Z_IB), (12, Y_S + 1, Z_IB + TONGUE['h'] + 0.5)),   # tongue
             ((-12, 10, BTN_SW_TOP - 0.5), (0, 26, Z_IT))]                      # nubs
    if LED_MODE:
        feats += [bb(sh) for sh in led_shield()]
    if 'fan' in parts:
        feats.append(bb(parts['fan']))

    def inside(a, lo, hi):
        return all(lo[i] < a[0][i] and a[1][i] < hi[i] for i in range(3))

    bad = 0
    for name, part in parts.items():
        pbb, n, hits = bb(part), 0, []
        for s, sbb in zip(solids, sbbs):
            if not overlap(pbb, sbb):
                continue
            if inside(sbb, *cav) and not any(overlap(sbb, f) for f in feats):
                continue
            n += 1
            v = (part & s).volume
            if v > 1e-3:
                hits.append((round(v, 4), [round(c, 2) for c in sbb[0]], [round(c, 2) for c in sbb[1]]))
        print(f"{name:7s}: {n:4d} board solids tested, {len(hits)} interfering")
        for h in hits[:10]:
            print("    ", h)
        bad += len(hits)
    print("sleeve x cap overlap %.4f mm3" % (parts['sleeve'] & parts['cap']).volume)

    # the stack slides in from the rear: sweep it out along +y and look for collisions with the sleeve
    sl = parts['sleeve'] + parts['fan'] if 'fan' in parts else parts['sleeve']
    movers = [(s, sbb) for s, sbb in zip(solids, sbbs)]
    worst = []
    for dy in [2.0 * k for k in range(1, 33)]:
        for s, sbb in movers:
            m = ((sbb[0][0], sbb[0][1] + dy, sbb[0][2]), (sbb[1][0], sbb[1][1] + dy, sbb[1][2]))
            if m[0][1] > Y_S:
                continue
            if inside(m, *cav) and not any(overlap(m, f) for f in feats):
                continue
            if not overlap(m, bb(sl)):
                continue
            v = (sl & Pos(0, dy, 0) * s).volume
            if v > 1e-3:
                worst.append((dy, round(v, 3), [round(c, 1) for c in m[0]]))
    print(f"insertion sweep (stack moved 2..64 mm towards the rear in 2 mm steps): {len(worst)} collisions")
    for w in worst[:10]:
        print("    ", w)
    bad += len(worst)

    cape = max(solids, key=lambda s: s.volume if s.bounding_box().size.Z < 2 and s.bounding_box().size.X > 30 else 0)
    j1 = [s for s in solids if s.bounding_box().min.Y < -30]
    pb2 = [s for s in board.shells() if (lambda q: q.size.X > 30 and q.size.Y > 50 and 10.9 < q.min.Z < 11.3)(s.bounding_box())]
    print("gaps: sleeve-cape %.3f, cap-cape %.3f, sleeve-J1 %.3f, sleeve-PB2 %s" % (
        sl.distance_to(cape), parts['cap'].distance_to(cape), min(sl.distance_to(s) for s in j1),
        "%.3f" % sl.distance_to(pb2[0]) if pb2 else 'n/a'))
    plug = usb_plug()
    print("USB-C plug (12.35 x 6.5, mated): overlap with cap %.4f mm3, sideways clearance %.3f mm" % (
        (parts['cap'] & plug).volume, parts['cap'].distance_to(Pos(0, 0.8, 0) * plug)))
    for k, (bx, by) in enumerate(BUTTONS):
        sw = [s for s, q in zip(solids, sbbs) if abs((q[0][0] + q[1][0]) / 2 - bx) < 3 and abs((q[0][1] + q[1][1]) / 2 - by) < 2.5
              and q[1][2] > 14.5]
        nub = cyl_z(BTN['nub_r'], bx, by, BTN_SW_TOP + BTN_GAP, Z_IT)
        print("button %d: nub gap to its switch %.3f mm (%d solids)" % (k, min(nub.distance_to(s) for s in sw) if sw else -1, len(sw)))
    if LED_MODE:
        sh = compound(led_shield())
        for k in ('left', 'right'):
            x0, x1, y0, y1 = LEDWIN[k]
            leds = [q for q in sbbs if 13.0 < q[1][2] < 13.1 and x0 < (q[0][0] + q[1][0]) / 2 < x1
                    and y0 < (q[0][1] + q[1][1]) / 2 < y1]
            probe = box(x0 + 0.7, x1 - 0.7, (y0 + y1) / 2 - 0.05, (y0 + y1) / 2 + 0.05, Z_IT - 1, Z_T + 1)
            print("LED window %s: skin %.2f mm, %d LED bodies under it, z %.2f to the skin" % (
                k, (parts['sleeve'] & probe).volume / ((x1 - x0 - 1.4) * 0.1), len(leds), Z_T - LEDWIN['skin'] - 13.04))
        print("LED shield: gap to cap %.3f mm" % sh.distance_to(parts['cap']))
    L, d, mech = button_mechanics()
    print("button arm %.1f mm, travel %.2f mm:" % (L, d), ", ".join("%s %.1f N / %.0f MPa" % m for m in mech))
    if 'fan' in parts:
        fan = parts['fan']
        near = [s for s, q in zip(solids, sbbs) if q[1][2] > 12.6 and q[0][1] < FAN['y'] + FAN['s'] / 2 + 1
                and q[1][0] > fan.bounding_box().min.X - 1 and q[0][0] < fan.bounding_box().max.X + 1]
        print("fan: bottom z %.2f, %.2f mm above the tallest part that slides under it, %.2f above the SoC; "
              "static gap to PB2 parts %.3f mm (%d solids); fan x %.1f..%.1f vs header pin tails |x| >= 11.07" % (
                  fan.bounding_box().min.Z, fan.bounding_box().min.Z - PB2_SWEPT_TOP, fan.bounding_box().min.Z - SOC['top'],
                  min(fan.distance_to(s) for s in near), len(near), fan.bounding_box().min.X, fan.bounding_box().max.X))
        print("fan x sleeve overlap %.4f mm3, gap to its locating tabs %.3f mm" % (
            (fan & parts['sleeve']).volume, min(fan.distance_to(t) for t in fan_tabs())))
        print("fan grille: %d holes, %.0f mm2 open" % (len(grille_holes()), len(grille_holes()) * math.pi * GRILLE['d'] ** 2 / 4))
    for k, v in parts.items():
        print(f"{k} is {len(v.solids())} solid(s)")
    return bad


def main():
    t = time.time()
    parts = {'sleeve': build_sleeve(), 'cap': build_cap()}
    if FAN_MODE:
        parts['fan'] = fan_body()
    for k, v in parts.items():
        b = v.bounding_box()
        print(f"{k:7s} volume {v.volume / 1000:6.2f} cm3  bbox {b.size.X:.1f} x {b.size.Y:.1f} x {b.size.Z:.1f}  "
              f"valid={v.is_valid}")
    print(f"built in {time.time() - t:.0f}s ({PROFILE}{' fan' if FAN_MODE else ''}); closed box {2 * XO:.1f} x {Y_R - Y_F:.1f} x {Z_T - Z_B:.1f} mm")
    if '--no-check' not in sys.argv:
        check(parts, load_board())
    sfx = SUFFIX
    ref = {k: parts.pop(k) for k in ('fan',) if k in parts}     # reference bodies: renders only, not printed
    stl_dir = os.path.join(OUT, 'stl' + sfx)
    os.makedirs(stl_dir, exist_ok=True)
    export_step(compound(parts.values()), os.path.join(OUT, f'enclosure_c{sfx}.step'))
    # print orientation: sleeve standing on its front face (walls and guides vertical, no supports for FDM),
    # cap on its outer face
    orient = {'sleeve': Rot(90, 0, 0), 'cap': Rot(-90, 0, 0)}
    for k, v in parts.items():
        p = orient[k] * v
        b = p.bounding_box()
        p = Pos(-(b.min.X + b.max.X) / 2, -(b.min.Y + b.max.Y) / 2, -b.min.Z) * p
        export_stl(p, os.path.join(stl_dir, f'{k}.stl'), tolerance=0.01, angular_tolerance=0.15)
    asm = os.path.join(HERE, '_asm', 'revc' + sfx)
    os.makedirs(asm, exist_ok=True)
    for k, v in parts.items():
        export_stl(v, os.path.join(asm, f'{k}.stl'), tolerance=0.01, angular_tolerance=0.15)
    export_stl(usb_plug(), os.path.join(asm, 'usb_plug.stl'), tolerance=0.01, angular_tolerance=0.15)
    for k, v in ref.items():
        export_stl(v, os.path.join(asm, f'{k}.stl'), tolerance=0.01, angular_tolerance=0.15)
    if not ref and os.path.exists(os.path.join(asm, 'fan.stl')):
        os.remove(os.path.join(asm, 'fan.stl'))
    dx, dz = dot_pos()
    json.dump(dict(dot=[dx, Y_F - DOT['proud'], dz], z_b=Z_B, z_t=Z_T, leds=[LEDWIN['left'], LEDWIN['right']] if LED_MODE else []), open(os.path.join(asm, 'meta.json'), 'w'))
    print("exported to", os.path.abspath(OUT))


if __name__ == '__main__':
    main()
