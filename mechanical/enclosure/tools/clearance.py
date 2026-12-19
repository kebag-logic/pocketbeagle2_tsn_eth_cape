# Clearance queries on the board stack by ray casting the KiCad GLB export (mm).
import bpy, os, math
from mathutils import Vector
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=os.path.join(os.path.dirname(os.path.abspath(__file__)), 'board.glb'))
dg = bpy.context.evaluated_depsgraph_get(); sc = bpy.context.scene
def cast(x, y, z0, up=False):
    hit, loc, n, i, ob, m = sc.ray_cast(dg, Vector((x/1000, y/1000, z0/1000)), Vector((0, 0, 1 if up else -1)))
    return (loc.z*1000, ob.name) if hit else (None, None)
def disk(cx, cy, r, step=0.25):
    n = int(r/step)
    for i in range(-n, n+1):
        for j in range(-n, n+1):
            x, y = cx+i*step, cy+j*step
            if (x-cx)**2+(y-cy)**2 <= r*r: yield x, y
def rect(x0, x1, y0, y1, step=0.25):
    x = x0
    while x <= x1+1e-9:
        y = y0
        while y <= y1+1e-9:
            yield x, y; y += step
        x += step
def inside_cape(x, y, m=0.0):
    # cape outline: 35.29 x 55.27 rounded rect, R10.25 corners centred at (+-7.4, +-17.385)
    ax, ay = abs(x), abs(y)
    if ax > 17.645-m or ay > 27.636-m: return False
    if ax > 7.4 and ay > 17.385:
        return math.hypot(ax-7.4, ay-17.385) <= 10.25-m
    return True
# 1) PB2 top post spots: every ray in a r=2.0 disk lands on bare PB2 board top (13.9..14.25)
print("== post candidates (bare PB2 top within r=2.0, inside outline by 2.2)")
for qx in (1, -1):
    for qy in (1, -1):
        best = []
        for ix in range(0, 41):
            for iy in range(0, 61):
                cx, cy = qx*ix*0.5, qy*iy*0.5
                if abs(cx) < 6 or abs(cy) < 15 or not inside_cape(cx, cy, 2.2): continue
                ok = all((lambda z: z[0] is not None and 13.9 <= z[0] <= 14.25)(cast(x, y, 30)) for x, y in disk(cx, cy, 2.0, 0.5))
                if ok: best.append((math.hypot(cx, cy), cx, cy))
        best.sort(reverse=True)
        print(" quadrant", qx, qy, [(c[1], c[2]) for c in best[:6]])
# 2) light-pipe paths: max height above cape top along each rod footprint (x +-1.3, y 24.0..27.64)
print("== light-pipe zone, max hit z (cast down from z=8)")
for lx in (-8.0, -4.3, -0.6):
    zs = [cast(x, y, 8)[0] for x, y in rect(lx-1.3, lx+1.3, 24.0, 27.6)]
    zs = [z for z in zs if z is not None]
    print(" x=%.1f  max z %.2f  (LED top at centre: %.2f)" % (lx, max(zs), cast(lx, 25.34, 8)[0]))
zs = [(cast(x, y, 8)[0], x, y) for x, y in rect(-9.5, 1.0, 23.0, 27.6)]
zs = [z for z in zs if z[0] is not None]
print(" whole band x -9.5..1, y 23..27.6: max", max(zs))
# 3) under the cape (cast up from z=-12): lowest hit over rail ledges and corner blocks, inside outline only
print("== cape underside, lowest hit (cast up from z=-12)")
for name, x0, x1, y0, y1 in (("rail R", 15.9, 17.65, -23.3, 23.3), ("rail L", -17.65, -15.9, -23.3, 23.3),
                             ("corner FR", 11.0, 17.65, -27.64, -23.3), ("corner FL", -17.65, -11.0, -27.64, -23.3),
                             ("corner RR", 11.0, 17.65, 23.3, 27.64), ("corner RL", -17.65, -11.0, 23.3, 27.64),
                             ("J1 rib", -6.3, 6.3, -12.3, -10.2), ("header tails R", 9.5, 15.9, -23.5, 23.5)):
    pts = [(cast(x, y, -12, True), x, y) for x, y in rect(x0, x1, y0, y1) if inside_cape(x, y)]
    hits = [(p[0][0], p[1], p[2], p[0][1]) for p in pts if p[0][0] is not None]
    lo = min(hits) if hits else None
    print(" %-15s %d rays, lowest %s" % (name, len(pts), (round(lo[0], 2), lo[1], lo[2], lo[3][:28]) if lo else None))
# 4) J1 rear face and bottom
print("== J1 probes")
print(" floor-side lowest point of J1 (cast up from -20):", min((cast(x, y, -20, True)[0], x, y) for x, y in rect(-8, 8, -34, -13, 0.5) if cast(x, y, -20, True)[0] is not None))
