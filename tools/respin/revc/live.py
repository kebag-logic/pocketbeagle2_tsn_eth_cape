"""Read-only live board access through the KiCad IPC API."""
from kipy import KiCad
from kipy.board_types import BoardLayer
def board():
    return KiCad(socket_path="ipc:///tmp/kicad/api.sock").get_board()
def fps(b=None):
    b = b or board()
    out = {}
    for f in b.get_footprints():
        ref = f.reference_field.text.value
        pads = []
        for p in f.definition.pads:
            pads.append((p.number, round(p.position.x/1e6, 4), round(p.position.y/1e6, 4), p.net.name))
        out[ref] = dict(x=f.position.x/1e6, y=f.position.y/1e6, rot=f.orientation.degrees, layer=BoardLayer.Name(f.layer), pads=pads)
    return out
if __name__ == '__main__':
    import sys
    d = fps()
    for r in sys.argv[1:]:
        f = d[r]; print(r, f['x'], f['y'], f['rot'], f['layer'], len(f['pads']))
        for p in f['pads']:
            if r in ('U1','J2','J3') and p[0] not in ('1','2','3','35','36','37','38','71','72'): continue
            print('  ', p)
