"""Rev D enclosure for "bosphorus bridge": the "dark bezel" box for the longer, flatter rev D stack, in the rev C design
language (warm-white body, dark second part, Rams dot grille, flexure user buttons, side vents, engraved name with the
orange dot, hidden screws from below). The four user LEDs show through a slot that takes four 1 mm optical fibres; the
other two LEDs glow through a dead-front window.

A white sleeve, closed at the rear. The stack slides in from the front, USB-C first, until the cape meets the rear wall.
A dark inset bezel round the jack closes the front and takes the two screws.

Frame (mm): the rev D KiCad export made with --user-origin 196.6x82.64mm, not turned over: on rev D every part and the
PocketBeagle sit on the cape's front side, so +Z is already "PocketBeagle on top".
  -Y = front (RJ45 face), +Y = rear (USB-C). cape z 0..1.51, PB2 board z 12.59..14.10, jack z 1.59..14.90.
For the PocketBeagle this is the rev C box frame moved by (-0.08, 0, +1.51).

  cadenv/bin/python enclosure_d.py [--profile=sls] [--no-check]

Outputs: ../cad/revd/enclosure_d[_sls].step (assembly, box frame), stl[_sls]/*.stl (print orientation),
summary[_sls].json; _asm/revd[_sls]/*.stl for render_d.py.

Chosen by the owner on 2026-12-24 (it was option D2 of three). The other two, D1 "long sleeve" and D3 "plinth", were
removed on 2026-12-25 at the owner's request.
"""
import json
import math
import os
import sys
import time

from build123d import (Align, Axis, Box, Compound, Cone, Cylinder, Plane, Pos, RectangleRounded, Rot, Solid, Text,
                       TextAlign, chamfer, export_step, export_stl, extrude, fillet, import_step)

HERE = os.path.dirname(os.path.abspath(__file__))
FONT = '/usr/share/fonts/TTF/DejaVuSans-Bold.ttf'
BOARD_STEP = os.path.join(HERE, 'board_revd.step')

PROFILES = {
    'fdm': dict(fit=0.25, slot=0.15, gy=0.15, jack=0.30, usb=(13.2, 7.2), btn_gap=0.25, btn_proud=0.0,
                plug=0.15, fibre=0.05, pilot=2.2, suffix=''),
    'sls': dict(fit=0.40, slot=0.30, gy=0.30, jack=0.45, usb=(13.4, 7.4), btn_gap=0.40, btn_proud=0.7,
                plug=0.25, fibre=0.10, pilot=2.2, suffix='_sls'),
}
PROFILE = next((a.split('=', 1)[1] for a in sys.argv if a.startswith('--profile=')), 'fdm')
DESIGN = 'bezel'             # the layout's name ("dark bezel"), recorded in summary.json
P = PROFILES[PROFILE]
SUFFIX = P['suffix']
OUT = os.path.join(HERE, '..', 'cad', 'revd')

# ---------------------------------------------------------------- board facts (rev D, probed on board_revd.step)
CAPE_X, CAPE_Y, CAPE_R = (-17.6424, 17.65), (-45.1325, 27.64), 10.25      # Edge.Cuts; corner arcs R10.25
CAPE_C = ((CAPE_X[0] + CAPE_X[1]) / 2, (CAPE_Y[0] + CAPE_Y[1]) / 2)
CAPE_W, CAPE_L = CAPE_X[1] - CAPE_X[0], CAPE_Y[1] - CAPE_Y[0]             # 35.29 x 72.77
CAPE_HALF_W = 17.65
CAPE_Z = (0.0, 1.51)
PB2_Z = (12.59, 14.10)
J1_X, J1_Z, J1_FACE_Y = (-8.04, 7.96), (1.59, 14.90), -49.71              # magjack: on the cape, past the PB2's front edge
TAILS_Z = -1.91               # lowest solder tail under the cape (jack pins; header tails reach -1.41)
TAILS_X = 15.28               # header tails and bodies stay inside |x| <= this
PB2_TOP_PARTS = 17.30         # USB-C shell
USB_C, USB_MOUTH_Y = (-0.02, 15.71), 28.28
USB_OVERMOLD, USB_SHELL = (12.35, 6.5), (8.94, 3.17)
BUTTONS = ((-7.86, 16.83), (-7.86, 21.25))
BTN_SW_TOP, BTN_SW_TRAVEL = 16.60, 0.25
USER_LEDS_X, USER_LEDS_Y, LED_TOP = (-8.50, -7.58, -6.67, -5.76), (24.49, 25.50), 14.55   # four 0402s, 0.91 mm apart

