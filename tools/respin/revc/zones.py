"""Reshape the ground and chassis pours for the rev C jack position (zone outlines only, one undo step), then refill.
The chassis pour holds the two shield tabs and pin 10; ground keeps ISO mm away from it on every layer and
surrounds it, so the LED pins and the two clock lanes east of the shield tab stay over ground."""
import sys
from kipy import KiCad
from kipy.geometry import PolyLine, PolyLineNode

NM = lambda mm: int(round(mm * 1e6))
BOARD = [(178.5, 54.5), (214.7, 54.5), (214.7, 110.8), (178.5, 110.8)]
CHASSIS = [(187.4, 99.9), (201.3, 99.9), (201.3, 96.75), (205.6, 96.75), (205.6, 106.3), (187.4, 106.3)]
ISO = 0.6
VOID = [(187.4 - ISO, 99.9 - ISO), (201.3 - ISO, 99.9 - ISO), (201.3 - ISO, 96.75 - ISO), (205.6 + ISO, 96.75 - ISO),
        (205.6 + ISO, 106.3 + ISO), (187.4 - ISO, 106.3 + ISO)]


def line(pts):
    p = PolyLine()
    for x, y in pts:
        p.append(PolyLineNode.from_xy(NM(x), NM(y)))
    p.closed = True
    return p


def shape(z, pts, hole=None):
    o = z.outline
    o.outline = line(pts)
    for h in list(o.holes):
        o.remove_hole(h)
    if hole:
        o.add_hole(line(hole))


def show(b):
    for z in b.get_zones():
        o = z.outline
        print(f"  {z.name:12s} {len(o.outline.nodes):2d} points, {len(o.holes)} holes, filled={z.filled}",
              [(n.point.x / 1e6, n.point.y / 1e6) for n in o.outline.nodes][:6])


if __name__ == '__main__':
    b = KiCad(socket_path='ipc:///tmp/kicad/api.sock').get_board()
    assert b.name == 'pocketbeagle2_ethernet_cap.kicad_pcb', b.name
    zs = list(b.get_zones())
    assert sorted(z.name for z in zs) == sorted([f'{n}_{l}' for n in ('GND', 'CHASSIS') for l in ('F', 'B', 'In1', 'In2')]), [z.name for z in zs]
    if '--show' in sys.argv:
        show(b); sys.exit(0)
    if '--refill' not in sys.argv:
        for z in zs:
            if z.name.startswith('GND'):
                shape(z, BOARD, VOID)
            else:
                shape(z, CHASSIS)
        c = b.begin_commit()
        try:
            b.update_items(zs)
            b.push_commit(c, 'Rev C: ground and chassis pour outlines for the new jack position')
        except Exception:
            b.drop_commit(c)
            raise
    b.refill_zones(block=True, max_poll_seconds=120)
    show(b)
