# Renders of the rev C sleeve enclosure (enclosure_c.py) around the rev C KiCad board export.
# ASM=_asm/revc_sls[_fan] blender -b -P render_c.py -- <closed|front|back|usb|side|top|exploded|cut_x|cut_y> <out.png> [samples]
import bpy, sys, os, math, json
from mathutils import Matrix, Vector

argv = sys.argv[sys.argv.index('--') + 1:]
MODE, OUT = argv[0], argv[1]
SAMPLES = int(argv[2]) if len(argv) > 2 else 64
HERE = os.path.dirname(os.path.abspath(__file__))
ASM = os.environ.get('ASM', '_asm/revc_sls')
CAP_COLOR = os.environ.get('CAP', '#2e2f32')     # dark grey cap
_meta = os.path.join(HERE, ASM, 'meta.json')
META = json.load(open(_meta)) if os.path.exists(_meta) else dict(dot=[12.6, -32.71, 4.15], z_b=-16.84, z_t=20.3)


def lin(h):
    h = h.lstrip('#')
    c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c)


def material(name, color, rough=0.5, metal=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*lin(color), 1)
    b.inputs['Roughness'].default_value = rough
    b.inputs['Metallic'].default_value = metal
    return m


def mm(v):
    return v / 1000.0


bpy.ops.wm.read_factory_settings(use_empty=True)
scn = bpy.context.scene
bpy.ops.import_scene.gltf(filepath=os.path.join(HERE, 'board_revc.glb'))
board = [o for o in scn.objects if o.type == 'MESH']
roots = [o for o in scn.objects if o.parent is None]
flip = Matrix.Rotation(math.pi, 4, 'Y')          # KiCad frame -> box frame (PocketBeagle on top)
for o in roots:
    o.matrix_world = flip @ o.matrix_world

parts = {}
for k, col, rough in (('sleeve', '#eeeae0', 0.5), ('cap', CAP_COLOR, 0.6)):
    bpy.ops.wm.stl_import(filepath=os.path.join(HERE, ASM, k + '.stl'), global_scale=0.001)
    o = bpy.context.selected_objects[0]
    o.name = k
    o.data.materials.clear()
    o.data.materials.append(material(k, col, rough))
    bpy.ops.object.shade_smooth_by_angle(angle=math.radians(30))
    parts[k] = o
if os.path.exists(os.path.join(HERE, ASM, 'fan.stl')):       # fan variant: the fan (reference block), black
    bpy.ops.wm.stl_import(filepath=os.path.join(HERE, ASM, 'fan.stl'), global_scale=0.001)
    o = bpy.context.selected_objects[0]
    o.name = 'fan'
    o.data.materials.append(material('fan', '#151515', 0.55))
    parts['fan'] = o
# the raised dot, painted orange (paint layer only, the bump itself is part of the sleeve)
bpy.ops.mesh.primitive_cylinder_add(radius=mm(1.98), depth=mm(0.06), location=(mm(META['dot'][0]), mm(META['dot'][1] - 0.02), mm(META['dot'][2])),
                                    rotation=(math.pi / 2, 0, 0))
dot = bpy.context.active_object
dot.data.materials.append(material('orange', '#e8590c', 0.35))
parts['dot'] = dot

# LEDS=1: paint a glow where the light windows are (an illustration, not a simulation of light through the nylon)
if os.environ.get('LEDS') == '1':
    import bmesh
    for i, (x0, x1, y0, y1) in enumerate(META.get('leds', [])):
        m = material('glow%d' % i, '#12b845' if i == 0 else '#f08a00', 0.5)
        b = m.node_tree.nodes['Principled BSDF']
        b.inputs['Emission Color'].default_value = (*lin('#12c84a' if i == 0 else '#ff8a00'), 1)
        b.inputs['Emission Strength'].default_value = 0.35
        bpy.ops.mesh.primitive_cube_add(size=1, location=(mm((x0 + x1) / 2), mm((y0 + y1) / 2), mm(META['z_t'])))
        o = bpy.context.active_object
        o.scale = (mm(x1 - x0), mm(y1 - y0), mm(0.04))
        bpy.ops.object.transform_apply(scale=True, location=False, rotation=False)
        bm = bmesh.new()
        bm.from_mesh(o.data)
        bmesh.ops.bevel(bm, geom=[e for e in bm.edges if abs(e.verts[0].co.z - e.verts[1].co.z) > 1e-6],
                        offset=mm(min(x1 - x0, y1 - y0) / 2 - 0.05), segments=10, affect='EDGES', profile=0.5)
        bm.to_mesh(o.data)
        bm.free()
        o.data.materials.append(m)
        parts['glow%d' % i] = o


