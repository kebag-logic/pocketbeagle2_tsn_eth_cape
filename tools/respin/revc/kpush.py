"""Write a routing plan (route.py --json) to the open board through the Konnect server: one route_trace / add_via call per item.
usage: kpush.py plan.json [stage number ...]   stops at the first error; items already on the board are skipped."""
import json, os, subprocess, sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..'))
BOARD = os.path.join(ROOT, 'pocketbeagle2_ethernet_cap.kicad_pcb')


class Konnect:
    def __init__(s):
        s.p = subprocess.Popen([os.path.join(ROOT, 'konnect')], stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True, cwd=ROOT)
        s.n = 0
        s.rpc('initialize', dict(protocolVersion='2024-11-05', capabilities={}, clientInfo=dict(name='kpush', version='1')))
        s.send(dict(jsonrpc='2.0', method='notifications/initialized'))

    def send(s, m):
        s.p.stdin.write(json.dumps(m) + '\n'); s.p.stdin.flush()

    def rpc(s, method, params):
        s.n += 1
        s.send(dict(jsonrpc='2.0', id=s.n, method=method, params=params))
        for line in s.p.stdout:
            m = json.loads(line)
            if m.get('id') == s.n and 'method' not in m:
                if 'error' in m:
                    raise RuntimeError(m['error'])
                return m['result']
        raise RuntimeError('Konnect closed the connection')

    def call(s, tool, **args):
        r = s.rpc('tools/call', dict(name=tool, arguments=args))
        text = ''.join(c.get('text', '') for c in r.get('content', []))
        if r.get('isError'):
            raise RuntimeError(f'{tool}: {text[:600]}')
        return text


def key(net, layer, a, b):
    return (net, layer) + tuple(sorted([(round(a[0], 3), round(a[1], 3)), (round(b[0], 3), round(b[1], 3))]))


if __name__ == '__main__':
    plan = json.load(open(sys.argv[1]))
    only = [int(a) for a in sys.argv[2:] if a.isdigit()]
    k = Konnect()
    k.call('load_toolset', name=['pcb_routing'])
    from kipy import KiCad                      # read only: what is already there
    b = KiCad(socket_path='ipc:///tmp/kicad/api.sock').get_board()
    from kipy.board_types import BoardLayer
    LN = {BoardLayer.BL_F_Cu: 'F.Cu', BoardLayer.BL_B_Cu: 'B.Cu'}
    mm = lambda v: (v.x / 1e6, v.y / 1e6)
    have = {key(t.net.name, LN.get(t.layer), mm(t.start), mm(t.end)) for t in b.get_tracks()}
    hv = {(v.net.name, round(v.position.x / 1e6, 3), round(v.position.y / 1e6, 3)) for v in b.get_vias()}
    if '--sync' in sys.argv:                    # tracks that the plan no longer holds are deleted, one delete_trace call each
        want = {key(i['net'], i['layer'], i['a'], i['b']) for i in plan['items'] if i['kind'] == 'seg'}
        old = [t for t in b.get_tracks() if key(t.net.name, LN.get(t.layer), mm(t.start), mm(t.end)) not in want]
        wv = {(i['net'], round(i['x'], 3), round(i['y'], 3)) for i in plan['items'] if i['kind'] == 'via'}
        gone = [v for v in b.get_vias() if (v.net.name, round(v.position.x / 1e6, 3), round(v.position.y / 1e6, 3)) not in wv]
        if gone:                                # Konnect has no tool to delete a via: KiCad API, one undo step
            c = b.begin_commit(); b.remove_items(gone); b.push_commit(c, 'Rev C: vias no longer in the plan')
        print(len(gone), 'old vias deleted (KiCad API)')
        for t in old:
            k.call('delete_trace', board=BOARD, uuid=t.id.value)
        print(len(old), 'old tracks deleted')
    for n, (name, i0, i1) in enumerate(plan['stages']):
        if only and n not in only:
            continue
        done = skip = 0
        for i in plan['items'][i0:i1]:
            if i['kind'] == 'seg':
                if key(i['net'], i['layer'], i['a'], i['b']) in have:
                    skip += 1; continue
                k.call('route_trace', board=BOARD, net_name=i['net'], layer=i['layer'], width=i['w'], x1=i['a'][0], y1=i['a'][1], x2=i['b'][0], y2=i['b'][1])
            else:
                if (i['net'], round(i['x'], 3), round(i['y'], 3)) in hv:
                    skip += 1; continue
                k.call('add_via', board=BOARD, net_name=i['net'], x=i['x'], y=i['y'], pad_size=i['d'], drill=i['drill'])
            done += 1
        print(f'{name}: {done} written, {skip} already there', flush=True)
    print('on the board:', len(b.get_tracks()), 'tracks,', len(b.get_vias()), 'vias')
    k.p.stdin.close(); k.p.terminate()
