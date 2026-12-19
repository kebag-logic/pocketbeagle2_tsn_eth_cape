# Renders of the real concept-B parts (from enclosure_b.py) around the KiCad board export.
# blender -b -P render_asm.py -- <exploded|cut_x|cut_y|closed|closed_back|lit|usb> <out.png> [samples]
import bpy, sys, os, math
from mathutils import Vector

argv = sys.argv[sys.argv.index('--') + 1:]
MODE, OUT = argv[0], argv[1]
SAMPLES = int(argv[2]) if len(argv) > 2 else 64
HERE = os.path.dirname(os.path.abspath(__file__))
ASM = os.environ.get('ASM', '_asm')      # _asm (FDM profile) or _asm/sls (what gets ordered from Sculpteo)


def lin(h):
    h = h.lstrip('#')
    c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c)


def material(name, color, rough=0.5, metal=0.0, trans=0.0, ior=1.45):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*lin(color), 1)
    b.inputs['Roughness'].default_value = rough
    b.inputs['Metallic'].default_value = metal
    b.inputs['Transmission Weight'].default_value = trans
    b.inputs['IOR'].default_value = ior
    return m


def mm(v):
    return v / 1000.0


bpy.ops.wm.read_factory_settings(use_empty=True)
scn = bpy.context.scene
bpy.ops.import_scene.gltf(filepath=os.path.join(HERE, 'board.glb'))
board = [o for o in scn.objects if o.type == 'MESH']
board_roots = [o for o in scn.objects if o.parent is None]
shield = material('shield', '#c0c0b8', rough=0.32, metal=1.0)
pb2_black = material('pb2', '#161616', rough=0.45)
pb2_body = max((o for o in board if (lambda p: 12.4 < min(q.z * 1000 for q in p) < 12.8 and max(q.z * 1000 for q in p) < 14.3)(
    [o.matrix_world @ Vector(c) for c in o.bound_box])), key=lambda o: o.dimensions.x * o.dimensions.y, default=None)
if pb2_body:
    pb2_body.data.materials.clear()
    pb2_body.data.materials.append(pb2_black)
for o in board:
    pts = [o.matrix_world @ Vector(c) for c in o.bound_box]
    if max(p.z for p in pts) < 0 and min(p.y for p in pts) < -0.012 and max(abs(p.x) for p in pts) < 0.0095:
        o.data.materials.clear()
        o.data.materials.append(shield)

MATS = {
    'shell': material('white', '#eeeae0', rough=0.5),
    'base': material('grey', '#8e8f8b', rough=0.6),
    'pipe_link': material('clear', '#f4fbff', rough=0.05, trans=1.0, ior=1.49),
    'pipe_act': material('clear_orange', '#e8590c', rough=0.25, trans=0.35, ior=1.49),   # dot head, clear orange paint
}
if MODE == 'lit':      # link: the b glows LED-green (D1); activity: the dot glows orange (D2)
    for k, col, strength in (('pipe_link', '#38d45a', 6.0), ('pipe_act', '#ff8a1c', 4.0)):
        b = MATS[k].node_tree.nodes['Principled BSDF']
        b.inputs['Emission Color'].default_value = (*lin(col), 1)
        b.inputs['Emission Strength'].default_value = strength
parts = {}
for k, m in MATS.items():
    bpy.ops.wm.stl_import(filepath=os.path.join(HERE, ASM, k + '.stl'), global_scale=0.001)
    o = bpy.context.selected_objects[0]
    o.name = k
    o.data.materials.clear()
    o.data.materials.append(m)
    bpy.ops.object.shade_smooth_by_angle(angle=math.radians(30))
    parts[k] = o

screw_mat = material('steel', '#2b2b2b', rough=0.35, metal=1.0)
screws = []
for sx in (1, -1):
    for sy in (1, -1):
        bx, by = sx * (7.4 + 12.8 / math.sqrt(2)), sy * (17.385 + 12.8 / math.sqrt(2))
        bpy.ops.mesh.primitive_cylinder_add(radius=mm(1.25), depth=mm(8), location=(mm(bx), mm(by), mm(-13.3 + 4)))
        s = bpy.context.active_object
        bpy.ops.mesh.primitive_cylinder_add(radius=mm(2.2), depth=mm(2.5), location=(mm(bx), mm(by), mm(-13.3 - 1.25)))
        h = bpy.context.active_object
        for o in (s, h):
            o.data.materials.append(screw_mat)
        screws += [s, h]


def move(objs, d):
    # world-space move; only pass objects without a parent (the GLB nests its meshes under transformed nodes)
    for o in objs:
        o.location = o.location + Vector(tuple(mm(v) for v in d))


def cut_away(axis, value, keep_below):
    """Remove one side of the plane <axis> = value. Enclosure parts (closed meshes) get a boolean with
    coloured section faces; board meshes (many are open sheets) are trimmed with a plane bisect."""
    import bmesh
    i = 'xyz'.index(axis)
    v = mm(value)
    n = Vector([1.0 if k == i else 0.0 for k in range(3)]) * (1 if keep_below else -1)   # points at the removed side
    c = [0.0, 0.0, 0.0]
    c[i] = v + (0.1 if keep_below else -0.1)
    bpy.ops.mesh.primitive_cube_add(size=1, location=tuple(c))
    cutter = bpy.context.active_object
    cutter.scale = (0.2, 0.2, 0.2)
    cutter.data.materials.append(material('section', '#d9622b', rough=0.7))   # cut faces take this colour
    cutter.hide_render = True
    cutter.display_type = 'WIRE'
    enclosure = set(parts.values()) | set(screws)
    for o in list(board) + list(enclosure):
        pts = [o.matrix_world @ Vector(cc) for cc in o.bound_box]
        lo, hi = min(p[i] for p in pts), max(p[i] for p in pts)
        if (keep_below and lo >= v) or (not keep_below and hi <= v):
            o.hide_render = True
        elif lo < v < hi:
            if o in enclosure:
                m = o.modifiers.new('cut', 'BOOLEAN')
                m.operation = 'DIFFERENCE'
                m.object = cutter
                m.solver = 'EXACT'
                m.material_mode = 'TRANSFER'
            else:
                o.data = o.data.copy()                         # GLB meshes are instanced: cut a private copy
                mw = o.matrix_world
                bm = bmesh.new()
                bm.from_mesh(o.data)
                p_world = Vector(c) * 0
                p_world[i] = v
                bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], dist=1e-9,
                                       plane_co=mw.inverted() @ p_world, plane_no=(mw.to_3x3().transposed() @ n).normalized(),
                                       clear_outer=True)
                bm.to_mesh(o.data)
                bm.free()