# ---------------------------------------------------------------- envelope
WALL, CAP_T = 1.6, 2.0             # CAP_T: the rear wall
FIT, SLOT, GY = P['fit'], P['slot'], P['gy']
XI = CAPE_HALF_W + FIT
XO = XI + WALL
Z_T = 21.8                                # as rev C: 2.5 mm of wall above the USB-C opening
Z_IT = Z_T - WALL
R_OUT, R_END, R_IN = 4.5, 1.5, 4.5 - WALL
Y_F = J1_FACE_Y                           # front face flush with the jack face
SEAM = 0.35
CLEAR_D, CSK_D = 2.8, 5.0
FLOOR, Z_IB = WALL, TAILS_Z - 0.35
Y_S = CAPE_Y[1] + GY                      # inside of the rear wall = rear stop of the cape
Y_BZ = CAPE_Y[0] - GY                     # bezel rear face = front stop of the cape
CHEEK = dict(x0=8.9, y1=-40.0, z1=11.0)
SCREW_LEN, SCREWS = 8, ((-13.8, -46.4), (13.8, -46.4))   # 1.5 mm of boss wall towards the cape's corner arc
Z_B = Z_IB - FLOOR
Y_R = Y_S + CAP_T

RIB_U = dict(x=TAILS_X + 0.6, z0=CAPE_Z[1] + SLOT, z1=CAPE_Z[1] + SLOT + 2.2)   # over the cape's long edges
RIB_L = dict(x=15.6, z0=Z_IB - 0.01, z1=CAPE_Z[0] - SLOT)                        # under them, outside the header tails

SURROUND_Y0, SURROUND_RIM, USB_LEADIN = 26.6, 1.5, 0.9
BTN = dict(pad_r=1.6, pad_dy=(-0.5, 0.3), arm_w=2.0, arm_t=1.0, root_x=-16.08, slot=0.5,
           cap_r=1.35, cap_h=0.7, cap_fillet=0.45, nub_r=0.8, web=0.8)
BTN_GAP, BTN_PROUD = P['btn_gap'], P['btn_proud']
LEDWIN = dict(skin=0.8, right=(11.12, 12.62, 22.6, 24.8))    # dead-front window over the two LEDs right of the USB-C
# The four user LEDs (user, 2026-12-25: "four small holes ... or something that makes sense because they are so close
# together"). They are 0.91 mm apart and 7.25 mm under the top surface: four holes would need 0.4 mm webs, and no printed
# wall fits between them. So: one open slot over the row, as wide as four 1 mm plastic optical fibres side by side.
# Each fibre stands over one LED and carries its light to the surface: four dots, 1 mm apart, seen from any side.
# Without fibres the LEDs can be seen through the slot from straight above. A guide under the ceiling keeps the fibres
# upright; it ends `gap` above the LEDs. The slot sits 0.15 behind the LED centres, so the wall towards the button
# keeps 0.8 mm.
FIBRE = dict(d=1.0, n=4, fit=P['fibre'], gap=0.75, xc=-7.13, yc=25.15, wall=0.8)
# the rev C lattice over the PocketBeagle (y -24.6..19.6) plus two rows towards the front (y -27.2, -29.8): they sit over
# the gap between the jack and the PocketBeagle, so warm air from the PHY area can rise straight out (user, 2026-12-24)
GRILLE = dict(cols=11, rows=20, pitch=2.6, d=1.6, yc=-5.1)
VENTS = dict(w=1.3, pitch=2.9, n=20, yc=-10.95, z=(4.9, 11.7))   # one row: the layer between the boards (PHY, DC/DC)
NAME = ('bosphorus', 'bridge')
NAME_SIZE, NAME_GAP, NAME_DEPTH, NAME_YC, NAME_MAXW = 4.4, 5.5, 0.5, -38.0, 27.0   # on the top deck over the jack
DOT = dict(x=12.6, r=2.0, proud=0.5, edge=0.35)
BRAND = 'kebag logic'
PA12 = 1.01      # g/cm3
MJF_RATE = 0.275  # $/g, JLC3DP MJF PA12 (Aug 2025 rate, same as the rev C estimate)

FEATS = {}       # part name -> bounding boxes of its inside features (for the fit check)


