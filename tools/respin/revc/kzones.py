"""Rev C pours, written through the Konnect server (add_zone). Nothing lies under the jack's signal pins on any layer: the ground
pour ends at y 93.64, as far from the first pin row as on rev B, and the chassis island keeps its distance to it.
On the outer layers the ground also stays 0.65 mm away from the MDI pairs.  usage: kzones.py plan.json [--write | --write-ldo]"""
import json, sys
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import unary_union
from kpush import Konnect, BOARD
from route import CHASSIS

plan = json.load(open(sys.argv[1]))
FULL = Polygon([(178.5, 54.5), (214.7, 54.5), (214.7, 110.8), (178.5, 110.8)])
NOTCH = Polygon([(186.95, 111), (186.95, 91.2), (190.76, 91.2), (190.76, 93.64), (203.9, 93.64), (203.9, 98.9), (206.2, 98.9),
                 (206.2, 105.12), (207.85, 105.12), (207.85, 111)])


def mdi(layer):
    g = []
    for i in plan['items']:
        if '/MDI' in i['net'] and 'MDIO' not in i['net']:
            if i['kind'] == 'via':
                g.append(Point(i['x'], i['y']).buffer(0.225 + 0.45, 8))
            elif i['layer'] == layer:
                a, b = i['a'], i['b']
                if max(a[1], b[1]) > 90.0:                     # between the capacitors the pads set the spacing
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
# Regulators U3 and U4, after TI's DBV layout example (TLV733P, figure 40): input, output and ground as polygons with solid pads,
# on top of the tracks. KiCad cuts them around foreign copper. (name, net, priority, rectangles that make up the outline)
LDO = [('U4_VIN', '/VDD_3V3', 3, [box(186.6, 64.3, 189.2, 65.6), box(186.6, 64.3, 188.65, 67.45), box(188.25, 67.3, 190.5, 68.15), box(189.8, 66.05, 190.5, 68.15)]),
 ('U4_VOUT', '/VDD_2V5', 2, [box(190.65, 66.4, 191.85, 67.65), box(190.65, 66.4, 191.0, 69.8), box(189.75, 68.3, 192.05, 69.8), box(191.25, 68.75, 192.05, 71.3)]),
 ('U4_GND', 'GND', 1, [box(188.75, 65.7, 189.65, 67.5), box(188.75, 65.6, 191.2, 65.9), box(189.4, 64.6, 191.2, 65.9)]),
 ('U3_VIN', '/VDD_3V3', 3, [box(192.85, 61.35, 193.9, 64.05), box(192.85, 61.35, 195.5, 62.1), box(192.85, 63.3, 195.5, 64.05), box(193.8, 58.4, 194.3, 61.5)]),
 ('U3_VOUT', '/VDD_1V1', 2, [box(196.3, 60.9, 199.1, 62.1), box(197.85, 61.0, 198.2, 64.6), box(197.85, 63.8, 199.65, 65.75)]),
 ('U3_GND', 'GND', 1, [box(194.05, 62.25, 197.75, 63.15), box(195.63, 59.0, 196.17, 63.0), box(194.5, 59.0, 196.9, 61.2)])]
LDO_VIAS = [(190.7, 65.26), (189.4, 69.71), (195.41, 59.5)]   # more ground vias: two at U4, one at U3 (run again after kpush.py --sync)


def write_ldo():
    from kipy import KiCad
    b = KiCad(socket_path='ipc:///tmp/kicad/api.sock').get_board()
    old = [q for q in b.get_zones() if q.name in {z[0] for z in LDO}]
    if old:                                              # no Konnect tool deletes a pour
        c = b.begin_commit(); b.remove_items(old); b.push_commit(c, 'Rev C: old regulator polygons removed')
    k = Konnect(); k.call('load_toolset', name=['pcb_board', 'pcb_routing'])
    have = [(v.position.x / 1e6, v.position.y / 1e6) for v in b.get_vias()]
    for x, y in LDO_VIAS:
        if not any(abs(x - a) < 0.01 and abs(y - c) < 0.01 for a, c in have):
            print('via', k.call('add_via', board=BOARD, net_name='GND', x=x, y=y, pad_size=0.45, drill=0.2)[:120])
    for name, net, prio, rects in LDO:
        g = unary_union(rects)
        assert g.geom_type == 'Polygon' and not g.interiors, name
        print(name, k.call('add_zone', board=BOARD, net_name=net, layer='F.Cu', name=name, clearance=0.2, min_width=0.2, priority=prio,
                           pad_connection='solid', points=[dict(x=round(x, 3), y=round(y, 3)) for x, y in list(g.exterior.coords)[:-1]])[:120])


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
    write_ldo()
elif '--write-ldo' in sys.argv:
    write_ldo()
