# Retro enclosure concepts for the PB2 Ethernet cape.
# blender -b -P render.py -- <A|B|C> <hero|back> <out.png> [samples] [scale%]
import bpy, sys, os, math
from mathutils import Vector, Matrix

argv = sys.argv[sys.argv.index('--') + 1:]
CONCEPT, VIEW, OUT = argv[0], argv[1], argv[2]
SAMPLES = int(argv[3]) if len(argv) > 3 else 96
SCALE = int(argv[4]) if len(argv) > 4 else 100
KEY = float(argv[5]) if len(argv) > 5 else 1.6
PRINTED = len(argv) > 6 and argv[6] == 'printed'
HERE = os.path.dirname(os.path.abspath(__file__))
BOLD_OBL = '/usr/share/fonts/TTF/DejaVuSansCondensed-BoldOblique.ttf'
SANS = '/usr/share/fonts/TTF/DejaVuSans.ttf'
MONO = '/usr/share/fonts/noto/NotoSansMono-Regular.ttf'


def mm(v):
    return v / 1000.0


def lin(hexstr):
    h = hexstr.lstrip('#')
    c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c)


bpy.ops.wm.read_factory_settings(use_empty=True)
scn = bpy.context.scene
bpy.ops.import_scene.gltf(filepath=os.path.join(HERE, 'board.glb'))
for o in bpy.context.selected_objects:
    o.select_set(False)
_shield = None
for o in list(bpy.context.scene.objects):
    if o.type != 'MESH':
        continue
    pts = [o.matrix_world @ Vector(c) for c in o.bound_box]
    if max(p.z for p in pts) < 0.0 and min(p.y for p in pts) < -0.012 and max(abs(p.x) for p in pts) < 0.0085:
        if _shield is None:
            _shield = bpy.data.materials.new('shield')
            _shield.use_nodes = True
            _b = _shield.node_tree.nodes['Principled BSDF']
            _b.inputs['Base Color'].default_value = (0.75, 0.75, 0.72, 1)
            _b.inputs['Metallic'].default_value = 1.0
            _b.inputs['Roughness'].default_value = 0.32
        o.data.materials.clear()
        o.data.materials.append(_shield)


# ---------- materials ----------
def material(name, color, rough=0.5, metal=0.0, coat=0.0, trans=0.0,
             emit=None, emit_str=0.0, grain=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*lin(color), 1)
    b.inputs['Roughness'].default_value = rough
    b.inputs['Metallic'].default_value = metal
    b.inputs['Coat Weight'].default_value = coat
    b.inputs['Transmission Weight'].default_value = trans
    if emit:
        b.inputs['Emission Color'].default_value = (*lin(emit), 1)
        b.inputs['Emission Strength'].default_value = emit_str
    if grain and PRINTED:
        tc = nt.nodes.new('ShaderNodeTexCoord')
        wv = nt.nodes.new('ShaderNodeTexWave')
        wv.bands_direction = 'Z'
        wv.wave_profile = 'SIN'
        wv.inputs['Scale'].default_value = 2 * math.pi / (20 * 0.00016)
        wv.inputs['Distortion'].default_value = 0.0
        nz = nt.nodes.new('ShaderNodeTexNoise')
        nz.inputs['Scale'].default_value = 2500
        mix = nt.nodes.new('ShaderNodeMath')
        mix.operation = 'MULTIPLY_ADD'
        mix.inputs[1].default_value = 0.25
        nt.links.new(tc.outputs['Object'], wv.inputs['Vector'])
        nt.links.new(tc.outputs['Object'], nz.inputs['Vector'])
        nt.links.new(nz.outputs['Fac'], mix.inputs[0])
        nt.links.new(wv.outputs['Fac'], mix.inputs[2])
        bp = nt.nodes.new('ShaderNodeBump')
        bp.inputs['Strength'].default_value = 0.85
        bp.inputs['Distance'].default_value = 0.00004
        nt.links.new(mix.outputs['Value'], bp.inputs['Height'])
        nt.links.new(bp.outputs['Normal'], b.inputs['Normal'])
        b.inputs['Roughness'].default_value = max(rough, 0.6)
    elif grain:
        tc = nt.nodes.new('ShaderNodeTexCoord')
        nz = nt.nodes.new('ShaderNodeTexNoise')
        nz.inputs['Scale'].default_value = 4000
        bp = nt.nodes.new('ShaderNodeBump')
        bp.inputs['Strength'].default_value = grain
        bp.inputs['Distance'].default_value = 0.00005
        nt.links.new(tc.outputs['Object'], nz.inputs['Vector'])
        nt.links.new(nz.outputs['Fac'], bp.inputs['Height'])
        nt.links.new(bp.outputs['Normal'], b.inputs['Normal'])
    return m


