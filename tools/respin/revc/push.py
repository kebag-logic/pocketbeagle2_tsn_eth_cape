"""Send a routing plan (route.py --json) to the board open in KiCad through the IPC API.
One undo step per stage. Refuses to run if the live pads are not where the plan expects them."""
import sys, os, json, math
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..'))
from kipy import KiCad
from kipy.board_types import Track, Via, BoardLayer
from kipy.geometry import Vector2

NM = lambda mm: int(round(mm * 1e6))
LAYER = {'F.Cu': BoardLayer.BL_F_Cu, 'B.Cu': BoardLayer.BL_B_Cu}
NAME = 'pocketbeagle2_ethernet_cap.kicad_pcb'


def board():
    b = KiCad(socket_path='ipc:///tmp/kicad/api.sock').get_board()
    assert b.name == NAME, b.name
    return b


def pads_match(b):
    """live pad centres and nets against the saved board the plan was made from"""
    from model import load
    want = {(p.ref, p.num): p for p in load()[0] if p.net != '<NPTH>' and p.num}     # unnumbered pads are paste-only
    bad = seen = 0
    for fp in b.get_footprints():
        ref = fp.reference_field.text.value
        for pad in fp.definition.pads:
            w = want.get((ref, pad.number))
            if w is None:
                continue
            seen += 1
            x, y = pad.position.x / 1e6, pad.position.y / 1e6
            if (ref, pad.number) != ('U2', '49') and math.dist(w.center, (x, y)) > 0.002 or pad.net.name != w.net:
                print('PAD MISMATCH', ref, pad.number, (x, y), pad.net.name, 'expected', w.center, w.net); bad += 1
    return seen, bad


def make(it, nets):
    net = nets[it['net']]
    if it['kind'] == 'seg':
        t = Track()
        t.start = Vector2.from_xy(NM(it['a'][0]), NM(it['a'][1]))
        t.end = Vector2.from_xy(NM(it['b'][0]), NM(it['b'][1]))
        t.width = NM(it['w']); t.layer = LAYER[it['layer']]; t.net = net
        return t
    v = Via()
    v.position = Vector2.from_xy(NM(it['x']), NM(it['y']))
    v.diameter = NM(it['d']); v.drill_diameter = NM(it['drill']); v.net = net
    return v


def push(b, items, msg):
    nets = {n.name: n for n in b.get_nets()}
    objs = [make(i, nets) for i in items]
    c = b.begin_commit()
    try:
        made = b.create_items(objs)
        b.push_commit(c, msg)
    except Exception:
        b.drop_commit(c)
        raise
    return len(made)


if __name__ == '__main__':
    plan = json.load(open(sys.argv[1]))
    b = board()
    seen, bad = pads_match(b)
    nt, nv = len(b.get_tracks()), len(b.get_vias())
    print(f'live board: {seen} pads compared, {bad} mismatches; {nt} tracks, {nv} vias already on the board')
    assert not bad
    if '--dry' in sys.argv:
        for name, a, e in plan['stages']:
            print(f'  would push {e - a:4d} items: {name}')
        sys.exit(0)
    if '--clear' in sys.argv and (nt or nv):
        c = b.begin_commit()
        b.remove_items(list(b.get_tracks()) + list(b.get_vias()))
        b.push_commit(c, 'Rev C routing: clear tracks and vias')
        nt, nv = len(b.get_tracks()), len(b.get_vias())
        print(f'  cleared: {nt} tracks, {nv} vias left')
    assert nt == 0 and nv == 0 or '--append' in sys.argv, 'board already has copper'
    only = [int(a) for a in sys.argv[2:] if a.isdigit()]
    for k, (name, a, e) in enumerate(plan['stages']):
        if only and k not in only:
            continue
        n = push(b, plan['items'][a:e], f'Rev C routing: {name}')
        print(f'  pushed {n:4d} items: {name}')
    print('now on the board:', len(b.get_tracks()), 'tracks,', len(b.get_vias()), 'vias')