if MODE == 'exploded':
    move([parts['shell']], (0, 0, 62))
    move([parts['pipe_link'], parts['pipe_act']], (0, -26, 62))   # in front of the lifted shell: they slide in
    move(board_roots, (0, 0, 24))
    move(screws, (0, 0, -16))
    target = Vector((0, 0, mm(24)))
    cam_loc = Vector((0.20, -0.30, 0.25))
    lens = 66
    res = (1300, 1700)
elif MODE == 'cut_x':
    cut_away('x', -8.1, keep_below=True)      # through the light pipe, which runs at x -8.0 .. -8.2
    target = Vector((mm(-12), mm(-2), mm(3)))
    cam_loc = Vector((0.19, -0.11, 0.075))
    lens = 74
    res = (1600, 1100)
elif MODE == 'cut_y':
    cut_away('y', 25.3, keep_below=False)
    target = Vector((0, mm(26), mm(3)))
    cam_loc = Vector((0.07, -0.19, 0.085))
    lens = 92
    res = (1600, 1100)
elif MODE == 'usb':
    bpy.ops.wm.stl_import(filepath=os.path.join(HERE, ASM, 'usb_plug.stl'), global_scale=0.001)
    plug = bpy.context.selected_objects[0]
    plug.data.materials.append(material('cable', '#2a2a2c', rough=0.55))
    bpy.ops.object.shade_smooth_by_angle(angle=math.radians(30))
    target = Vector((0, mm(30), mm(14)))
    cam_loc = Vector((0.075, 0.115, 0.055))
    lens = 80
    res = (1600, 1100)
elif MODE == 'lit':
    target = Vector((mm(-2), mm(-34), mm(8)))
    cam_loc = Vector((0.06, -0.21, 0.07))
    lens = 70
    res = (1600, 1100)
elif MODE in ('closed', 'closed_back'):
    sy = -1 if MODE == 'closed' else 1
    target = Vector((0, 0, mm(1.5)))
    cam_loc = Vector((0.15, 0.25 * sy, 0.15))
    lens = 78
    res = (1600, 1100)
else:
    raise SystemExit('mode?')

floor_z = mm(-16.0 - (16 if MODE == 'exploded' else 0) - 4.5)
bpy.ops.mesh.primitive_plane_add(size=4, location=(0, 0, floor_z))
bpy.context.active_object.is_shadow_catcher = True      # transparent film: keep only the soft shadow
world = bpy.data.worlds.new('w')
scn.world = world
world.use_nodes = True
world.node_tree.nodes['Background'].inputs['Color'].default_value = (*lin('#e6dccb'), 1)
world.node_tree.nodes['Background'].inputs['Strength'].default_value = 0.35


def aim(o, at):
    o.rotation_euler = (at - o.location).to_track_quat('-Z', 'Y').to_euler()


cd = bpy.data.cameras.new('cam')
cd.lens = lens
cd.clip_start = 0.005
cam = bpy.data.objects.new('cam', cd)
scn.collection.objects.link(cam)
cam.location = cam_loc
aim(cam, target)
scn.camera = cam
side = Vector((cam_loc.y, -cam_loc.x, 0)).normalized()
LS = 0.35 if MODE == 'lit' else 1.0
for name, loc, size, power in (('key', cam_loc * 0.8 + side * 0.18 + Vector((0, 0, 0.12)), 0.3, 3.0 * LS),
                                ('fill', cam_loc * 0.9 - side * 0.2, 0.4, 1.0 * LS),
                                ('rim', Vector((-cam_loc.x, -cam_loc.y, 0.2)), 0.25, 2.5 * LS),
                                ('top', Vector((0, 0, 0.4)), 0.5, 2.0 * LS)):
    ld = bpy.data.lights.new(name, 'AREA')
    ld.shape = 'DISK'
    ld.size = size
    ld.energy = power
    lo = bpy.data.objects.new(name, ld)
    scn.collection.objects.link(lo)
    lo.location = loc
    aim(lo, target)

r = scn.render
r.engine = 'CYCLES'
scn.cycles.device = 'CPU'
scn.cycles.samples = SAMPLES
scn.cycles.use_denoising = True
r.resolution_x, r.resolution_y = res
r.image_settings.file_format = 'PNG'
r.image_settings.color_mode = 'RGBA'
r.film_transparent = True
r.filepath = OUT
try:
    scn.view_settings.view_transform = 'AgX'
    scn.view_settings.look = 'AgX - Medium High Contrast'
except Exception:
    pass
dg = bpy.context.evaluated_depsgraph_get()
vis = [o for o in scn.objects if o.type == 'MESH' and not o.hide_render]
print('RENDER-DEBUG visible meshes', len(vis), 'pb2 body', pb2_body.name if pb2_body else None,
      {k: len(o.evaluated_get(dg).data.polygons) for k, o in parts.items()})
bpy.ops.render.render(write_still=True)
