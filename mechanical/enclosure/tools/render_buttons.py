# Close-ups of the three user-button options (see user_buttons_options.py).
# blender -b -P render_buttons.py -- <final|flexure|plungers|pinholes> <top|section> <out.png> [samples]
import bpy, sys, os, math, bmesh
from mathutils import Vector

argv = sys.argv[sys.argv.index('--') + 1:]
VAR, VIEW, OUT = argv[0], argv[1], argv[2]
SAMPLES = int(argv[3]) if len(argv) > 3 else 48
HERE = os.path.dirname(os.path.abspath(__file__))
BTN = os.path.join(HERE, '_asm', 'btn')
CUT_X = -7.86


def mm(v):
    return v / 1000.0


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


bpy.ops.wm.read_factory_settings(use_empty=True)
scn = bpy.context.scene
bpy.ops.import_scene.gltf(filepath=os.path.join(HERE, 'board.glb'))
board = [o for o in scn.objects if o.type == 'MESH']


def load(path, mat):
    bpy.ops.wm.stl_import(filepath=path, global_scale=0.001)
    o = bpy.context.selected_objects[0]
    o.data.materials.clear()
    o.data.materials.append(mat)
    bpy.ops.object.shade_smooth_by_angle(angle=math.radians(30))
    return o


# VAR 'final' = the shell from the main model (Sculpteo profile), otherwise one of the exploration variants
shell_path = os.path.join(HERE, '_asm', 'sls', 'shell.stl') if VAR == 'final' else os.path.join(BTN, f'{VAR}_shell.stl')
shell = load(shell_path, material('white', '#eeeae0'))
extra_mat = material('steel', '#b8b8b8', rough=0.25, metal=1.0) if VAR == 'pinholes' else material('grey', '#cfccc4', rough=0.45)
extras = [load(os.path.join(BTN, f), extra_mat) for f in sorted(os.listdir(BTN)) if f.startswith(VAR + '_part')]

if VIEW == 'section':          # remove x > CUT_X: booleans on the closed parts, plane bisect on the board meshes
    bpy.ops.mesh.primitive_cube_add(size=1, location=(mm(CUT_X) + 0.1, 0, 0))
    cutter = bpy.context.active_object
    cutter.scale = (0.2, 0.2, 0.2)
    cutter.data.materials.append(material('section', '#d9622b', rough=0.7))
    cutter.hide_render = True
    v = mm(CUT_X)
    for o in [shell] + extras + board:
        pts = [o.matrix_world @ Vector(c) for c in o.bound_box]
        lo, hi = min(p.x for p in pts), max(p.x for p in pts)
        if lo >= v:
            o.hide_render = True
        elif hi > v:
            if o in board:
                o.data = o.data.copy()
                mw = o.matrix_world
                bm = bmesh.new()
                bm.from_mesh(o.data)
                bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], dist=1e-9,
                                       plane_co=mw.inverted() @ Vector((v, 0, 0)),
                                       plane_no=(mw.to_3x3().transposed() @ Vector((1, 0, 0))).normalized(),
                                       clear_outer=True)
                bm.to_mesh(o.data)
                bm.free()
            else:
                m = o.modifiers.new('cut', 'BOOLEAN')
                m.operation = 'DIFFERENCE'
                m.object = cutter
                m.solver = 'EXACT'
                m.material_mode = 'TRANSFER'
    target = Vector((mm(-7.9), mm(19.0), mm(17.6)))
    cam_loc = Vector((0.062, mm(19.0), 0.030))
    lens = 82
else:
    target = Vector((mm(-7.9), mm(19.2), mm(21.0)))
    cam_loc = Vector((-0.040, -0.030, 0.078))
    lens = 72

world = bpy.data.worlds.new('w')
scn.world = world
world.use_nodes = True
world.node_tree.nodes['Background'].inputs['Color'].default_value = (*lin('#e6dccb'), 1)
world.node_tree.nodes['Background'].inputs['Strength'].default_value = 0.35


def aim(o, at):
    o.rotation_euler = (at - o.location).to_track_quat('-Z', 'Y').to_euler()


cd = bpy.data.cameras.new('cam')
cd.lens = lens
cd.clip_start = 0.002
cam = bpy.data.objects.new('cam', cd)
scn.collection.objects.link(cam)
cam.location = cam_loc
aim(cam, target)
scn.camera = cam
side = Vector((cam_loc.y - target.y, -(cam_loc.x - target.x), 0)).normalized()
for name, loc, size, power in (('key', target + (cam_loc - target) * 0.9 + side * 0.06 + Vector((0, 0, 0.06)), 0.15, 1.2),
                                ('fill', target + (cam_loc - target) * 1.1 - side * 0.08, 0.2, 0.4),
                                ('top', target + Vector((0, 0, 0.15)), 0.3, 0.8)):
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
r.resolution_x, r.resolution_y = 1200, 800
r.film_transparent = True
r.image_settings.file_format = 'PNG'
r.image_settings.color_mode = 'RGBA'
r.filepath = OUT
try:
    scn.view_settings.view_transform = 'AgX'
    scn.view_settings.look = 'AgX - Medium High Contrast'
except Exception:
    pass
bpy.ops.render.render(write_still=True)
