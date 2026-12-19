"""Three ways to reach the PB2's two user buttons through the lid (exploration, not part of the main model).

  cadenv/bin/python user_buttons_options.py     # writes _asm/btn/<variant>_*.stl for render_buttons.py

Button centres measured in board.glb: two SW_4P top-push switches, 4.6 x 3.2 mm, top at z 16.60.
"""
import os

from build123d import Box, Cylinder, Pos, export_stl, fillet, Axis

import enclosure_b as e

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, '_asm', 'btn')
BUTTONS = ((-7.86, 16.84), (-7.86, 21.26))
SW_TOP = 16.60
CEIL, TOP = e.Z_T - e.WALL, e.Z_T                      # lid underside / top surface


def cyl(r, x, y, z0, z1):
    return Pos(x, y, (z0 + z1) / 2) * Cylinder(r, z1 - z0)


def grille_holes():
    g = e.GRILLE
    y0 = e.YC - (g['rows'] - 1) * g['pitch'] / 2
    x0 = -(g['cols'] - 1) * g['pitch'] / 2
    return [(x0 + i * g['pitch'], y0 + j * g['pitch']) for i in range(g['cols']) for j in range(g['rows'])]


def plug_holes(shell, radius):
    """Fill the grille holes within `radius` of a button so the button gets a clean patch of lid."""
    r = e.GRILLE['d'] / 2 + 0.02
    plugs = [cyl(r, hx, hy, CEIL, TOP) for hx, hy in grille_holes()
             if any((hx - bx) ** 2 + (hy - by) ** 2 < radius ** 2 for bx, by in BUTTONS)]
    for p in plugs:
        shell += p
    return shell


def flexure(shell):
    """1. A round pad cut free by a C-slot, hinged on its left, thinned to 1.2 mm, with a nub over the switch.
    The switches are only 4.42 mm apart, so the pads (Ø3.2) sit 0.5 mm apart from the switch centres, leaving a
    1 mm web between the slots; each nub stays exactly over its switch."""
    shell = plug_holes(shell, 3.9)
    for (bx, by), dy in zip(BUTTONS, (-0.5, 0.5)):
        px, py = bx, by + dy
        slot = cyl(2.2, px, py, CEIL - 1, TOP + 1) - cyl(1.6, px, py, CEIL - 2, TOP + 2)
        slot -= Pos(px - 2.1, py, (CEIL + TOP) / 2) * Box(1.4, 2.0, 6)          # the hinge bridge stays
        shell -= slot
        shell -= cyl(2.2, px, py, CEIL - 1, TOP - 1.2) + Pos(px - 2.0, py, CEIL) * Box(1.8, 2.0, 2.4)
        shell += cyl(0.8, bx, by, SW_TOP + 0.3, TOP - 1.15)                     # nub, 0.3 mm above the switch
    return shell, []


def plungers(shell):
    """2. A Ø2.6 cap 0.3 mm proud, stem through a Ø2.9 hole, collar under the lid so it can't fall out."""
    shell = plug_holes(shell, 3.2)
    parts = []
    for bx, by in BUTTONS:
        shell -= cyl(1.45, bx, by, CEIL - 1, TOP + 1)
        cap = cyl(1.3, bx, by, CEIL - 0.2, TOP + 0.3)
        cap = fillet(cap.edges().sort_by(Axis.Z)[-1:], 0.25)
        p = cap + cyl(1.9, bx, by, CEIL - 0.8, CEIL - 0.2) + cyl(0.8, bx, by, SW_TOP + 0.05, CEIL - 0.8)
        parts.append(p)
    return shell, parts


def pinholes(shell):
    """3. A Ø1.2 hole above each switch, for a paperclip."""
    shell = plug_holes(shell, 2.0)
    for bx, by in BUTTONS:
        shell -= cyl(0.6, bx, by, CEIL - 1, TOP + 1)
    clip = cyl(0.45, BUTTONS[0][0], BUTTONS[0][1], SW_TOP, TOP + 9)            # a paperclip pressing button A
    return shell, [clip]


def main():
    os.makedirs(OUT, exist_ok=True)
    base_shell = e.build_shell()
    for name, fn in (('flexure', flexure), ('plungers', plungers), ('pinholes', pinholes)):
        shell, extra = fn(base_shell)
        print(f"{name:9s} shell valid={shell.is_valid}, {len(extra)} extra part(s)")
        export_stl(shell, os.path.join(OUT, f'{name}_shell.stl'), tolerance=0.01, angular_tolerance=0.15)
        for i, p in enumerate(extra):
            export_stl(p, os.path.join(OUT, f'{name}_part{i}.stl'), tolerance=0.01, angular_tolerance=0.15)


if __name__ == '__main__':
    main()
