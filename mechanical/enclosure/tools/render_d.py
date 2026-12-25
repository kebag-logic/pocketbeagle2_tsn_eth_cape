# Renders of the rev D enclosure (enclosure_d.py) around the rev D KiCad board export.
# ASM=_asm/revd_sls blender -b -P render_d.py -- <closed|back|top|exploded|cut_x|leds> <out.png> [samples]
# FIBRES=0 leaves the four optical fibres out of the LED slot; LIT=0,2 makes fibres 0 and 2 glow (an illustration:
# the glow colour is not taken from the board).
import bpy, sys, os, math, json
from mathutils import Vector

argv = sys.argv[sys.argv.index('--') + 1:]
MODE, OUT = argv[0], argv[1]
SAMPLES = int(argv[2]) if len(argv) > 2 else 64
HERE = os.path.dirname(os.path.abspath(__file__))
ASM = os.environ.get('ASM', '_asm/revd_sls')
LIGHT, DARK = os.environ.get('BODY', '#eeeae0'), os.environ.get('CAP', '#2e2f32')
META = json.load(open(os.path.join(HERE, ASM, 'meta.json')))
YC, ZC = (META['y_f'] + META['y_r']) / 2, (META['z_b'] + META['z_t']) / 2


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
bpy.ops.import_scene.gltf(filepath=os.path.join(HERE, 'board_revd.glb'))   # rev D: no turning over, the PB2 is on top
board = [o for o in scn.objects if o.type == 'MESH']
roots = [o for o in scn.objects if o.parent is None]

parts = {}
for k in META['parts']:
    bpy.ops.wm.stl_import(filepath=os.path.join(HERE, ASM, k + '.stl'), global_scale=0.001)
    o = bpy.context.selected_objects[0]
    o.name = k
    o.data.materials.clear()
    dark = k == META['dark']
    o.data.materials.append(material(k, DARK if dark else LIGHT, 0.6 if dark else 0.5))
    bpy.ops.object.shade_smooth_by_angle(angle=math.radians(30))
    parts[k] = o
# the raised dot on the top deck, painted orange (paint layer only, the bump is part of the body)
bpy.ops.mesh.primitive_cylinder_add(radius=mm(1.72), depth=mm(0.06),
                                    location=(mm(META['dot'][0]), mm(META['dot'][1]), mm(META['dot'][2] + 0.02)))
dot = bpy.context.active_object
paint = material('orange', os.environ.get('DOT', '#8a2a00'), 0.9)   # darker than the real paint: AgX washes a bright orange out to pink
paint.node_tree.nodes['Principled BSDF'].inputs['Specular IOR Level'].default_value = 0.0
dot.data.materials.append(paint)
body = next(k for k in META['parts'] if k != META['dark'])
parts['dot'] = dot

# the four 1 mm optical fibres in the LED slot (clear plastic), one object each, sorted from left to right
fib_path = os.path.join(HERE, ASM, 'fibres.stl')
if os.path.exists(fib_path) and os.environ.get('FIBRES', '1') == '1':
    bpy.ops.wm.stl_import(filepath=fib_path, global_scale=0.001)
    bpy.ops.object.mode_set(mode='EDIT')
    bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.mesh.separate(type='LOOSE')
    bpy.ops.object.mode_set(mode='OBJECT')
    fibs = list(bpy.context.selected_objects)
    for o in fibs:
        bpy.context.view_layer.objects.active = o
        bpy.ops.object.origin_set(type='ORIGIN_GEOMETRY')
    fibs.sort(key=lambda o: o.location.x)
    lit = [int(v) for v in os.environ.get('LIT', '').split(',') if v.strip()]
    for i, o in enumerate(fibs):
        m = material('fibre%d' % i, '#f4f6f6', 0.12)
        b = m.node_tree.nodes['Principled BSDF']
        b.inputs['Transmission Weight'].default_value = 1.0
        b.inputs['IOR'].default_value = 1.49
        if i in lit:
            b.inputs['Emission Color'].default_value = (*lin(os.environ.get('GLOW', '#3a7bff')), 1)
            b.inputs['Emission Strength'].default_value = float(os.environ.get('GLOW_W', '1.5'))
        o.data.materials.clear()
        o.data.materials.append(m)
        bpy.ops.object.shade_smooth_by_angle(angle=math.radians(30))
        parts['fibre%d' % i] = o


