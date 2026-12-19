"""Rev C silkscreen (through the KiCad IPC API; --apply writes, one undo step per stage).
1. The P1/P2 header labels and pin numbers move to the reversed headers (mirror about the board centre line).
2. Every reference on the front goes to the nearest free spot around its part: clear of pads, vias, other silkscreen,
   the board edge and the area the jack covers. A reference is hidden only when nothing fits within 3.5 mm."""
import sys, os, math
HERE = os.path.dirname(os.path.abspath(__file__))
for _p in (os.path.join(HERE, '..'), os.path.join(HERE, '..', 'topside')):
    if _p not in sys.path:
        sys.path.insert(0, _p)
from kipy import KiCad
from kipy.geometry import Vector2
from kipy.proto.board.board_types_pb2 import BoardLayer as L
from shapely.geometry import Point
from shapely.ops import unary_union
from model import load
from crtyd import load_crtyd, placed
import silk_place as sp

CX = 196.56
NM = lambda v: int(round(v * 1e6))


def mirror_labels(b, apply):
    """rev B labels sit at the rev B header sides; P1 is now the east header"""
    txt = [t for t in b.get_text() if hasattr(t, 'value')]
    p1 = [t for t in txt if t.value == 'P1' and t.layer == L.BL_F_SilkS][0]
    if p1.position.x / 1e6 > CX:
        print('header labels already on the rev C sides')
        return
    for t in txt:
        t.position = Vector2.from_xy(NM(2 * CX - t.position.x / 1e6), t.position.y)
    print('header labels to mirror:', len(txt))
    if apply:
        c = b.begin_commit(); b.update_items(txt); b.push_commit(c, 'Rev C silkscreen: header labels follow the reversed headers')


def main(apply):
    b = KiCad(socket_path='ipc:///tmp/kicad/api.sock').get_board()
    assert b.name == 'pocketbeagle2_ethernet_cap.kicad_pcb', b.name
    mirror_labels(b, apply)
    pads, fps, tracks = load()
    cr = load_crtyd()
    gfx = sp.silk_graphics()
    vias = [Point(t['x'], t['y']).buffer(t['d'] / 2) for t in tracks if t['kind'] == 'via']
    GAP = sp.GAP
    blk = {}
    for layer, cu in (('F.SilkS', 'F.Cu'), ('B.SilkS', 'B.Cu')):
        obs = [p.poly for p in pads if cu in p.layers] + vias
        blk[layer] = unary_union(obs).buffer(GAP).union(unary_union(gfx[layer]).buffer(GAP) if gfx[layer] else Point(-1e3, -1e3))
    blk['F.SilkS'] = blk['F.SilkS'].union(placed(cr['J1']))          # nothing readable under the jack
    done = {'F.SilkS': [], 'B.SilkS': []}

    def free(layer, g):
        return sp.EDGE.contains(g) and not g.intersects(blk[layer]) and all(not g.intersects(o) for o in done[layer])

    labels, to_fab = [], []
    for t in b.get_text():
        if not hasattr(t, 'value') or t.layer != L.BL_F_SilkS:
            continue
        x0, y0 = t.position.x / 1e6, t.position.y / 1e6
        best = None
        for r in (0.0, 0.3, 0.6, 0.9, 1.2, 1.6, 2.0, 2.5, 3.0, 3.5, 4.0, 5.0):
            for a in range(0, 360, 20):
                for ang in (0, 90):
                    x, y = x0 + r * math.cos(math.radians(a)), y0 + r * math.sin(math.radians(a))
                    g = sp.text_box(t.value, x, y, ang)
                    if free('F.SilkS', g):
                        best = (x, y, g, ang); break
                if best: break
            if best: break
        if best:
            done['F.SilkS'].append(best[2].buffer(GAP)); labels.append((t, best[0], best[1], best[3]))
        else:
            print('label without room -> F.Fab:', t.value, x0, y0); to_fab.append(t)
    footprints = list(b.get_footprints())
    back = ('U1', 'J2', 'J3')                                         # on the back: left where they are
    lname = lambda f: 'B.SilkS' if f.reference_field.text.layer == L.BL_B_SilkS else 'F.SilkS'
    footprints.sort(key=lambda f: -sum(1 for q in pads if math.dist(q.center, (f.position.x / 1e6, f.position.y / 1e6)) < 3))
    result, hidden = {}, []
    for f in footprints:
        ref = f.reference_field.text.value
        if ref in back or ref not in cr:
            continue
        layer = lname(f)
        x0, y0, x1, y1 = placed(cr[ref]).bounds
        cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
        best = None
        for ring in (0.05, 0.3, 0.6, 0.9, 1.3, 1.9, 2.5, 3.0, 3.5):
            for ang in (0, 90):
                s = sp.text_box(ref, 0, 0, ang); w, h = s.bounds[2] - s.bounds[0], s.bounds[3] - s.bounds[1]
                cands = []
                for i in range(9):
                    fx = x0 + (x1 - x0) * i / 8; fy = y0 + (y1 - y0) * i / 8
                    cands += [(fx, y0 - h / 2 - ring), (fx, y1 + h / 2 + ring), (x0 - w / 2 - ring, fy), (x1 + w / 2 + ring, fy)]
                for (x, y) in cands:
                    g = sp.text_box(ref, x, y, ang)
                    if free(layer, g):
                        d = math.dist((x, y), (cx, cy)) + (0 if ang == 0 else 0.3)
                        if best is None or d < best[0]:
                            best = (d, x, y, ang, g)
            if best: break
        if best:
            _, x, y, ang, g = best
            done[layer].append(g.buffer(GAP)); result[ref] = (x, y, ang)
        else:
            hidden.append(ref)
    print(f'placed {len(result)} references, hidden {len(hidden)}: {sorted(hidden)}; labels moved {len(labels)}')
    if not apply:
        return result, hidden
    upd = []
    for f in footprints:
        ref = f.reference_field.text.value
        if ref in result:
            x, y, ang = result[ref]
            tx = f.reference_field.text
            tx.position = Vector2.from_xy(NM(x), NM(y))
            tx.attributes.size = Vector2.from_xy(NM(sp.WC), NM(sp.H))
            tx.attributes.stroke_width = NM(sp.TH)
            f.reference_field.visible = True
            tx.attributes.angle = ang
            upd.append(f)
        elif ref in hidden:
            f.reference_field.visible = False; upd.append(f)
    for t, x, y, ang in labels:
        t.position = Vector2.from_xy(NM(x), NM(y))
        t.attributes.angle = ang; upd.append(t)
    for t in to_fab:
        t.layer = L.BL_F_Fab; upd.append(t)
    c = b.begin_commit(); b.update_items(upd); b.push_commit(c, 'Rev C silkscreen: references and labels placed without overlaps')
    print('updated', len(upd))
    return result, hidden


if __name__ == '__main__':
    main('--apply' in sys.argv)