def move(objs, d):
    for o in objs:
        o.location = o.location + Vector(tuple(mm(v) for v in d))


def cut_away(axis, value, keep_below):
    import bmesh
    i = 'xyz'.index(axis)
    v = mm(value)
    n = Vector([1.0 if k == i else 0.0 for k in range(3)]) * (1 if keep_below else -1)
    c = [0.0, 0.0, 0.0]
    c[i] = v + (0.1 if keep_below else -0.1)
    bpy.ops.mesh.primitive_cube_add(size=1, location=tuple(c))
    cutter = bpy.context.active_object
    cutter.scale = (0.2, 0.2, 0.2)
    cutter.data.materials.append(material('section', '#d9622b', rough=0.7))
    cutter.hide_render = True
    enclosure = set(parts.values())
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
                o.data = o.data.copy()
                mw = o.matrix_world
                bm = bmesh.new()
                bm.from_mesh(o.data)
                p_world = Vector((0, 0, 0))
                p_world[i] = v
                bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], dist=1e-9,
                                       plane_co=mw.inverted() @ p_world, plane_no=(mw.to_3x3().transposed() @ n).normalized(),
                                       clear_outer=True)
                bm.to_mesh(o.data)
                bm.free()


floor_off = 0
if MODE == 'closed':
    target, cam_loc, lens, res = Vector((0, mm(-2), 0)), Vector((0.16, -0.26, 0.15)), 80, (1600, 1100)
elif MODE == 'front':
    target, cam_loc, lens, res = Vector((0, mm(-30), mm(1))), Vector((0.05, -0.30, 0.06)), 90, (1600, 1100)
elif MODE == 'back':
    target, cam_loc, lens, res = Vector((0, 0, 0)), Vector((-0.15, 0.26, 0.15)), 80, (1600, 1100)
elif MODE == 'usb':
    target, cam_loc, lens, res = Vector((0, mm(30), mm(10))), Vector((-0.07, 0.20, 0.07)), 110, (1600, 1100)
elif MODE == 'side':
    target, cam_loc, lens, res = Vector((0, 0, 0)), Vector((0.28, -0.10, 0.07)), 80, (1600, 1100)
elif MODE == 'exploded':
    move(roots, (0, 34, 0))                  # board stack half slid out of the rear
    move([parts['cap']], (0, 74, 0))
    if 'fan' in parts:
        move([parts['fan']], (0, 44, 12))    # the fan, lifted out: it goes in first, taped under the grille
    target, cam_loc, lens, res = Vector((0, mm(22), 0)), Vector((0.26, 0.30, 0.20)), 62, (1700, 1100)
elif MODE == 'cut_x':
    cut_away('x', 12.0, keep_below=True)     # through the cape slot ribs and the front corner stop
    target, cam_loc, lens, res = Vector((mm(4), 0, 0)), Vector((0.30, -0.05, 0.05)), 66, (1700, 1100)
elif MODE == 'top':
    target, cam_loc, lens, res = Vector((0, mm(-2), mm(10))), Vector((0.09, -0.16, 0.30)), 80, (1600, 1100)
elif MODE == 'leds':
    target, cam_loc, lens, res = Vector((0, mm(12), mm(4))), Vector((-0.07, 0.19, 0.19)), 80, (1400, 1000)
elif MODE == 'cut_y':
    cut_away('y', 0.0, keep_below=False)     # cross-section: slot ribs, boards, jack
    target, cam_loc, lens, res = Vector((0, 0, 0)), Vector((0.05, -0.24, 0.07)), 82, (1600, 1100)
else:
    raise SystemExit('mode?')

bpy.ops.mesh.primitive_plane_add(size=4, location=(0, 0, mm(META['z_b'] - 0.56 - floor_off)))
bpy.context.active_object.is_shadow_catcher = True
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
for name, loc, size, power in (('key', cam_loc * 0.8 + side * 0.18 + Vector((0, 0, 0.12)), 0.3, 3.0),
                                ('fill', cam_loc * 0.9 - side * 0.2, 0.4, 1.0),
                                ('rim', Vector((-cam_loc.x, -cam_loc.y, 0.2)), 0.25, 2.5),
                                ('top', Vector((0, 0, 0.4)), 0.5, 2.0)):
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
bpy.ops.render.render(write_still=True)