def wood_material():
    m = bpy.data.materials.new('wood')
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes['Principled BSDF']
    b.inputs['Roughness'].default_value = 0.6
    b.inputs['Coat Weight'].default_value = 0.12
    tc = nt.nodes.new('ShaderNodeTexCoord')
    mp = nt.nodes.new('ShaderNodeMapping')
    mp.inputs['Scale'].default_value = (0.08, 1.0, 1.0)
    wv = nt.nodes.new('ShaderNodeTexWave')
    wv.bands_direction = 'Z'
    wv.inputs['Scale'].default_value = 170
    wv.inputs['Distortion'].default_value = 16
    wv.inputs['Detail'].default_value = 4
    wv.inputs['Detail Scale'].default_value = 0.7
    ramp = nt.nodes.new('ShaderNodeValToRGB')
    ramp.color_ramp.elements[0].color = (*lin('#5e3418'), 1)
    ramp.color_ramp.elements[1].color = (*lin('#9a6236'), 1)
    ramp.color_ramp.elements[0].position = 0.25
    ramp.color_ramp.elements[1].position = 0.85
    nt.links.new(tc.outputs['Object'], mp.inputs['Vector'])
    nt.links.new(mp.outputs['Vector'], wv.inputs['Vector'])
    nt.links.new(wv.outputs['Fac'], ramp.inputs['Fac'])
    nt.links.new(ramp.outputs['Color'], b.inputs['Base Color'])
    bp = nt.nodes.new('ShaderNodeBump')
    bp.inputs['Strength'].default_value = 0.15
    bp.inputs['Distance'].default_value = 0.00008
    nt.links.new(wv.outputs['Fac'], bp.inputs['Height'])
    nt.links.new(bp.outputs['Normal'], b.inputs['Normal'])
    return m


# ---------- geometry helpers ----------
def activate(o):
    for s in bpy.context.selected_objects:
        s.select_set(False)
    bpy.context.view_layer.objects.active = o
    o.select_set(True)


def box(name, x0, x1, y0, y1, z0, z1, mat=None, bev=0.0, seg=4, flat_bottom=False):
    bpy.ops.mesh.primitive_cube_add(size=1)
    o = bpy.context.active_object
    o.name = name
    o.scale = (mm(x1 - x0), mm(y1 - y0), mm(z1 - z0))
    o.location = (mm((x0 + x1) / 2), mm((y0 + y1) / 2), mm((z0 + z1) / 2))
    bpy.ops.object.transform_apply(scale=True)
    if mat:
        o.data.materials.append(mat)
    if bev:
        m = o.modifiers.new('bev', 'BEVEL')
        m.width = mm(bev)
        m.segments = seg
        m.limit_method = 'ANGLE'
        m.use_clamp_overlap = True
        if flat_bottom:
            me = o.data
            att = me.attributes.new('bevel_weight_edge', 'FLOAT', 'EDGE')
            zmin = min(v.co.z for v in me.vertices)
            for e in me.edges:
                low = all(abs(me.vertices[i].co.z - zmin) < 1e-9 for i in e.vertices)
                att.data[e.index].value = 0.0 if low else 1.0
            m.limit_method = 'WEIGHT'
    return o


def cyl(name, r, x0, x1, y, z, axis='Y', mat=None, verts=32):
    """Cylinder along an axis from x0 to x1 (along that axis), centred at (y, z) in the other two."""
    rot = {'X': (0, math.pi / 2, 0), 'Y': (math.pi / 2, 0, 0), 'Z': (0, 0, 0)}[axis]
    c = (x0 + x1) / 2
    loc = {'X': (c, y, z), 'Y': (y, c, z), 'Z': (y, z, c)}[axis]
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=mm(r), depth=mm(abs(x1 - x0)),
                                        location=tuple(mm(v) for v in loc), rotation=rot)
    o = bpy.context.active_object
    o.name = name
    if mat:
        o.data.materials.append(mat)
    return o


CUTTERS = []


def cut(o, cutter, op='DIFFERENCE'):
    m = o.modifiers.new('cut', 'BOOLEAN')
    m.operation = op
    m.object = cutter
    m.solver = 'EXACT'
    cutter.hide_render = True
    cutter.display_type = 'WIRE'
    CUTTERS.append(cutter)


