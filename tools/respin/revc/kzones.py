"""Rev C pours, written through the Konnect server (add_zone). Nothing lies under the jack's signal pins on any layer: the ground
pour ends at y 93.64, as far from the first pin row as on rev B, and the chassis island keeps its distance to it.
On the outer layers the ground also stays 0.65 mm away from the MDI pairs.  usage: kzones.py plan.json [--write]"""
import json, sys
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union
from kpush import Konnect, BOARD
from route import CHASSIS

plan = json.load(open(sys.argv[1]))
FULL = Polygon([(178.5, 54.5), (214.7, 54.5), (214.7, 110.8), (178.5, 110.8)])
NOTCH = Polygon([(186.95, 111), (186.95, 91.2), (190.76, 91.2), (190.76, 93.64), (203.9, 93.64), (203.9, 98.9), (206.2, 98.9),
                 (206.2, 105.15), (207.85, 105.15), (207.85, 111)])


def mdi(layer):
    g = []
    for i in plan['items']:
        if '/MDI' in i['net'] and 'MDIO' not in i['net']:
            if i['kind'] == 'via':
                g.append(Point(i['x'], i['y']).buffer(0.225 + 0.45, 8))
            elif i['layer'] == layer:
                a, b = i['a'], i['b']
                if max(a[1], b[1]) > 90.3:                     # between the capacitors the pads set the spacing
                    g.append(LineString([a, b]).buffer(i['w'] / 2 + 0.65, 4))
    return unary_union(g)


def ground(layer):
    p = FULL.difference(NOTCH)
    if layer in ('F.Cu', 'B.Cu'):
        p = p.difference(mdi(layer))
    if p.geom_type != 'Polygon':
        p = max(p.geoms, key=lambda q: q.area)
    p = Polygon(p.exterior).simplify(0.02)
    assert p.is_valid
    return p


Z = [(f'GND_{n}', 'GND', l, ground(l), 0.25) for n, l in (('F', 'F.Cu'), ('In1', 'In1.Cu'), ('In2', 'In2.Cu'), ('B', 'B.Cu'))]
Z += [(f'CHASSIS_{n}', '/network/rj45_connector_port0/CHASSIS', l, Polygon(CHASSIS), 0.3) for n, l in (('F', 'F.Cu'), ('In1', 'In1.Cu'), ('In2', 'In2.Cu'), ('B', 'B.Cu'))]
for name, net, layer, p, clr in Z:
    print(name, len(p.exterior.coords) - 1, 'points', round(p.area, 1), 'mm2')
if '--write' in sys.argv:
    from kipy import KiCad                      # deleting a pour and setting its thermal gap have no Konnect tool
    b = KiCad(socket_path='ipc:///tmp/kicad/api.sock').get_board()
    names = {q[0] for q in Z}
    old = [q for q in b.get_zones() if q.name in names]
    if old:
        c = b.begin_commit(); b.remove_items(old); b.push_commit(c, 'Rev C: old pours removed')
    print(len(old), 'old pours removed (KiCad API)')
    k = Konnect(); k.call('load_toolset', name=['pcb_board'])
    for name, net, layer, p, clr in Z:
        t = k.call('add_zone', board=BOARD, net_name=net, layer=layer, name=name, clearance=clr, min_width=0.2,
                   points=[dict(x=round(x, 3), y=round(y, 3)) for x, y in list(p.exterior.coords)[:-1]])
        print(name, t[:200])
    # inner ground: 0.25 mm thermal gap, or the gaps of the header pins join up and break the plane under the RGMII lanes
    inner = [q for q in b.get_zones() if q.name in ('GND_In1', 'GND_In2')]
    assert len(inner) == 2
    for q in inner:
        q.proto.copper_settings.connection.thermal_spokes.gap.value_nm = 250000
    c = b.begin_commit(); b.update_items(inner); b.push_commit(c, 'Rev C: inner ground thermal gap 0.25 mm')
    for q in b.get_zones():
        print(q.name, 'thermal gap', q.proto.copper_settings.connection.thermal_spokes.gap.value_nm / 1e6)