def box(x0, x1, y0, y1, z0, z1):
    return Pos((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2) * Box(abs(x1 - x0), abs(y1 - y0), abs(z1 - z0))


def cyl_z(r, x, y, z0, z1):
    return Pos(x, y, (z0 + z1) / 2) * Cylinder(r, z1 - z0)


def compound(shapes):
    return Compound(list(shapes))


def bb(s):
    b = s.bounding_box()
    return (b.min.X, b.min.Y, b.min.Z), (b.max.X, b.max.Y, b.max.Z)


def feat(part, solid):
    FEATS.setdefault(part, []).append(bb(solid))
    return solid


def rounded_block(y0, y1, end_edges):
    """Outer body between y0 and y1: long edges R_OUT, the end faces named in end_edges ('f', 'r') rounded R_END."""
    b = fillet(box(-XO, XO, y0, y1, Z_B, Z_T).edges().filter_by(Axis.Y), R_OUT)
    for side in end_edges:
        y = y0 if side == 'f' else y1
        b = fillet([e for e in b.edges() if abs(e.center().Y - y) < 1e-3], R_END)
    return b


def under_skin(t, y0, y1):
    """Everything more than t below the outer top surface, following the R_OUT round of the long top edges."""
    b = box(-XO + t, XO - t, y0, y1, Z_T - t - 2 * R_OUT, Z_T - t)
    return fillet([e for e in b.edges().filter_by(Axis.Y) if e.center().Z > Z_T - t - 1e-3], R_OUT - t)


def cape_keepout(grow, z0, z1):
    return extrude(Pos(CAPE_C[0], CAPE_C[1], z0) * RectangleRounded(CAPE_W + 2 * grow, CAPE_L + 2 * grow, CAPE_R + grow),
                   amount=z1 - z0)


def jack_corridor(c, y0, y1, z0=None, z1=None):
    return box(J1_X[0] - c, J1_X[1] + c, y0, y1, J1_Z[0] - c if z0 is None else z0, J1_Z[1] + c if z1 is None else z1)


def stadium_y(cx, cz, w, h, y0, y1):
    return fillet(box(cx - w / 2, cx + w / 2, y0, y1, cz - h / 2, cz + h / 2).edges().filter_by(Axis.Y), h / 2 - 0.05)


def countersunk(x, y):
    """Clearance hole and 90 degree countersink through the floor, from below."""
    return [cyl_z(CLEAR_D / 2, x, y, Z_B - 1, Z_IB + 1),
            Pos(x, y, Z_B - 0.01) * Cone(CSK_D / 2, 0.01, CSK_D / 2, align=(Align.CENTER, Align.CENTER, Align.MIN))]


# ================================================================ top deck: grille, buttons, LED windows, name, dot
def _tongue_plan(px, py, grow=0.0, root_extra=0.0):
    b, z0, z1 = BTN, Z_IT - 1, Z_T + 1
    hw = b['arm_w'] / 2 + grow
    return box(b['root_x'] - root_extra, px, py - hw, py + hw, z0, z1) + cyl_z(b['pad_r'] + grow, px, py, z0, z1)


def button_pads():
    return [(bx, by + dy) for (bx, by), dy in zip(BUTTONS, BTN['pad_dy'])]


def nubs():
    return [cyl_z(BTN['nub_r'], bx, by, BTN_SW_TOP + BTN_GAP, Z_IT + 0.01) for bx, by in BUTTONS]


def led_slot():
    """x0, x1, y0, y1 of the slot over the four user LEDs."""
    f = FIBRE
    hx, hy = f['n'] * f['d'] / 2 + f['fit'], f['d'] / 2 + f['fit']
    return f['xc'] - hx, f['xc'] + hx, f['yc'] - hy, f['yc'] + hy


def led_slot_cut():
    x0, x1, y0, y1 = led_slot()
    c = box(x0, x1, y0, y1, LED_TOP + 0.1, Z_T + 1)
    return fillet(c.edges().filter_by(Axis.Z), (y1 - y0) / 2 - 0.01)


def led_guide():
    """The block under the ceiling that the LED slot runs through, down to FIBRE['gap'] above the LEDs. Behind the slot
    it is solid up to the rear wall. Next to the USB-C shell it stays above the shell: there the slot's right end is open.
    FDM: no wall in front of the slot (it would print as a roof with nothing under it); the fibres lean on the rear face."""
    x0, x1, y0, y1 = led_slot()
    w, r, z0, z1 = FIBRE['wall'], (y1 - y0) / 2, LED_TOP + FIBRE['gap'], Z_IT + 0.01
    g = box(x0 - w, x1 + w, y0 - w, Y_S + 0.01, z0, z1)
    g -= box(x1 - r, x1 + w + 1, y0 - w - 1, Y_S + 1, z0 - 1, PB2_TOP_PARTS + P['jack'])
    if PROFILE == 'fdm':
        g -= box(x0 + r, x1 + w + 1, y0 - w - 1, FIBRE['yc'], z0 - 1, z1 + 1)
    return g


def fibres():
    """The four optical fibres as fitted: top ends flush with the top surface, bottom ends flush with the guide."""
    f = FIBRE
    return [cyl_z(f['d'] / 2, f['xc'] + (k - (f['n'] - 1) / 2) * f['d'], f['yc'], LED_TOP + f['gap'], Z_T)
            for k in range(f['n'])]


def name_faces():
    def lines(size):
        return [list(Text(t, font_size=size, font_path=FONT, text_align=(TextAlign.LEFT, TextAlign.BOTTOM)).faces())
                for t in NAME]
    k = min(1.0, NAME_MAXW / max(Compound(t).bounding_box().size.X for t in lines(NAME_SIZE)))   # stay on the flat top
    faces = []
    for li, t in enumerate(lines(NAME_SIZE * k)):
        b = Compound(t).bounding_box()
        cx, cy = (b.min.X + b.max.X) / 2, (b.min.Y + b.max.Y) / 2
        yc = NAME_YC + (0.5 - li) * NAME_GAP * k
        faces += [Pos(-cx, yc - cy, Z_T + 0.2) * f for f in t]
    return faces, k


def dot_pos():
    return DOT['x'], NAME_YC - 0.5 * NAME_GAP


def top_deck(s, part):
    """Everything on the top face, as on rev C; the name moves here from the front, onto the deck over the jack."""
    pads = button_pads()
    zone = compound(_tongue_plan(px, py, grow=BTN['slot'] + BTN['web'] + GRILLE['d'] / 2) for px, py in pads)
    g = GRILLE
    y0, x0 = g['yc'] - (g['rows'] - 1) * g['pitch'] / 2, -(g['cols'] - 1) * g['pitch'] / 2
    holes = []
    for i in range(g['cols']):
        for j in range(g['rows']):
            h = cyl_z(g['d'] / 2, x0 + i * g['pitch'], y0 + j * g['pitch'], Z_IT - 0.5, Z_T + 1)
            if (h & zone).volume < 1e-6:
                holes.append(h)
    s -= compound(holes)
    b, ceil, top = BTN, Z_IT, Z_T
    for (bx, by), (px, py) in zip(BUTTONS, pads):
        s -= _tongue_plan(px, py, grow=b['slot']) - _tongue_plan(px, py, root_extra=1.0)
        hw = b['arm_w'] / 2 + b['slot']
        # the pocket that thins the arm. Its root end is under the rounded top edge: clip it there, so the arm stays
        # arm_t thick all the way (a plain box left 0.73 mm at the root, as on rev C)
        # With a flush cap (FDM) the pocket must stop before the cap's well, or the two leave a 0.3 mm neck between
        # the arm and the pad.
        x1 = px - b['pad_r'] + 0.2 if BTN_PROUD > 0 else px - b['pad_r'] - 0.2
        s -= box(b['root_x'] - 0.5, x1, py - hw, py + hw, ceil - 1, top - b['arm_t']) & \
            under_skin(b['arm_t'], py - hw - 1, py + hw + 1)
        if BTN_PROUD > 0:
            cap = cyl_z(b['cap_r'], px, py, top - 0.01, top + BTN_PROUD)
            s += fillet(cap.edges().sort_by(Axis.Z)[-1:], min(b['cap_fillet'], BTN_PROUD - 0.05))
        else:
            s -= cyl_z(b['pad_r'] + 0.01, px, py, top - b['cap_h'], top + 1)
            cap = cyl_z(b['cap_r'], px, py, top - b['cap_h'] - 0.01, top)
            s += fillet(cap.edges().sort_by(Axis.Z)[-1:], b['cap_fillet'])
    for n in nubs():
        s += n
    s += led_guide()
    s -= led_slot_cut()
    x0_, x1_, y0_, y1_ = LEDWIN['right']
    c = box(x0_, x1_, y0_, y1_, Z_IT - 0.01, Z_T - LEDWIN['skin'])
    s -= fillet(c.edges().filter_by(Axis.Z), min(x1_ - x0_, y1_ - y0_) / 2 - 0.05)
    faces, _ = name_faces()
    s -= compound(extrude(f, amount=NAME_DEPTH + 0.2, dir=(0, 0, -1)) for f in faces)
    dx, dy = dot_pos()
    dot = cyl_z(DOT['r'], dx, dy, Z_T - 0.3, Z_T + DOT['proud'])
    s += fillet(dot.edges().sort_by(Axis.Z)[-1:], DOT['edge'])
    return s


def top_inside(part):
    """The ceiling features a board can touch (for the fit check body)."""
    solids = nubs() + [led_guide()]
    for q in solids:
        feat(part, q)
    FEATS[part].append(((-12.1, 10, BTN_SW_TOP - 0.5), (0, 26, Z_IT)))
    return solids


# Slits in the rear wall under the USB-C opening (user, 2026-12-24). The two header rows make a channel between
# the boards (|x| < 10.1, clear from the PHY to the rear wall) that was a dead end; these open its rear end. In z they
# start above the cape and stop below the PocketBeagle's microSD socket (9.58), so the band under the USB-C opening stays
# solid for a card slot later. The cape still meets solid wall (z 0..1.51).
REAR_VENTS = dict(w=1.3, pitch=2.9, n=7, xc=USB_C[0], z=(3.0, 8.5))


def rear_vents(y_in, y_out):
    v = REAR_VENTS
    cuts = []
    for k in range(v['n']):
        x = v['xc'] + (k - (v['n'] - 1) / 2) * v['pitch']
        c = box(x - v['w'] / 2, x + v['w'] / 2, y_in - 1.0, y_out + 1.0, *v['z'])
        cuts.append(fillet(c.edges().filter_by(Axis.Y), v['w'] / 2 - 0.01))
    return compound(cuts)


def side_vents(s):
    v = VENTS
    cuts = []
    for k in range(v['n']):
        y = v['yc'] + (k - (v['n'] - 1) / 2) * v['pitch']
        for sx in (1, -1):
            c = box(sx * (XI - 1.0), sx * (XO + 1.0), y - v['w'] / 2, y + v['w'] / 2, *v['z'])
            cuts.append(fillet(c.edges().filter_by(Axis.X), v['w'] / 2 - 0.01))
    return s - compound(cuts)


def brand_cut():
    yc = (Y_F + Y_R) / 2
    t = Plane(origin=(0, yc, Z_B - 0.2), x_dir=(-1, 0, 0), z_dir=(0, 0, -1)) * \
        Text(BRAND, font_size=4.0, font_path=FONT, align=(Align.CENTER, Align.CENTER))
    return extrude(t, amount=0.5, dir=(0, 0, 1))


def side_ribs(part, y0, y1, lead_in=0.0):
    """Board guides, constant along y: the cape's long edges run in a slot between two ribs on each side wall.
    lead_in: 45 degree chamfer on the slot mouth at y0, so the cape finds the slot when it comes in from the front."""
    out = []
    for sx in (1, -1):
        for r, z_slot in ((RIB_U, RIB_U['z0']), (RIB_L, RIB_L['z1'])):
            rib = box(sx * r['x'], sx * (XI + 0.5), y0, y1, r['z0'], r['z1'])
            if lead_in:
                d = lead_in * math.sqrt(2)
                rib -= Pos(sx * (r['x'] + XI + 0.5) / 2, y0, z_slot) * Rot(45, 0, 0) * Box(XI + 1.5 - r['x'], d, d)
            out.append(feat(part, rib))
    return out


def usb_port(part, y_in, y_out, surround, name=None):
    """USB-C opening in the wall between y_in and y_out, in the rev C order: cut the opening, add the port surround
    (its collar reaches into the opening as far as the receptacle mouth), then cut the 45 degree lead-in."""
    w, h = P['usb']
    part -= stadium_y(USB_C[0], USB_C[1], w, h, y_in - 1, y_out + 1)
    if surround:      # an arch that hugs the receptacle shell above the PB2 board
        sw, sh = USB_SHELL[0] + 2 * P['jack'], USB_SHELL[1] + 2 * P['jack']
        z_arch = PB2_Z[1] + SLOT + 0.15
        clip = box(-20, 20, SURROUND_Y0 - 1, y_out, z_arch, Z_IT - 0.2)
        rim = stadium_y(USB_C[0], USB_C[1], w + 2 * SURROUND_RIM, h + 2 * SURROUND_RIM, SURROUND_Y0, y_in + 0.01) & clip
        plug_in = stadium_y(USB_C[0], USB_C[1], w + 0.2, h + 0.2, SURROUND_Y0, USB_MOUTH_Y) & clip
        arch = (rim + plug_in) - stadium_y(USB_C[0], USB_C[1], sw, sh, SURROUND_Y0 - 1, USB_MOUTH_Y + 1)
        part += feat(name, arch) if name else arch
    L = USB_LEADIN + 0.02
    face = Plane(origin=(USB_C[0], y_out + 0.02, USB_C[1]), x_dir=(1, 0, 0), z_dir=(0, -1, 0)) * \
        RectangleRounded(w + 2 * L, h + 2 * L, (h + 2 * L) / 2 - 0.02)
    return part - extrude(face, amount=L, taper=45)


def usb_plug():
    w, h = USB_OVERMOLD
    om = box(USB_C[0] - w / 2, USB_C[0] + w / 2, USB_MOUTH_Y, USB_MOUTH_Y + 15, USB_C[1] - h / 2, USB_C[1] + h / 2)
    return fillet(om.edges().filter_by(Axis.Y), h / 2 - 0.01)


def _on_outer_ring(e):
    """True for the edges of an end face that lie on the outside of the box (not round the cavity or a window)."""
    b = e.bounding_box()
    return max(abs(b.min.X), abs(b.max.X)) > XO - 1e-3 or b.min.Z < Z_B + 1e-3 or b.max.Z > Z_T - 1e-3


def finish(core, part, extra_cuts=()):
    """core = the body a board can collide with; returns (final printed part, check body)."""
    inside = top_inside(part)
    check_body = core + compound(inside)
    s = side_vents(core)
    s = top_deck(s, part)
    for c in extra_cuts:
        s -= c
    return s, check_body


# ================================================================ the two parts
def build():
    outer = rounded_block(Y_F, Y_R, 'r')
    cav = fillet(box(-XI, XI, Y_F - 1, Y_S, Z_IB, Z_IT).edges().filter_by(Axis.Y), R_IN)
    s = outer - cav
    for r in side_ribs('sleeve', CHEEK['y1'] + 0.4, Y_S + 0.01, lead_in=0.8):
        s += r
    s = s & outer
    s = usb_port(s, Y_S, Y_R, surround=True, name='sleeve')      # the rear wall is part of the sleeve
    for x, y in SCREWS:
        for c in countersunk(x, y):
            s -= c
    try:      # soften the open front rim
        s = fillet([e for e in s.edges() if abs(e.center().Y - Y_F) < 1e-3 and _on_outer_ring(e)], 0.5)
    except Exception as ex:
        print("front rim fillet skipped:", ex)
    s, body = finish(s, 'sleeve', [brand_cut(), rear_vents(Y_S, Y_R)])

    # the bezel: a plug in the front opening, flush with the rim and with the jack face
    g = P['plug']
    prism = lambda y0, y1: fillet(box(-XI + g, XI - g, y0, y1, Z_IB + g, Z_IT - g).edges().filter_by(Axis.Y), R_IN - g)
    b = prism(Y_F, Y_BZ)
    long_prism = prism(Y_F, CHEEK['y1'])
    keep = cape_keepout(GY, -10, 30)
    for sx in (1, -1):    # cheeks beside the jack, in the corners the cape's front arcs leave free: they take the screws
        blk = box(sx * CHEEK['x0'], sx * (XI + 1), Y_BZ - 0.01, CHEEK['y1'], Z_IB + g, CHEEK['z1']) - keep
        b += feat('bezel', blk & long_prism)
    b -= jack_corridor(P['jack'], Y_F - 1, Y_BZ + 1)
    for x, y in SCREWS:
        b -= cyl_z(P['pilot'] / 2, x, y, Z_IB - 1, Z_B + SCREW_LEN + 1.5)
    try:      # V-groove against the rim, and a lead-in round the jack window
        b = chamfer([e for e in b.edges() if abs(e.center().Y - Y_F) < 1e-3], SEAM)
    except Exception as ex:
        print("bezel chamfer skipped:", ex)
    return {'sleeve': s, 'bezel': b}, {'sleeve': body, 'bezel': b}


# ================================================================ checks
def load_board():
    t = time.time()
    board = import_step(BOARD_STEP)
    solids = list(board.solids())
    pb2 = [sh for sh in board.shells() if (lambda q: q.size.X > 30 and q.size.Y > 50 and q.size.Z > 1.2 and
                                           12.3 < q.min.Z < 12.9)(sh.bounding_box())]
    pb2_solid = None
    if pb2:
        try:
            pb2_solid = Solid(pb2[0])
            if pb2_solid.volume > 2000:
                solids.append(pb2_solid)
        except Exception as ex:
            print("PB2 board shell not made solid:", ex)
    print(f"board: {len(solids)} solids (PB2 board {'included' if pb2_solid is not None else 'MISSING'}), "
          f"loaded in {time.time() - t:.0f}s")
    return solids, pb2_solid


def overlap(a, b, tol=0.01):
    return all(a[0][i] < b[1][i] - tol and b[0][i] < a[1][i] - tol for i in range(3))


def inside(a, lo, hi):
    return all(lo[i] < a[0][i] and a[1][i] < hi[i] for i in range(3))


def must_test(q, cav, feats):
    if cav is None or not inside(q, *cav):
        return True
    if any(overlap(q, f) for f in feats):
        return True
    if max(abs(q[0][0]), abs(q[1][0])) > XI - R_IN and (q[1][2] > Z_IT - R_IN or q[0][2] < Z_IB + R_IN):
        return True     # reaches a rounded corner of the cavity
    return False


def shift(q, d):
    return tuple(tuple(q[k][i] + d[i] for i in range(3)) for k in range(2))


def check(bodies, solids, pb2):
    BIG = 500.0
    sbbs = [bb(s) for s in solids]
    main = 'sleeve'
    cav = ((-XI + 0.01, Y_F - 5, Z_IB + 0.01), (XI - 0.01, Y_S - 0.01, Z_IT - 0.01))
    sweep, cav_open = (0, -1, 0), ((-XI + 0.01, -BIG, Z_IB + 0.01), (XI - 0.01, Y_S - 0.01, Z_IT - 0.01))
    res = dict(static={}, sweep=0)
    bad = 0
    for name, part in bodies.items():
        pbb, n, hits = bb(part), 0, []
        for s, q in zip(solids, sbbs):
            if not overlap(pbb, q) or not must_test(q, cav if name == main else None, FEATS.get(name, [])):
                continue
            n += 1
            v = (part & s).volume
            if v > 1e-3:
                hits.append((round(v, 4), [round(c, 2) for c in q[0]], [round(c, 2) for c in q[1]]))
        print(f"{name:7s}: {n:4d} board solids tested, {len(hits)} interfering")
        for h in hits[:12]:
            print("    ", h)
        res['static'][name] = len(hits)
        bad += len(hits)
    names = list(bodies)
    print("%s x %s overlap %.4f mm3" % (names[0], names[1], (bodies[names[0]] & bodies[names[1]]).volume))

    # assembly sweep: move the stack out along the way it goes in, and look for collisions with the main part
    body, mbb, worst = bodies[main], bb(bodies[main]), []
    steps = [2.0 * k for k in range(1, 42)]
    for d in steps:
        v3 = tuple(c * d for c in sweep)
        for s, q in zip(solids, sbbs):
            m = shift(q, v3)
            if not overlap(m, mbb) or not must_test(m, cav_open, FEATS.get(main, [])):
                continue
            v = (body & Pos(*v3) * s).volume
            if v > 1e-3:
                worst.append((d, round(v, 3), [round(c, 1) for c in m[0]], [round(c, 1) for c in m[1]]))
    print(f"assembly sweep (stack moved {steps[0]:.0f}..{steps[-1]:.0f} mm out of the front): {len(worst)} collisions")
    for w in worst[:12]:
        print("    ", w)
    res['sweep'] = len(worst)
    bad += len(worst)

    cape = max(solids, key=lambda s: s.volume if (lambda q: q.size.Z < 2 and q.size.X > 30 and q.min.Z < 0.5)(s.bounding_box()) else 0)
    j1 = max((s for s in solids if s.bounding_box().min.Y < -45.5), key=lambda s: s.volume)
    gaps = {}
    for name, part in bodies.items():
        gaps[f'{name}-cape'] = round(part.distance_to(cape), 3)
        gaps[f'{name}-jack'] = round(part.distance_to(j1), 3)
        if pb2 is not None:
            gaps[f'{name}-PB2'] = round(part.distance_to(pb2), 3)
    print("gaps:", ", ".join(f"{k} {v:.3f}" for k, v in gaps.items()))
    res['gaps'] = gaps
    plug = usb_plug()
    port = bodies[main]
    res['usb_overlap'] = round((port & plug).volume, 4)
    res['usb_side'] = round(port.distance_to(Pos(0, 0.8, 0) * plug), 3)
    print("USB-C plug (12.35 x 6.5, mated): overlap %.4f mm3, sideways clearance %.3f mm; mouth %.2f mm inside the rear face"
          % (res['usb_overlap'], res['usb_side'], Y_R - USB_MOUTH_Y))
    for k, (bx, by) in enumerate(BUTTONS):
        sw = [s for s, q in zip(solids, sbbs) if abs((q[0][0] + q[1][0]) / 2 - bx) < 3 and abs((q[0][1] + q[1][1]) / 2 - by) < 2.5
              and q[1][2] > 16.0]
        nub = cyl_z(BTN['nub_r'], bx, by, BTN_SW_TOP + BTN_GAP, Z_IT)
        gap = min(nub.distance_to(s) for s in sw) if sw else -1
        res[f'button{k}'] = round(gap, 3)
        print("button %d: nub gap to its switch %.3f mm (%d solids)" % (k, gap, len(sw)))
    sx0, sx1, sy0, sy1 = led_slot()
    for k, (x0, x1, y0, y1) in (('left', (sx0, sx1, USER_LEDS_Y[0], USER_LEDS_Y[1])), ('right', LEDWIN['right'])):
        leds = [q for q in sbbs if 14.5 < q[1][2] < 14.6 and x0 < (q[0][0] + q[1][0]) / 2 < x1 and y0 < (q[0][1] + q[1][1]) / 2 < y1]
        print("LED %s: %d LED bodies under it" % ('slot' if k == 'left' else 'window right', len(leds)))
        res[f'leds_{k}'] = len(leds)
    # the four fibres: each over its own LED, clear of the board, and never lower than the guide (so the sweep covers them)
    user = sorted((s for s, q in zip(solids, sbbs) if 14.5 < q[1][2] < 14.6 and sx0 < (q[0][0] + q[1][0]) / 2 < sx1
                   and USER_LEDS_Y[0] - 0.1 < (q[0][1] + q[1][1]) / 2 < USER_LEDS_Y[1] + 0.1), key=lambda s: s.bounding_box().min.X)
    fb = fibres()
    off = [round(f.bounding_box().center().X - u.bounding_box().center().X, 3) for f, u in zip(fb, user)]
    gap = min(f.distance_to(u) for f, u in zip(fb, user)) if len(user) == len(fb) else -1
    hit = sum((f & s).volume for f in fb for s, q in zip(solids, sbbs) if overlap(bb(f), q))
    res['fibres'] = dict(gap=round(gap, 3), x_offset=off, overlap=round(hit, 4),
                         guide_gap=round(min(led_guide().distance_to(u) for u in user), 3) if user else -1)
    print("fibres: %d over %d LEDs, sideways offset %s mm, %.3f mm above them (guide %.3f), overlap with the board %.4f mm3"
          % (len(fb), len(user), off, gap, res['fibres']['guide_gap'], hit))
    bad += (len(user) != len(fb)) + (hit > 1e-3)
    res['bad'] = bad
    return res


def main():
    t = time.time()
    parts, bodies = build()
    summary = dict(concept=DESIGN, profile=PROFILE, size=[round(2 * XO, 1), round(Y_R - Y_F, 1), round(Z_T - Z_B, 1)],
                   screws=f"{len(SCREWS)} x M2.5 x {SCREW_LEN} countersunk", parts={})
    for k, v in parts.items():
        b = v.bounding_box()
        vol = v.volume / 1000
        summary['parts'][k] = dict(cm3=round(vol, 2), g=round(vol * PA12, 1), solids=len(v.solids()), valid=bool(v.is_valid))
        print(f"{k:7s} volume {vol:6.2f} cm3  bbox {b.size.X:.1f} x {b.size.Y:.1f} x {b.size.Z:.1f}  "
              f"solids={len(v.solids())} valid={v.is_valid}")
    tot = sum(p['cm3'] for p in summary['parts'].values())
    summary['fibres'] = dict(n=FIBRE['n'], d=FIBRE['d'], length=round(Z_T - LED_TOP - FIBRE['gap'], 2), slot=[round(v, 2) for v in led_slot()])
    summary.update(cm3=round(tot, 1), g=round(tot * PA12, 1), usd_mjf=round(tot * PA12 * MJF_RATE, 2),
                   name_scale=round(name_faces()[1], 3))
    print(f"built in {time.time() - t:.0f}s ({DESIGN}, {PROFILE}); closed box {summary['size'][0]} x {summary['size'][1]} x "
          f"{summary['size'][2]} mm; {tot:.1f} cm3, about {tot * PA12:.1f} g, ${summary['usd_mjf']:.2f} in MJF PA12")
    if '--no-check' not in sys.argv:
        solids, pb2 = load_board()
        summary['check'] = check(bodies, solids, pb2)
        print("RESULT:", "0 interferences" if summary['check']['bad'] == 0 else f"{summary['check']['bad']} PROBLEMS")
    os.makedirs(OUT, exist_ok=True)
    export_step(compound(parts.values()), os.path.join(OUT, f'enclosure_d{SUFFIX}.step'))
    json.dump(summary, open(os.path.join(OUT, f'summary{SUFFIX}.json'), 'w'), indent=1)
    # print orientation: the sleeve stands on its closed rear wall, open end up (walls, ribs and slots vertical), the
    # bezel lies on its front face
    orient = {'sleeve': Rot(-90, 0, 0), 'bezel': Rot(90, 0, 0)}
    stl_dir = os.path.join(OUT, 'stl' + SUFFIX)
    os.makedirs(stl_dir, exist_ok=True)
    for k, v in parts.items():
        q = orient[k] * v
        b = q.bounding_box()
        q = Pos(-(b.min.X + b.max.X) / 2, -(b.min.Y + b.max.Y) / 2, -b.min.Z) * q
        export_stl(q, os.path.join(stl_dir, f'{k}.stl'), tolerance=0.01, angular_tolerance=0.15)
    asm = os.path.join(HERE, '_asm', f'revd{SUFFIX}')
    os.makedirs(asm, exist_ok=True)
    for k, v in parts.items():
        export_stl(v, os.path.join(asm, f'{k}.stl'), tolerance=0.01, angular_tolerance=0.15)
    export_stl(usb_plug(), os.path.join(asm, 'usb_plug.stl'), tolerance=0.01, angular_tolerance=0.15)
    export_stl(compound(fibres()), os.path.join(asm, 'fibres.stl'), tolerance=0.01, angular_tolerance=0.15)
    dx, dy = dot_pos()
    json.dump(dict(concept=DESIGN, parts=list(parts), dark='bezel', dot=[dx, dy, Z_T + DOT['proud']], z_b=Z_B, z_t=Z_T,
                   y_f=Y_F, y_r=Y_R, leds=[list(led_slot()), LEDWIN['right']], screws=[list(s) for s in SCREWS],
                   screw_len=SCREW_LEN), open(os.path.join(asm, 'meta.json'), 'w'))
    print("exported to", os.path.abspath(OUT))


if __name__ == '__main__':
    main()