def screws(dz):
    """Countersunk screws under the box (exploded views)."""
    steel = material('steel', '#b9bcc0', 0.3, 1.0)
    out = []
    for x, y in META['screws']:
        z0 = META['z_b'] + dz
        bpy.ops.mesh.primitive_cone_add(vertices=32, radius1=mm(2.5), radius2=mm(1.25), depth=mm(1.25),
                                        location=(mm(x), mm(y), mm(z0 + 0.625)))
        h = bpy.context.active_object
        L = META['screw_len'] - 1.25
        bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=mm(1.25), depth=mm(L), location=(mm(x), mm(y), mm(z0 + 1.25 + L / 2)))
        s = bpy.context.active_object
        for o in (h, s):
            o.data.materials.append(steel)
            out.append(o)
    return out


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


C = Vector((0, mm(YC), mm(ZC)))
floor_drop = 0.0
if MODE == 'closed':
    target, cam_loc, lens, res = C, C + Vector((0.19, -0.29, 0.17)), 92, (1600, 1100)
elif MODE == 'back':
    target, cam_loc, lens, res = C, C + Vector((-0.19, 0.29, 0.17)), 92, (1600, 1100)
elif MODE == 'top':
    target, cam_loc, lens, res = C + Vector((0, mm(-6), 0)), C + Vector((0.05, -0.20, 0.30)), 80, (1600, 1100)
elif MODE == 'front':
    target, cam_loc, lens, res = C + Vector((0, mm(-30), 0)), C + Vector((0.06, -0.32, 0.07)), 95, (1600, 1100)
elif MODE == 'leds':                             # close-up of the LED slot and the two buttons, through a long lens
    lx = (META['leds'][0][0] + META['leds'][0][1]) / 2
    target = Vector((mm(lx + 1.0), mm(22.6), mm(META['z_t'])))
    cam_loc, lens, res = target + Vector((-0.08, -0.20, 0.32)), 520, (1600, 1100)
elif MODE == 'cut_x':
    cut_away('x', 0.5, keep_below=True)          # lengthwise section through the jack, the PHY, the SoC and the USB-C
    target, cam_loc, lens, res = C, C + Vector((0.40, -0.07, 0.07)), 125, (1800, 800)
elif MODE == 'exploded':
    move(roots, (0, -46, 0))                     # stack half slid out of the front, bezel and screws ahead of it
    move([parts['bezel']], (0, -92, 0))
    scr = screws(-13)
    move(scr, (0, -92, 0))
    floor_drop = 15.0
    target, cam_loc, lens, res = C + Vector((0, mm(-44), mm(-4))), C + Vector((0.36, -0.42, 0.26)), 82, (1600, 1100)
else:
    raise SystemExit('mode?')

bpy.ops.mesh.primitive_plane_add(size=4, location=(0, 0, mm(META['z_b'] - 0.56 - floor_drop)))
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
rel = cam_loc - target
side = Vector((rel.y, -rel.x, 0)).normalized()
for name, loc, size, power in (('key', target + rel * 0.8 + side * 0.18 + Vector((0, 0, 0.12)), 0.3, 3.0),
                                ('fill', target + rel * 0.9 - side * 0.2, 0.4, 1.0),
                                ('rim', target + Vector((-rel.x, -rel.y, 0.2)), 0.25, 2.5),
                                ('top', target + Vector((0, 0, 0.4)), 0.5, 2.0)):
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
r.resolution_percentage = int(os.environ.get('PCT', 100))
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
