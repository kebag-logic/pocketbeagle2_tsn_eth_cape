import bpy, mathutils
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath="%s/board.glb"%__import__('os').environ['W'])
objs=[o for o in bpy.context.scene.objects if o.type=='MESH']
print("meshes",len(objs))
def bb(o):
    pts=[o.matrix_world@mathutils.Vector(c) for c in o.bound_box]
    return [min(p[i] for p in pts) for i in range(3)],[max(p[i] for p in pts) for i in range(3)]
lo=[1e9]*3;hi=[-1e9]*3
for o in objs:
    a,b=bb(o)
    lo=[min(x,y) for x,y in zip(lo,a)];hi=[max(x,y) for x,y in zip(hi,b)]
print("ALL",lo,hi)
tops=[o for o in bpy.context.scene.objects if o.parent is None]
print("roots",[o.name for o in tops][:10])
big=sorted(objs,key=lambda o:-(lambda a,b:(b[0]-a[0])*(b[1]-a[1])*(b[2]-a[2]))(*bb(o)))[:15]
for o in big:
    a,b=bb(o); print(o.name[:40], [round(x*1000,1) for x in a],[round(x*1000,1) for x in b], [m.name for m in o.data.materials][:2])