def array(o, count, dx=0.0, dy=0.0, dz=0.0):
    m = o.modifiers.new('arr', 'ARRAY')
    m.count = count
    m.use_relative_offset = False
    m.use_constant_offset = True
    m.constant_offset_displace = (mm(dx), mm(dy), mm(dz))
    return o


def bake(o, smooth=35):
    activate(o)
    bpy.ops.object.convert(target='MESH')
    if smooth:
        bpy.ops.object.shade_smooth_by_angle(angle=math.radians(smooth))
    return o


def orient(o, xdir, ydir, loc):
    x, y = Vector(xdir), Vector(ydir)
    z = x.cross(y)
    mtx = Matrix((x, y, z)).transposed().to_4x4()
    mtx.translation = Vector(tuple(mm(v) for v in loc))
    o.matrix_world = mtx


def text(body, size, font, mat, xdir, ydir, loc, extrude=0.06, align='CENTER', spacing=1.0):
    bpy.ops.object.text_add()
    t = bpy.context.active_object
    t.data.body = body
    t.data.size = mm(size)
    t.data.extrude = mm(extrude)
    t.data.font = bpy.data.fonts.load(font, check_existing=True)
    t.data.align_x = align
    t.data.align_y = 'CENTER'
    t.data.space_character = spacing
    t.data.materials.append(mat)
    orient(t, xdir, ydir, loc)
    return t


FRONT = ((1, 0, 0), (0, 0, 1))      # face at -Y, read from the RJ45 side
REAR = ((-1, 0, 0), (0, 0, 1))      # face at +Y, read from the USB/LED side
SIDE_PX = ((0, 1, 0), (0, 0, 1))    # face at +X
TOP_F = ((1, 0, 0), (0, 1, 0))      # top, read from the front
TOP_R = ((-1, 0, 0), (0, -1, 0))    # top, read from the rear

# ---------- shared envelope (mm, board centre = origin, cape top side = +Z) ----------
X0, X1 = -21.0, 21.0
YF, YR = -34.6, 31.0
ZB, ZT = -16.0, 21.0
LED_X = (-8.0, -4.3, -0.6)
LED_Z = 2.6


def shell(name, mat, bev, seg, z0=ZB, z1=ZT, inset=0.0, flat_bottom=False):
    o = box(name, X0 + inset, X1 - inset, YF + inset, YR - inset, z0, z1, mat, bev, seg, flat_bottom)
    cut(o, box('cav', -19.0, 19.0, -32.4, 28.8, -14.2, 19.0))
    cut(o, box('rj45', -8.5, 8.5, -40, -30, -14.1, 0.2))
    usb = box('usb', -6.2, 6.2, 26, 40, 11.7, 18.7, bev=2.4, seg=6)
    cut(o, usb)
    for i, x in enumerate(LED_X):
        cut(o, cyl('ledh%d' % i, 1.2, 27, 40, x, LED_Z, 'Y', verts=24))
    return o


def light_pipes(y1):
    cols = ('#38d45a', '#ffa21a', '#ff3b30')
    for i, (x, c) in enumerate(zip(LED_X, cols)):
        m = material('led%d' % i, c, rough=0.2, emit=c, emit_str=18)
        cyl('pipe%d' % i, 1.05, 25.8, y1, x, LED_Z, 'Y', m, verts=24)


def feet(mat):
    for x in (-15, 15):
        for y in (-27, 24):
            o = cyl('foot', 3.2, ZB - 1.0, ZB + 0.2, x, y, 'Z', mat)
            m = o.modifiers.new('bev', 'BEVEL')
            m.width = mm(0.5)
            m.segments = 3


def groove(target, z, depth=0.5, width=0.6):
    g = box('gro', X0 - 3, X1 + 3, YF - 3, YR + 3, z - width / 2, z + width / 2)
    cut(g, box('groin', X0 + depth, X1 - depth, YF + depth, YR - depth, z - 2, z + 2))
    cut(target, g)


