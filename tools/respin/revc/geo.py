"""Footprint geometry from the saved board: pads + courtyard, movable (what-if) placement."""
import sys, math
sys.path.insert(0, '/home/alex/prjs/ames/switch/pocketbeagle2_ethernet_cap/tools/respin')
from sexp import parse, find
from shapely.geometry import Polygon, box, Point, LineString
from shapely import affinity
PCB = '/home/alex/prjs/ames/switch/pocketbeagle2_ethernet_cap/pocketbeagle2_ethernet_cap.kicad_pcb'
def q(s): return s.strip('"')
def rot(x, y, deg):
    t = math.radians(deg); return x * math.cos(t) + y * math.sin(t), -x * math.sin(t) + y * math.cos(t)
class FP:
    def __init__(s, node):
        at = find(node, 'at')[0]
        s.x, s.y = float(at[1]), float(at[2]); s.rot = float(at[3]) if len(at) > 3 else 0.0
        s.side = q(find(node, 'layer')[0][1]); s.name = q(node[1])
        s.ref = [q(p[2]) for p in find(node, 'property') if q(p[1]) == 'Reference'][0]
        s.value = [q(p[2]) for p in find(node, 'property') if q(p[1]) == 'Value'][0]
        # local (unrotated) geometry: the file stores child coords in footprint frame incl. flip
        s.pads = []
        for p in find(node, 'pad'):
            pa = find(p, 'at')[0]; sz = find(p, 'size')[0]
            nt = find(p, 'net'); dr = find(p, 'drill')
            s.pads.append(dict(num=q(p[1]), kind=p[2], shape=p[3], lx=float(pa[1]), ly=float(pa[2]),
                               lr=float(pa[3]) if len(pa) > 3 else 0.0, w=float(sz[1]), h=float(sz[2]),
                               net=q(nt[0][-1]) if nt else '', drill=float(dr[0][1]) if dr and len(dr[0]) > 1 and dr[0][1] != 'oval' else 0.0,
                               layers=[q(l) for l in find(p, 'layers')[0][1:]]))
        s.crt = []
        for kind in ('fp_rect', 'fp_poly', 'fp_line', 'fp_circle'):
            for g in find(node, kind):
                lay = q(find(g, 'layer')[0][1])
                if not lay.endswith('.CrtYd'): continue
                if kind == 'fp_rect':
                    a, b = find(g, 'start')[0], find(g, 'end')[0]
                    s.crt += [(float(a[1]), float(a[2])), (float(b[1]), float(b[2]))]
                elif kind == 'fp_poly':
                    s.crt += [(float(p[1]), float(p[2])) for p in find(g, 'pts')[0][1:] if p[0] == 'xy']
                elif kind == 'fp_line':
                    a, b = find(g, 'start')[0], find(g, 'end')[0]
                    s.crt += [(float(a[1]), float(a[2])), (float(b[1]), float(b[2]))]
                else:
                    c, e = find(g, 'center')[0], find(g, 'end')[0]
                    r = math.dist((float(c[1]), float(c[2])), (float(e[1]), float(e[2])))
                    s.crt += [(float(c[1]) - r, float(c[2]) - r), (float(c[1]) + r, float(c[2]) + r)]
    def place(s, x, y, r):
        """what-if move: pad local coords in the file are relative to the fp origin, rotated by fp rot."""
        s.x, s.y, s.rot = x, y, r
    def pad_abs(s):
        out = []
        for p in s.pads:
            dx, dy = rot(p['lx'], p['ly'], s.rot)
            cx, cy = s.x + dx, s.y + dy
            # pad angle stored absolute (includes fp rot) in KiCad files; recompute from own lr - original fp rot
            w, h = p['w'], p['h']
            ang = (p['lr0'] + s.rot) if 'lr0' in p else p['lr']
            if p['shape'] == 'circle': poly = Point(cx, cy).buffer(w / 2, 24)
            else:
                poly = box(-w / 2, -h / 2, w / 2, h / 2); poly = affinity.rotate(poly, -ang, origin=(0, 0)); poly = affinity.translate(poly, cx, cy)
            out.append(dict(p, x=cx, y=cy, poly=poly))
        return out
    def courtyard(s):
        if not s.crt: return None
        xs = [c[0] for c in s.crt]; ys = [c[1] for c in s.crt]
        b = box(min(xs), min(ys), max(xs), max(ys))
        b = affinity.rotate(b, -s.rot, origin=(0, 0)); return affinity.translate(b, s.x, s.y)
def load(path=PCB):
    t = parse(open(path).read()); fps = {}
    for n in find(t, 'footprint'):
        f = FP(n)
        for p in f.pads: p['lr0'] = p['lr'] - f.rot      # pad angle relative to footprint
        fps[f.ref] = f
    return fps
