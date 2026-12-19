import bpy, sys, math, collections
from mathutils import Vector
def load(path):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=path)
    return bpy.context.scene, bpy.context.evaluated_depsgraph_get()
def bb(ob):
    ws=[ob.matrix_world @ Vector(c) for c in ob.bound_box]
    return [min(w.x for w in ws)*1000,max(w.x for w in ws)*1000,min(w.y for w in ws)*1000,max(w.y for w in ws)*1000,min(w.z for w in ws)*1000,max(w.z for w in ws)*1000]
def chain(ob):
    c=[ob.name]
    while ob.parent: ob=ob.parent; c.append(ob.name)
    return c
def census(tag, path):
    sc,dg=load(path)
    print("==", tag)
    g=collections.defaultdict(lambda:[1e9,-1e9,1e9,-1e9,1e9,-1e9,0])
    pb=[1e9,-1e9,1e9,-1e9,1e9,-1e9]
    for ob in sc.objects:
        if ob.type!='MESH': continue
        ch=chain(ob)
        if not any(c.startswith('U1') for c in ch): continue
        b=bb(ob); k=ob.name.split('.')[0][:34]
        for i in (0,2,4): g[k][i]=min(g[k][i],b[i]); pb[i]=min(pb[i],b[i])
        for i in (1,3,5): g[k][i]=max(g[k][i],b[i]); pb[i]=max(pb[i],b[i])
        g[k][6]+=1
    print(" PB2 model bbox: x %.2f..%.2f y %.2f..%.2f z %.2f..%.2f" % tuple(pb))
    for k,v in g.items():
        tall=v[5]-v[4]; area=(v[1]-v[0])*(v[3]-v[2])
        if any(s in k.upper() for s in ('USB','SD','TF','TYPE','SW','BUTTON','KEY','LED')) or (tall>1.2 and area<400):
            print("  %-34s x %.2f..%.2f y %.2f..%.2f z %.2f..%.2f n=%d" % (k,*v))
    return sc,dg
sc,dg=census("rev C flipped (PB2 behind the cape, cape back face at z=0, +y = north)", sys.argv[sys.argv.index('--') + 1])
def cast(x,y,z0):
    hit,loc,n,i,ob,m=sc.ray_cast(dg,Vector((x/1000,y/1000,z0/1000)),Vector((0,0,-1)))
    return (loc.z*1000,ob.name) if hit else (None,None)
def inside(x,y):
    ax,ay=abs(x),abs(y)
    if ax>17.6 or ay>27.6: return False
    if ax>7.4 and ay>17.385: return math.hypot(ax-7.4,ay-17.385)<=10.2
    return True
near=collections.defaultdict(lambda:[-1e9,0,0,0]); allz=[]
x=-17.5
while x<=17.5:
    y=-27.5
    while y<=27.5:
        if inside(x,y):
            z,nm=cast(x,y,-0.3)
            if z is not None:
                k=nm.split('.')[0][:30]; h=near[k]; h[3]+=1; allz.append(z)
                if z>h[0]: h[0],h[1],h[2]=z,x,y
        y+=0.25
    x+=0.25
print("== first surface behind the cape (rays from 0.3 mm behind the back face); %d rays, nearest overall %.2f" % (len(allz), max(allz)))
for k,h in sorted(near.items(), key=lambda kv:-kv[1][0])[:10]:
    print("  %-30s nearest z %.2f at board (%.2f, %.2f) rays %d" % (k,h[0],h[1]+196.6,82.64-h[2],h[3]))
print("== strip north of the microSD socket (card path), highest point toward the cape")
for y0,y1 in ((17.8,20),(20,22),(22,24),(24,26),(26,28.2)):
    best=(-1e9,None)
    x=-3.4
    while x<=7.9:
        y=y0
        while y<=y1:
            z,nm=cast(x,y,-0.3)
            if z is not None and z>best[0]: best=(z,nm)
            y+=0.2
        x+=0.2
    print("  y %.1f..%.1f: %s" % (y0,y1,(round(best[0],2),best[1][:30]) if best[1] else 'nothing (beyond the PB2 edge)'))
census("rev B (PB2 on the old top side, cape top face at z=1.6)", '/home/alex/prjs/ames/switch/pocketbeagle2_ethernet_cap/mechanical/enclosure/tools/board.glb')