# ---------- concepts ----------
def concept_a():
    """Modem: 90s beige desktop modem; the LED face is the 'front', the cable goes in the back."""
    beige = material('beige', '#d9ceb2', rough=0.55, grain=0.25)
    brown = material('brown', '#5b4a3a', rough=0.6)
    smoke = material('smoke', '#1b1714', rough=0.12, coat=0.6)
    cream = material('cream', '#efe6cf', rough=0.5)
    rubber = material('rubber', '#2a2622', rough=0.9)
    body = shell('body', beige, 1.6, 4)
    groove(body, 5.0)
    for x in (-9.5, 9.5):
        s = box('slot', x - 6.5, x + 6.5, -26, -24.5, 18, 23, bev=0.7, seg=4)
        array(s, 8, dy=3.4)
        cut(body, s)
    bake(body)
    bez = box('bezel', -16, 16, 30.4, 31.6, -1.6, 6.8, smoke, 0.7, 4)
    bake(bez)
    light_pipes(31.75)
    for x, lbl in zip(LED_X, ('LNK', '1G', 'ACT')):
        text(lbl, 1.5, MONO, brown, *REAR, (x, 31.03, 8.6))
    text('kebag', 3.6, BOLD_OBL, cream, *REAR, (9.2, 31.65, 3.0))
    plate = box('plate', -9.5, 9.5, 8.5, 18.5, ZT - 0.1, ZT + 0.3, brown, 0.5, 3)
    bake(plate)
    text('1000', 6.2, BOLD_OBL, cream, *TOP_R, (0, 13.6, ZT + 0.32), extrude=0.05)
    text('GIGABIT  ETHERNET', 1.8, MONO, brown, *TOP_R, (0, 5.6, ZT + 0.02), spacing=1.15)
    for y0, c in ((23.6, '#b3202a'), (24.8, '#1f3c78')):
        st = box('stripe', -19.4, 19.4, y0, y0 + 0.7, ZT - 0.05, ZT + 0.07, material('s' + c, c, rough=0.5))
        bake(st, 0)
    feet(rubber)
    return '#9db4c0'


def concept_b():
    """Rams: 60s warm-white appliance, dot grille, grey plinth, one orange dot."""
    white = material('white', '#eeeae0', rough=0.45, grain=0.2)
    grey = material('grey', '#8e8f8b', rough=0.6, grain=0.2)
    orange = material('orange', '#e8590c', rough=0.35)
    dark = material('dark', '#3a3a38', rough=0.6)
    rubber = material('rubber', '#2a2a2a', rough=0.9)
    body = shell('body', white, 4.5, 8, z0=-11.6, flat_bottom=True)
    holes = cyl('hole', 0.75, 17, 24, -13.0, -23.4, 'Z', verts=16)
    array(holes, 11, dx=2.6)
    array(holes, 18, dy=2.6)
    cut(body, holes)
    bake(body)
    plinth = shell('plinth', grey, 1.0, 3, z0=ZB, z1=-11.4, inset=0.8)
    bake(plinth)
    dot = cyl('dot', 2.2, -35.2, -34.0, 13.0, 12.5, 'Y', orange, verts=48)
    m = dot.modifiers.new('bev', 'BEVEL')
    m.width = mm(0.4)
    m.segments = 3
    bake(dot)
    text('kebag logic', 2.7, SANS, dark, *FRONT, (-7.5, -34.63, 12.5), align='CENTER')
    light_pipes(30.95)
    feet(rubber)
    return '#d8c3a0'


def concept_c():
    """Woodgrain: 70s console, satin black ribs, wood front, three stripes."""
    black = material('black', '#161616', rough=0.42, grain=0.2)
    wood = wood_material()
    chrome = material('chrome', '#d8d8d8', rough=0.18, metal=1.0)
    cream = material('cream', '#f2e3c6', rough=0.5)
    rubber = material('rubber', '#202020', rough=0.9)
    body = shell('body', black, 1.2, 3)
    bake(body)
    for i in range(9):
        x = -16 + i * 4
        r = box('rib', x - 0.8, x + 0.8, -11.5, 28.6, ZT - 0.3, ZT + 0.9, black, 0.5, 3)
        bake(r)
    front = box('woodf', X0 - 0.3, X1 + 0.3, YF - 0.9, YF + 0.1, ZB - 0.2, ZT + 1.0, wood, 0.6, 3)
    cut(front, box('rj45w', -8.5, 8.5, -40, -30, -14.1, 0.2))
    bake(front)
    top = box('woodt', X0 - 0.3, X1 + 0.3, YF - 0.9, -12.6, ZT - 0.3, ZT + 1.0, wood, 0.6, 3)
    bake(top)
    trim = box('trim', X0 - 0.35, X1 + 0.35, -12.6, -11.6, ZT - 0.4, ZT + 1.1, chrome, 0.3, 3)
    bake(trim)
    for i, c in enumerate(('#e8590c', '#f59e0b', '#f5d90b')):
        s = box('stripe', X1 - 0.05, X1 + 0.12, -9.0, 27.0, 10.5 - i * 1.9, 11.7 - i * 1.9,
                material('st%d' % i, c, rough=0.4))
        bake(s, 0)
    text('kebag logic', 3.0, BOLD_OBL, cream, *FRONT, (0, YF - 0.95, 13.5))
    text('GIGABIT  ·  TSN', 1.6, MONO, cream, *FRONT, (0, YF - 0.95, 9.0), spacing=1.2)
    light_pipes(31.15)
    feet(rubber)
    return '#e2c98e'


def jack_face():
    blk = material('jackblk', '#0d0d0d', rough=0.55)
    face = box('jackface', -7.6, 7.6, -34.35, -33.6, -13.2, -0.9, blk)
    cut(face, box('plug', -5.9, 5.9, -40, -20, -11.6, -3.4))
    cut(face, box('latch', -3.0, 3.0, -40, -20, -13.0, -11.0))
    bake(face, 0)
    gold = material('gold', '#d4a73a', rough=0.25, metal=1.0)
    for i in range(8):
        x = -4.45 + i * 1.27
        box('pin', x - 0.2, x + 0.2, -31.5, -30.5, -5.0, -3.4, gold)
    box('jackback', -5.9, 5.9, -30.6, -30.4, -13.0, -3.4, blk)


backdrop = {'A': concept_a, 'B': concept_b, 'C': concept_c}[CONCEPT]()
jack_face()
for c in CUTTERS:
    if c.name in bpy.data.objects:
        bpy.data.objects.remove(c, do_unlink=True)

# ---------- studio ----------
floor = box('floor', -1500, 1500, -1500, 1500, ZB - 1.0 - 0.5, ZB - 1.0,
            material('floor', backdrop, rough=0.85))
world = bpy.data.worlds.new('w')
scn.world = world
world.use_nodes = True
bg = world.node_tree.nodes['Background']
bg.inputs['Color'].default_value = (*lin(backdrop), 1)
bg.inputs['Strength'].default_value = 0.12

hero_front = {'A': False, 'B': True, 'C': True}[CONCEPT]
front = hero_front if VIEW == 'hero' else not hero_front
sy = -1 if front else 1
cam_loc = Vector((0.15, 0.25 * sy, 0.15))
if VIEW == 'close':
    cam_loc = Vector((0.085, -0.115, 0.075))
target = Vector((mm(12), mm(-24), mm(10))) if VIEW == 'close' else Vector((0, 0, mm(1.5)))


def aim(o, at):
    d = at - o.location
    o.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()


cam_data = bpy.data.cameras.new('cam')
cam_data.lens = 100 if VIEW == 'close' else 78
cam_data.clip_start = 0.005
cam_data.dof.use_dof = True
cam_data.dof.focus_distance = (cam_loc - target).length
cam_data.dof.aperture_fstop = 64 if VIEW == 'close' else 28
cam = bpy.data.objects.new('cam', cam_data)
scn.collection.objects.link(cam)
cam.location = cam_loc
aim(cam, target)
scn.camera = cam


def area(name, loc, size, power, color='#ffffff'):
    ld = bpy.data.lights.new(name, 'AREA')
    ld.shape = 'DISK'
    ld.size = size
    ld.energy = power
    ld.color = lin(color)
    lo = bpy.data.objects.new(name, ld)
    scn.collection.objects.link(lo)
    lo.location = loc
    aim(lo, target)


side = Vector((cam_loc.y, -cam_loc.x, 0)).normalized()
area('key', cam_loc * 0.8 + side * 0.15 + Vector((0, 0, 0.1)), 0.22, KEY, '#fff2e0')
area('fill', cam_loc * 0.9 - side * 0.18, 0.3, KEY * 0.3, '#e6f0ff')
area('rim', Vector((-cam_loc.x, -cam_loc.y, 0.16)), 0.18, KEY * 0.9)
area('top', Vector((0, 0, 0.32)), 0.4, KEY * 0.6)

r = scn.render
r.engine = 'CYCLES'
scn.cycles.device = 'CPU'
scn.cycles.samples = SAMPLES
scn.cycles.use_denoising = True
r.resolution_x, r.resolution_y = 1600, 1100
r.resolution_percentage = SCALE
r.image_settings.file_format = 'PNG'
r.filepath = OUT
try:
    scn.view_settings.view_transform = 'AgX'
    scn.view_settings.look = 'AgX - Medium High Contrast'
except Exception:
    pass
bpy.ops.render.render(write_still=True)
