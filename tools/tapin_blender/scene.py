"""TapIn scroll story for Blender 5.x: one continuous camera move through a working day (see story.py).

Run: blender -b --factory-startup -P scene.py -- OUT TEX W H SAMPLES [FRAMES] [LOGO_PNG]
FRAMES is a comma list or a range 'a-b'. Units are metres; the terminal (14 x 22 x 2.5 cm) is built in
10 cm units and parented to an empty scaled 0.1. Frames render one by one so per-frame state (screen image,
sun, sky, lights, portal opacity) can be set directly in Python.
"""
import math
import sys
from pathlib import Path

import bpy
from mathutils import Vector, Matrix

sys.path.insert(0, str(Path(__file__).resolve().parent))
import story  # noqa: E402

argv = sys.argv[sys.argv.index('--') + 1:]
OUT, TEX = Path(argv[0]), Path(argv[1])
W, H, SAMPLES = int(argv[2]), int(argv[3]), int(argv[4])


def parse_frames(s):
    out = []
    for part in s.split(','):
        if '-' in part:
            a, b = part.split('-')
            out += list(range(int(a), int(b) + 1))
        elif part:
            out.append(int(part))
    return out


FRAMES = [] if len(argv) > 5 and argv[5] == 'none' else (parse_frames(argv[5]) if len(argv) > 5 and argv[5] else list(range(1, story.FRAMES + 1)))
LOGO = argv[6] if len(argv) > 6 else None
OUT.mkdir(parents=True, exist_ok=True)

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.frame_start, sc.frame_end = 1, story.FRAMES

# ---------------------------------------------------------------- render settings
sc.render.engine = 'CYCLES'
try:
    prefs = bpy.context.preferences.addons['cycles'].preferences
    for kind in ('OPTIX', 'CUDA'):
        try:
            prefs.compute_device_type = kind
        except TypeError:
            continue
        (getattr(prefs, 'refresh_devices', None) or prefs.get_devices)()
        devs = [d for d in prefs.devices if d.type == kind]
        if devs:
            for d in prefs.devices:
                d.use = d.type == kind
            sc.cycles.device = 'GPU'
            print('GPU', kind, [d.name for d in devs])
            break
except Exception as e:
    print('GPU setup failed:', e)
sc.cycles.samples = SAMPLES
sc.cycles.adaptive_threshold = 0.03
sc.cycles.use_denoising = True
sc.cycles.max_bounces = 5
sc.cycles.diffuse_bounces = 3
sc.cycles.glossy_bounces = 3
sc.cycles.transparent_max_bounces = 10
sc.cycles.caustics_reflective = False
sc.cycles.caustics_refractive = False
sc.cycles.blur_glossy = 1.0
sc.render.use_persistent_data = True
sc.render.resolution_x, sc.render.resolution_y = W, H
sc.render.resolution_percentage = 100
sc.render.image_settings.file_format = 'PNG'
sc.render.image_settings.color_mode = 'RGB'
for look in ('AgX - Medium High Contrast', 'Medium High Contrast'):
    try:
        sc.view_settings.view_transform = 'AgX'
        sc.view_settings.look = look
        break
    except TypeError:
        pass


# ---------------------------------------------------------------- helpers
def mat(name, color=(0, 0, 0), rough=0.5, metal=0.0, coat=0.0, emit=None, strength=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*color, 1)
    b.inputs['Roughness'].default_value = rough
    b.inputs['Metallic'].default_value = metal
    b.inputs['Coat Weight'].default_value = coat
    if emit:
        b.inputs['Emission Color'].default_value = (*emit, 1)
        b.inputs['Emission Strength'].default_value = strength
    return m, b


def image_mat(name, path, rough=0.3, emit=0.0, coat=0.0, alpha=False):
    m, b = mat(name, rough=rough, coat=coat)
    nt = m.node_tree
    tex = nt.nodes.new('ShaderNodeTexImage')
    tex.image = bpy.data.images.load(str(path))
    tex.interpolation = 'Cubic'
    if emit:
        b.inputs['Base Color'].default_value = (0.0, 0.0, 0.0, 1)
        nt.links.new(tex.outputs['Color'], b.inputs['Emission Color'])
        b.inputs['Emission Strength'].default_value = emit
    else:
        nt.links.new(tex.outputs['Color'], b.inputs['Base Color'])
    if alpha:
        nt.links.new(tex.outputs['Alpha'], b.inputs['Alpha'])
    return m, b, tex


def noisy(m, b, c0, c1, scale=8.0, bump=0.05, detail=8):
    """Two-tone noise colour + light bump on a Principled material."""
    nt = m.node_tree
    n = nt.nodes.new('ShaderNodeTexNoise')
    n.inputs['Scale'].default_value = scale
    n.inputs['Detail'].default_value = detail
    r = nt.nodes.new('ShaderNodeValToRGB')
    r.color_ramp.elements[0].color = (*c0, 1)
    r.color_ramp.elements[1].color = (*c1, 1)
    nt.links.new(n.outputs['Fac'], r.inputs['Fac'])
    nt.links.new(r.outputs['Color'], b.inputs['Base Color'])
    if bump:
        bp = nt.nodes.new('ShaderNodeBump')
        bp.inputs['Strength'].default_value = bump
        nt.links.new(n.outputs['Fac'], bp.inputs['Height'])
        nt.links.new(bp.outputs['Normal'], b.inputs['Normal'])


def tiles(m, b, c_tile, c_joint, size=(1.2, 1.2), vary=0.08, rough=None):
    """Brick-texture floor tiles on a Principled material (object coordinates, metres)."""
    nt = m.node_tree
    tc = nt.nodes.new('ShaderNodeTexCoord')
    br = nt.nodes.new('ShaderNodeTexBrick')
    br.offset = 0.0
    br.inputs['Scale'].default_value = 1.0
    br.inputs['Brick Width'].default_value = size[0]
    br.inputs['Row Height'].default_value = size[1]
    br.inputs['Mortar Size'].default_value = 0.004
    br.inputs['Bias'].default_value = 0.0
    br.inputs['Color1'].default_value = (*c_tile, 1)
    br.inputs['Color2'].default_value = tuple(c * (1 - vary) for c in c_tile) + (1,)
    br.inputs['Mortar'].default_value = (*c_joint, 1)
    nt.links.new(tc.outputs['Object'], br.inputs['Vector'])
    nt.links.new(br.outputs['Color'], b.inputs['Base Color'])
    bp = nt.nodes.new('ShaderNodeBump')
    bp.inputs['Strength'].default_value = 0.25
    bp.inputs['Distance'].default_value = 0.002
    nt.links.new(br.outputs['Fac'], bp.inputs['Height'])
    nt.links.new(bp.outputs['Normal'], b.inputs['Normal'])


def thin_glass(name, tint=(0.85, 0.92, 0.95), refl=1.0):
    """Architectural glass as one surface: transparent + Fresnel reflection; shadow rays pass straight through."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputMaterial')
    tr = nt.nodes.new('ShaderNodeBsdfTransparent')
    tr.inputs['Color'].default_value = (*tint, 1)
    gl = nt.nodes.new('ShaderNodeBsdfGlossy')
    gl.inputs['Roughness'].default_value = 0.02
    fr = nt.nodes.new('ShaderNodeFresnel')
    fr.inputs['IOR'].default_value = 1.52
    mul = nt.nodes.new('ShaderNodeMath')
    mul.operation = 'MULTIPLY'
    mul.inputs[1].default_value = refl
    nt.links.new(fr.outputs['Fac'], mul.inputs[0])
    mix = nt.nodes.new('ShaderNodeMixShader')
    nt.links.new(mul.outputs['Value'], mix.inputs['Fac'])
    nt.links.new(tr.outputs['BSDF'], mix.inputs[1])
    nt.links.new(gl.outputs['BSDF'], mix.inputs[2])
    lp = nt.nodes.new('ShaderNodeLightPath')
    tr2 = nt.nodes.new('ShaderNodeBsdfTransparent')
    mix2 = nt.nodes.new('ShaderNodeMixShader')
    nt.links.new(lp.outputs['Is Shadow Ray'], mix2.inputs['Fac'])
    nt.links.new(mix.outputs['Shader'], mix2.inputs[1])
    nt.links.new(tr2.outputs['BSDF'], mix2.inputs[2])
    nt.links.new(mix2.outputs['Shader'], out.inputs['Surface'])
    return m


def box(name, size, loc, material, bevel=0.0, segs=4, rot=None):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc)
    o = bpy.context.object
    o.name = name
    o.scale = size
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    if rot:
        o.rotation_euler = [math.radians(a) for a in rot]
    if bevel:
        mod = o.modifiers.new('bevel', 'BEVEL')
        mod.width, mod.segments, mod.limit_method = bevel, segs, 'ANGLE'
    o.data.materials.append(material)
    if bevel:
        bpy.ops.object.shade_smooth()
    return o


def plane(name, w, h, loc, material, parent=None, rot=(90, 0, 0)):
    """Plane facing -Y by default, image up = +Z."""
    bpy.ops.mesh.primitive_plane_add(size=1, location=loc, rotation=[math.radians(a) for a in rot])
    o = bpy.context.object
    o.name = name
    o.scale = (w, h, 1)
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)
    o.data.materials.append(material)
    if parent:
        o.parent = parent
        o.matrix_parent_inverse = parent.matrix_world.inverted()
    return o


def cyl(name, r, depth, loc, material, verts=48, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=depth, vertices=verts, location=loc,
                                        rotation=[math.radians(a) for a in rot])
    o = bpy.context.object
    o.name = name
    o.data.materials.append(material)
    bpy.ops.object.shade_smooth()
    return o


def array(o, count, offset):
    mod = o.modifiers.new('array', 'ARRAY')
    mod.count = count
    mod.use_relative_offset = False
    mod.use_constant_offset = True
    mod.constant_offset_displace = offset
    return o


def key(o, f, loc=None, rot=None, scale=None):
    if loc is not None:
        o.location = loc
        o.keyframe_insert('location', frame=f)
    if rot is not None:
        o.rotation_euler = [math.radians(a) for a in rot]
        o.keyframe_insert('rotation_euler', frame=f)
    if scale is not None:
        o.scale = scale
        o.keyframe_insert('scale', frame=f)


def lerp(a, b, t):
    return a + (b - a) * t


def lerp3(a, b, t):
    return tuple(lerp(x, y, t) for x, y in zip(a, b))


def smooth(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)


# ---------------------------------------------------------------- world (sky gradient driven per frame)
world = bpy.data.worlds.new('World')
sc.world = world
world.use_nodes = True
wn = world.node_tree
bg = wn.nodes['Background']
wtc = wn.nodes.new('ShaderNodeTexCoord')
sep = wn.nodes.new('ShaderNodeSeparateXYZ')
wn.links.new(wtc.outputs['Generated'], sep.inputs['Vector'])
sky = wn.nodes.new('ShaderNodeValToRGB')
sky.color_ramp.elements[0].position = 0.0
sky.color_ramp.elements[1].position = 0.45
sky.color_ramp.elements.new(0.08)
wn.links.new(sep.outputs['Z'], sky.inputs['Fac'])
wn.links.new(sky.outputs['Color'], bg.inputs['Color'])


def set_sky(horizon, mid, zenith, strength):
    e = sky.color_ramp.elements
    e[0].color, e[1].color, e[2].color = (*horizon, 1), (*mid, 1), (*zenith, 1)
    bg.inputs['Strength'].default_value = strength


# ---------------------------------------------------------------- materials
plaza_m, plaza_b = mat('Pavers', rough=0.62)
tiles(plaza_m, plaza_b, (0.30, 0.29, 0.27), (0.12, 0.12, 0.12), size=(0.6, 0.3), vary=0.12)
floor_m, floor_b = mat('LobbyStone', rough=0.16, coat=0.25)
tiles(floor_m, floor_b, (0.50, 0.47, 0.43), (0.30, 0.29, 0.27), size=(1.2, 1.2), vary=0.05)
plaster_m, plaster_b = mat('Plaster', rough=0.85)
noisy(plaster_m, plaster_b, (0.62, 0.60, 0.57), (0.66, 0.64, 0.61), scale=3, bump=0.02)
ceiling_m, _ = mat('Ceiling', (0.75, 0.74, 0.72), rough=0.9)
micro_m, micro_b = mat('Microcement', rough=0.7)
noisy(micro_m, micro_b, (0.33, 0.31, 0.29), (0.40, 0.38, 0.35), scale=2.5, bump=0.03, detail=10)
cladding_m, cladding_b = mat('Cladding', rough=0.55)
noisy(cladding_m, cladding_b, (0.16, 0.16, 0.17), (0.21, 0.21, 0.22), scale=1.5, bump=0.02)
frame_m, _ = mat('Mullion', (0.03, 0.032, 0.035), rough=0.35, metal=0.9)
wood_m, wood_b = mat('Oak', rough=0.45, coat=0.15)
noisy(wood_m, wood_b, (0.24, 0.13, 0.06), (0.36, 0.21, 0.10), scale=40, bump=0.01, detail=4)
desk_m, _ = mat('DeskSolid', (0.82, 0.81, 0.79), rough=0.25, coat=0.3)
dark_m, _ = mat('Dark', (0.015, 0.016, 0.018), rough=0.5)
glass_m = thin_glass('FacadeGlass', refl=0.9)
door_glass_m = thin_glass('DoorGlass', tint=(0.9, 0.95, 0.96), refl=0.8)
led_warm_m, led_warm_b = mat('CeilingLED', (0, 0, 0), emit=(1.0, 0.86, 0.7), strength=6.0)
led_upper_m, led_upper_b = mat('UpperLED', (0, 0, 0), emit=(1.0, 0.92, 0.82), strength=3.0)
bollard_glow_m, bollard_glow_b = mat('BollardGlow', (0, 0, 0), emit=(1.0, 0.75, 0.45), strength=0.0)
leaf_m, leaf_b = mat('Leaves', rough=0.6)
noisy(leaf_m, leaf_b, (0.03, 0.08, 0.03), (0.07, 0.16, 0.05), scale=30, bump=0.4)
pot_m, _ = mat('Pot', (0.05, 0.05, 0.055), rough=0.4)

# ---------------------------------------------------------------- site + building
plane('Plaza', 80, 50, (0, -25, 0), plaza_m, rot=(0, 0, 0))
plane('LobbyFloor', 20, 10, (0, 5, 0.002), floor_m, rot=(0, 0, 0))
# facade: glass panels around the door opening (x -1.25..1.25, up to 2.75 m)
plane('GlassL', 8.75, 9.0, (-5.625, 0, 4.5), glass_m)
plane('GlassR', 8.75, 9.0, (5.625, 0, 4.5), glass_m)
plane('GlassTop', 2.5, 6.25, (0, 0, 2.75 + 3.125), glass_m)
for side in (-1, 1):
    m = box(f'Mullions{side}', (0.07, 0.14, 9.0), (side * 10.0, 0, 4.5), frame_m)
    array(m, 6, (-side * 1.75, 0, 0))
box('Transom', (20.1, 0.14, 0.08), (0, 0, 2.75), frame_m)
box('Spandrel', (20.1, 0.3, 0.55), (0, -0.05, 4.55), cladding_m)
box('Parapet', (20.6, 0.4, 0.7), (0, -0.05, 9.25), cladding_m)
box('Roof', (20.6, 12.4, 0.3), (0, 6.0, 9.1), cladding_m)
for side in (-1, 1):
    box(f'Wing{side}', (6.0, 12.4, 9.6), (side * 13.3, 6.0, 4.8), cladding_m)
    box(f'Fin{side}', (0.35, 0.8, 9.6), (side * 10.32, -0.25, 4.8), frame_m)
# canopy over the entrance with downlights
box('Canopy', (6.0, 2.6, 0.22), (0, -1.25, 3.35), cladding_m)
canopy_lights = []
for x in (-1.8, 0, 1.8):
    o = cyl(f'Downlight{x}', 0.09, 0.02, (x, -1.4, 3.235), led_warm_m, verts=24)
    canopy_lights.append(o)
# sliding doors (two leaves, framed)
doors = []
for side in (-1, 1):
    leaf = box(f'DoorFrame{side}', (1.22, 0.06, 2.72), (side * 0.61, -0.09, 1.36), frame_m)
    leaf.modifiers.new('solidify', 'WIREFRAME').thickness = 0.06
    gl = plane(f'DoorGlass{side}', 1.16, 2.66, (side * 0.61, -0.09, 1.36), door_glass_m)
    gl.parent = leaf
    gl.matrix_parent_inverse = leaf.matrix_world.inverted()
    doors.append((side, leaf))
# bollard lights along the plaza
bollards = []
for x in (-6.5, -3.5, 3.5, 6.5):
    cyl(f'Bollard{x}', 0.09, 0.9, (x, -4.2, 0.45), frame_m, verts=24)
    bollards.append(cyl(f'BollardLamp{x}', 0.092, 0.12, (x, -4.2, 0.78), bollard_glow_m, verts=24))
# planters at the facade
for x in (-4.5, 4.5):
    box(f'Planter{x}', (2.2, 0.8, 0.5), (x, -1.4, 0.25), cladding_m, bevel=0.03)
    for i, (dx, s) in enumerate(((-0.6, 0.42), (0.05, 0.5), (0.65, 0.38))):
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=3, radius=s, location=(x + dx, -1.4, 0.5 + s * 0.8))
        o = bpy.context.object
        o.data.materials.append(leaf_m)
        o.modifiers.new('disp', 'DISPLACE').strength = 0.08
        bpy.ops.object.shade_smooth()

# ---------------------------------------------------------------- lobby interior
box('Ceiling', (20.0, 10.0, 0.1), (0, 5.0, 4.35), ceiling_m)
box('SlabUpper', (20.0, 10.0, 0.1), (0, 5.0, 4.85), ceiling_m)
box('CeilingUpper', (20.0, 10.0, 0.1), (0, 5.0, 8.8), ceiling_m)
box('BackUpper', (20.0, 0.1, 4.0), (0, 9.8, 6.8), dark_m)
for x in (-7.5, -4.5, -1.5, 1.5, 4.5, 7.5):
    box(f'LED{x}', (0.06, 8.6, 0.03), (x, 5.2, 4.285), led_warm_m)
    box(f'UpperLED{x}', (0.08, 8.0, 0.03), (x, 5.0, 8.735), led_upper_m)
box('WallL', (0.1, 10.0, 4.4), (-10.0, 5.0, 2.2), plaster_m)
box('WallR', (0.1, 10.0, 4.4), (10.0, 5.0, 2.2), plaster_m)
box('BackWall', (20.0, 0.1, 4.4), (0, 10.05, 2.2), dark_m)
slat = box('Slat', (0.045, 0.05, 4.3), (-9.9, 9.97, 2.15), wood_m)
array(slat, 199, (0.1, 0, 0))
# terminal wall: free-standing microcement wall on the right, front face at y = 4.0
box('TerminalWall', (4.8, 0.3, 4.3), (3.2, 4.15, 2.15), micro_m)
box('WallLightSlot', (4.6, 0.04, 0.03), (3.2, 3.99, 3.95), led_warm_m)
# reception desk + laptop on the left
desk = box('Desk', (2.8, 0.8, 1.05), (-3.2, 6.6, 0.525), desk_m, bevel=0.02)
box('DeskTop', (2.9, 0.9, 0.04), (-3.2, 6.6, 1.07), wood_m, bevel=0.01)
box('DeskKick', (2.7, 0.7, 0.08), (-3.2, 6.6, 0.04), dark_m)
alu_m, _ = mat('Aluminium', (0.55, 0.56, 0.58), rough=0.28, metal=1.0)
LAPTOP = Vector((-3.2, 6.55, 1.09))
box('LaptopBase', (0.34, 0.24, 0.012), LAPTOP + Vector((0, 0, 0.006)), alu_m, bevel=0.004)
lid = box('LaptopLid', (0.34, 0.008, 0.22), LAPTOP + Vector((0, 0.12, 0.11)), alu_m, bevel=0.004)
report_m, report_b, report_tex = image_mat('Report', TEX / 'report_00.png', rough=0.1, emit=1.6, coat=0.5)
rep = plane('ReportScreen', 0.312, 0.195, LAPTOP + Vector((0, 0.115, 0.113)), report_m)
for o in (lid, rep):
    o.rotation_euler = (math.radians(-15), 0, 0)
    o.location = LAPTOP + Vector((0, 0.12, 0)) + Matrix.Rotation(math.radians(-15), 3, 'X') @ (o.location - LAPTOP - Vector((0, 0.12, 0)))
# indoor planters
for x, y in ((-8.6, 1.4), (8.6, 1.4), (-6.0, 8.8)):
    cyl(f'Pot{x}', 0.35, 0.8, (x, y, 0.4), pot_m)
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=3, radius=0.55, location=(x, y, 1.25))
    o = bpy.context.object
    o.scale = (1, 1, 1.25)
    o.data.materials.append(leaf_m)
    o.modifiers.new('disp', 'DISPLACE').strength = 0.1
    bpy.ops.object.shade_smooth()
# bench
box('Bench', (2.0, 0.5, 0.06), (-7.6, 5.0, 0.45), wood_m, bevel=0.01)
box('BenchLegs', (1.8, 0.4, 0.42), (-7.6, 5.0, 0.21), frame_m)

# ---------------------------------------------------------------- TapIn terminal (10 cm units under a 0.1 empty)
TERM = Vector((1.7, 4.0 - 0.0135, 1.35))
root = bpy.data.objects.new('TerminalRoot', None)
sc.collection.objects.link(root)
term_objs = []


def t_obj(o):
    term_objs.append(o)
    return o


body_m, _ = mat('SatinBlack', (0.012, 0.013, 0.016), rough=0.32, coat=0.35)
tglass_m, _ = mat('TermGlass', (0.004, 0.004, 0.005), rough=0.04, coat=1.0)
metal_m, _ = mat('Gunmetal', (0.16, 0.165, 0.175), rough=0.3, metal=1.0)
pad_m, _ = mat('Sensor', (0.02, 0.022, 0.026), rough=0.55)
t_obj(box('Body', (1.4, 0.25, 2.2), (0, 0, 0), body_m, bevel=0.1, segs=8))
t_obj(box('TGlass', (1.3, 0.02, 2.1), (0, -0.126, 0), tglass_m, bevel=0.06, segs=6))
t_obj(box('Trim', (1.42, 0.03, 2.22), (0, 0.11, 0), metal_m, bevel=0.1, segs=8))
SCREEN_EMIT = 2.4
screen_m, screen_b, screen_tex = image_mat('Screen', TEX / 'screen_sync.png', rough=0.06, emit=SCREEN_EMIT, coat=1.0)
t_obj(plane('Screen', 1.14, 0.76, (0, -0.1375, 0.58), screen_m))
nfc_m, nfc_b, nfc_tex = image_mat('NFC', TEX / 'nfc.png', rough=0.08, emit=1.0, coat=1.0)
mix = nfc_m.node_tree.nodes.new('ShaderNodeMix')
mix.data_type = 'RGBA'
mix.blend_type = 'MULTIPLY'
mix.inputs['Factor'].default_value = 1.0
mix.inputs[7].default_value = (1.0, 0.45, 0.03, 1)
nfc_m.node_tree.links.new(nfc_tex.outputs['Color'], mix.inputs[6])
nfc_m.node_tree.links.new(mix.outputs[2], nfc_b.inputs['Emission Color'])
t_obj(plane('NFC', 0.62, 0.62, (0, -0.1375, -0.3), nfc_m))
bpy.ops.mesh.primitive_cylinder_add(radius=0.085, depth=0.02, vertices=48, location=(0, -0.13, 1.0), rotation=(math.radians(90), 0, 0))
o = bpy.context.object
o.data.materials.append(metal_m)
t_obj(o)
lens_m, _ = mat('Lens', (0.0, 0.0, 0.004), rough=0.02, coat=1.0)
bpy.ops.mesh.primitive_uv_sphere_add(radius=0.05, location=(0, -0.13, 1.0))
o = bpy.context.object
o.scale = (1, 0.45, 1)
o.data.materials.append(lens_m)
t_obj(o)
led_m, led_b = mat('LED', (0, 0, 0), emit=(0.15, 1.0, 0.35), strength=0.0)
bpy.ops.mesh.primitive_uv_sphere_add(radius=0.018, location=(0.16, -0.13, 1.0))
bpy.context.object.data.materials.append(led_m)
t_obj(bpy.context.object)
t_obj(box('FingerPad', (0.34, 0.03, 0.26), (0, -0.13, -0.86), pad_m, bevel=0.1, segs=8))
ring_m, ring_b = mat('PadRing', (0, 0, 0), emit=(1.0, 0.45, 0.03), strength=0.6)
bpy.ops.mesh.primitive_torus_add(major_radius=0.165, minor_radius=0.008, location=(0, -0.146, -0.86), rotation=(math.radians(90), 0, 0))
o = bpy.context.object
o.scale = (1.0, 0.78, 1)
o.data.materials.append(ring_m)
t_obj(o)
bar_m, bar_b = mat('Bar', (0, 0, 0), emit=(1.0, 0.45, 0.03), strength=4.0)
t_obj(box('Bar', (0.9, 0.02, 0.025), (0, -0.115, -1.075), bar_m, bevel=0.01, segs=3))
if LOGO:
    lm, lb, _ = image_mat('LogoDecal', LOGO, rough=0.4, alpha=True)
    t_obj(plane('LogoDecal', 0.16, 0.16, (-0.42, -0.137, 1.0), lm))

# card + phone (10 cm units, children of the terminal root)
card_back_m, _ = mat('PVC', (0.62, 0.63, 0.65), rough=0.3, coat=0.4)
card = t_obj(box('Card', (0.856, 0.008, 0.54), (3.6, -1.2, -0.6), card_back_m, bevel=0.03, segs=6))
card_face_m, _, card_tex = image_mat('CardFace', TEX / 'card_0142.png', rough=0.35, coat=0.3)
plane('CardFace', 0.82, 0.517, card.location + Vector((0, -0.0045, 0)), card_face_m, parent=card)
phone_m, _ = mat('PhoneFrame', (0.05, 0.05, 0.055), rough=0.22, metal=1.0)
phone = t_obj(box('Phone', (0.72, 0.08, 1.5), (0.2, -1.2, -3.6), phone_m, bevel=0.1, segs=8))
pscreen_m, _, _ = image_mat('PhoneScreen', TEX / 'phone.png', rough=0.04, emit=1.4, coat=1.0)
plane('PhoneScreen', 0.66, 1.42, phone.location + Vector((0, -0.041, 0)), pscreen_m, parent=phone)
bpy.ops.object.light_add(type='POINT', location=(0, -0.45, -0.3))
tap_light = t_obj(bpy.context.object)
tap_light.data.color = (1.0, 0.55, 0.12)
tap_light.data.shadow_soft_size = 0.2
tap_light.data.energy = 0
for o in term_objs:
    o.parent = root
root.location = TERM
root.scale = (0.1, 0.1, 0.1)

# tap choreography (terminal units). Cards come from the right, phones from below.
TAP = (0, -0.22, -0.3)
CARD_OFF = [(3.8, -1.6, -0.9), (8, 14, 30)]
PHONE_OFF = [(0.4, -1.6, -4.2), (-14, 0, 6)]
key(card, 1, loc=CARD_OFF[0], rot=CARD_OFF[1])
key(phone, 1, loc=PHONE_OFF[0], rot=PHONE_OFF[1])
for f, method, sid, dept, kind in story.PUNCHES:
    if method == 'card':
        key(card, f - 4, loc=CARD_OFF[0], rot=CARD_OFF[1])
        key(card, f, loc=TAP, rot=(0, 0, 0))
        key(card, f + 1, loc=(0, -0.25, -0.3), rot=(0, 0, 0))
        key(card, f + 5, loc=CARD_OFF[0], rot=CARD_OFF[1])
    elif method == 'phone':
        key(phone, f - 4, loc=PHONE_OFF[0], rot=PHONE_OFF[1])
        key(phone, f, loc=(0, -0.26, -0.45), rot=(0, 0, 0))
        key(phone, f + 1, loc=(0, -0.29, -0.45), rot=(0, 0, 0))
        key(phone, f + 5, loc=PHONE_OFF[0], rot=PHONE_OFF[1])

# ---------------------------------------------------------------- the TapIn mark, floating outside (metres)
LOGO_C = Vector((0.0, -7.0, 2.0))
U = 0.024   # metres per icon unit (100-unit tile)


def icon_xy(ux, uy):
    return LOGO_C + Vector(((ux - 50) * U, 0, (50 - uy) * U))


mark_white_m, mark_white_b = mat('MarkWhite', (0.9, 0.9, 0.92), rough=0.25, coat=0.6, emit=(1, 1, 1), strength=0.12)
mark_amber_m, mark_amber_b = mat('MarkAmber', (1.0, 0.45, 0.03), rough=0.3, emit=(1.0, 0.42, 0.02), strength=1.3)
DEPTH = 0.16
for name, (x0, y0, x1, y1) in (('MarkBar', (20, 28, 62, 39)), ('MarkStem', (35.5, 28, 46.5, 76))):
    c = (icon_xy(x0, y0) + icon_xy(x1, y1)) / 2
    box(name, ((x1 - x0) * U, DEPTH, (y1 - y0) * U), c, mark_white_m, bevel=5.4 * U, segs=8)
ARCS = [((67, 33.5), 8.75), ((76, 33.5), 15.0)]
for i, ((cx, cy), r) in enumerate(ARCS):
    cu = bpy.data.curves.new(f'Arc{i}', 'CURVE')
    cu.dimensions = '3D'
    cu.bevel_depth = 3.0 * U
    cu.bevel_resolution = 6
    sp = cu.splines.new('POLY')
    pts = [math.radians(a) for a in range(-70, 71, 4)]
    sp.points.add(len(pts) - 1)
    for p, a in zip(sp.points, pts):
        v = icon_xy(cx, cy) + Vector((math.cos(a) * r * U, 0, math.sin(a) * r * U))
        p.co = (*v, 1)
    o = bpy.data.objects.new(f'Arc{i}', cu)
    sc.collection.objects.link(o)
    o.data.materials.append(mark_amber_m)
    for a in (-70, 70):
        v = icon_xy(cx, cy) + Vector((math.cos(math.radians(a)) * r * U, 0, math.sin(math.radians(a)) * r * U))
        bpy.ops.mesh.primitive_uv_sphere_add(radius=3.0 * U, location=v, segments=24, ring_count=12)
        bpy.context.object.data.materials.append(mark_amber_m)
        bpy.ops.object.shade_smooth()
bpy.ops.object.light_add(type='POINT', location=icon_xy(75, 34) + Vector((0, -0.5, 0)))
mark_light = bpy.context.object
mark_light.data.color = (1.0, 0.5, 0.1)
mark_light.data.shadow_soft_size = 0.4
mark_light.data.energy = 40

# ---------------------------------------------------------------- the data room (far away, behind a portal)
D = Vector((0.0, 300.0, 2.0))
navy_m, navy_b = mat('DataNavy', (0.01, 0.014, 0.025), rough=0.9, emit=(0.02, 0.03, 0.06), strength=1.0)
room = box('DataRoom', (80, 80, 30), D + Vector((0, 25, 10)), navy_m)
room.modifiers.new('solid', 'SOLIDIFY').thickness = 0.5
dfloor_m, dfloor_b = mat('DataFloor', (0.008, 0.011, 0.02), rough=0.12, coat=0.6)
nt = dfloor_m.node_tree
tc = nt.nodes.new('ShaderNodeTexCoord')
br = nt.nodes.new('ShaderNodeTexBrick')
br.inputs['Brick Width'].default_value = 1.0
br.inputs['Row Height'].default_value = 1.0
br.inputs['Mortar Size'].default_value = 0.012
br.offset = 0.0
br.inputs['Color1'].default_value = (0, 0, 0, 1)
br.inputs['Color2'].default_value = (0, 0, 0, 1)
br.inputs['Mortar'].default_value = (0.05, 0.09, 0.2, 1)
nt.links.new(tc.outputs['Object'], br.inputs['Vector'])
nt.links.new(br.outputs['Color'], dfloor_b.inputs['Emission Color'])
dfloor_b.inputs['Emission Strength'].default_value = 1.5
plane('DataFloor', 60, 60, D + Vector((0, 20, -1.6)), dfloor_m, rot=(0, 0, 0))
portal_m = bpy.data.materials.new('Portal')
portal_m.use_nodes = True
pn = portal_m.node_tree
pn.nodes.clear()
p_out = pn.nodes.new('ShaderNodeOutputMaterial')
p_tex = pn.nodes.new('ShaderNodeTexImage')
p_tex.image = bpy.data.images.load(str(TEX / 'screen_sync.png'))
p_em = pn.nodes.new('ShaderNodeEmission')
p_em.inputs['Strength'].default_value = SCREEN_EMIT
pn.links.new(p_tex.outputs['Color'], p_em.inputs['Color'])
p_tr = pn.nodes.new('ShaderNodeBsdfTransparent')
p_mix = pn.nodes.new('ShaderNodeMixShader')
pn.links.new(p_tr.outputs['BSDF'], p_mix.inputs[1])
pn.links.new(p_em.outputs['Emission'], p_mix.inputs[2])
pn.links.new(p_mix.outputs['Shader'], p_out.inputs['Surface'])
plane('Portal', 0.114, 0.076, D, portal_m)

# month bars: 22 working days, stacked present (green) / late (amber) / absent (grey)
GREEN, AMBER, GREY = (0.13, 0.77, 0.37), (1.0, 0.55, 0.04), (0.28, 0.32, 0.4)


def bar_mat(name, c, s):
    m, b = mat(name, tuple(x * 0.3 for x in c), rough=0.2, coat=0.8, emit=c, strength=s)
    return m


bm = {'p': bar_mat('BarPresent', GREEN, 0.45), 'l': bar_mat('BarLate', AMBER, 0.9), 'a': bar_mat('BarAbsent', GREY, 0.35)}
bars = []
import random  # noqa: E402
rnd = random.Random(7)
N_DAYS = 22
for i in range(N_DAYS):
    x = (i - (N_DAYS - 1) / 2) * 0.5
    y = 7.0 + abs(x) * 0.25
    present = 2.3 + rnd.uniform(-0.25, 0.15)
    late = rnd.choice((0.0, 0.0, 0.08, 0.14, 0.22))
    absent = rnd.choice((0.0, 0.0, 0.0, 0.07, 0.12))
    z = 0.0
    start = 128 + i * 1.0
    for kind, h in (('p', present), ('l', late), ('a', absent)):
        if h <= 0:
            continue
        o = box(f'Day{i}{kind}', (0.32, 0.32, h), D + Vector((x, y, -1.6)), bm[kind], bevel=0.012, segs=2)
        # every segment's origin sits at the column foot, so scaling the column keeps the stack together
        o.data.transform(Matrix.Translation((0, 0, z + h / 2)))
        key(o, 1, scale=(1, 1, 0.001))
        key(o, int(start), scale=(1, 1, 0.001))
        key(o, int(start) + 12, scale=(1, 1, 1))
        z += h
    z -= 1.6
    bars.append((x, y, z))
# light streaks: punches flying from the portal to the bar tops
streak_m, _ = mat('Streak', (0, 0, 0), emit=(1.0, 0.62, 0.2), strength=7.0)
for j in range(70):
    s = 124 + rnd.uniform(0, 28)
    bx, by, bz = bars[rnd.randrange(N_DAYS)]
    a = D + Vector((rnd.uniform(-0.6, 0.6), 0.6, rnd.uniform(-0.6, 0.4)))
    b = D + Vector((bx, by, bz))
    bpy.ops.mesh.primitive_uv_sphere_add(radius=1, segments=12, ring_count=6, location=a)
    o = bpy.context.object
    o.data.materials.append(streak_m)
    d = (b - a).normalized()
    o.rotation_euler = d.to_track_quat('Z', 'Y').to_euler()
    o.keyframe_insert('rotation_euler', frame=1)
    off = (0.0001, 0.0001, 0.0001)
    on = (0.008, 0.008, 0.16)
    key(o, 1, loc=a, scale=off)
    key(o, int(s), loc=a, scale=off)
    key(o, int(s) + 1, loc=a, scale=on)
    key(o, int(s) + 7, loc=b, scale=on)
    key(o, int(s) + 8, loc=b, scale=off)
    for fc in o.animation_data.action.fcurves if hasattr(o.animation_data.action, 'fcurves') else []:
        for kp in fc.keyframe_points:
            kp.interpolation = 'LINEAR'
bpy.ops.object.light_add(type='AREA', location=D + Vector((0, 6, 5)), rotation=(0, 0, 0))
data_light = bpy.context.object
data_light.data.size = 12
data_light.data.energy = 600
data_light.data.color = (0.6, 0.7, 1.0)

# ---------------------------------------------------------------- lights (states set per frame)
bpy.ops.object.light_add(type='SUN')
sun = bpy.context.object
sun.data.angle = math.radians(1.2)
lobby_lights = []
for x in (-6, -1.5, 3):
    for y in (2.5, 6.5):
        bpy.ops.object.light_add(type='AREA', location=(x, y, 4.2))
        o = bpy.context.object
        o.data.shape = 'RECTANGLE'
        o.data.size, o.data.size_y = 3.0, 2.0
        o.data.color = (1.0, 0.86, 0.72)
        lobby_lights.append(o)
bpy.ops.object.light_add(type='SPOT', location=(1.7, 3.3, 3.9))
term_spot = bpy.context.object
term_spot.data.spot_size = math.radians(40)
term_spot.data.spot_blend = 0.6
term_spot.data.color = (1.0, 0.88, 0.75)
term_spot.rotation_euler = (math.radians(22), 0, 0)
bpy.ops.object.light_add(type='AREA', location=(0, -4, 3.0), rotation=(math.radians(-80), 0, 0))
plaza_fill = bpy.context.object
plaza_fill.data.size = 10


def sun_dir(az, el):
    """Direction the sunlight travels: az 0 = straight into the facade (+Y), positive = from the left."""
    a, e = math.radians(az), math.radians(el)
    return Vector((math.sin(a) * math.cos(e), math.cos(a) * math.cos(e), -math.sin(e)))


STATES = {  # sky horizon, mid, zenith, sky strength, sun az, el, colour, strength, lobby W, LED, exposure
    'dawn':    ((0.9, 0.45, 0.25), (0.25, 0.25, 0.38), (0.04, 0.06, 0.15), 0.45, 35, 4, (1.0, 0.5, 0.25), 2.0, 120, 5.0, -0.4),
    'morning': ((1.0, 0.8, 0.62), (0.5, 0.62, 0.85), (0.14, 0.28, 0.6), 1.0, 40, 16, (1.0, 0.85, 0.68), 4.0, 60, 3.0, -0.5),
    'evening': ((1.0, 0.42, 0.16), (0.45, 0.3, 0.38), (0.08, 0.1, 0.25), 0.6, -40, 7, (1.0, 0.45, 0.18), 3.5, 120, 5.0, -0.4),
    'night':   ((0.05, 0.045, 0.07), (0.015, 0.02, 0.04), (0.004, 0.006, 0.015), 0.35, -40, -10, (1, 1, 1), 0.0, 160, 7.0, -0.2),
}
# (frame, state) keyframes; blended linearly between neighbours
TIMELINE = [(1, 'dawn'), (30, 'dawn'), (70, 'morning'), (124, 'morning'), (161, 'evening'), (200, 'evening'), (226, 'night'), (240, 'night')]


def state_at(f):
    for (fa, a), (fb, b) in zip(TIMELINE, TIMELINE[1:]):
        if fa <= f <= fb:
            t = smooth((f - fa) / max(1, fb - fa))
            A, B = STATES[a], STATES[b]
            return [lerp3(x, y, t) if isinstance(x, tuple) else lerp(x, y, t) for x, y in zip(A, B)]
    return list(STATES['night'])


def apply_light(f):
    hz, mid, zen, ss, az, el, sc_col, s_str, lobby_w, led, expo = state_at(f)
    set_sky(hz, mid, zen, ss)
    d = sun_dir(az, el)
    sun.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
    sun.data.color = sc_col
    sun.data.energy = max(0.0, s_str) if el > -2 else 0.0
    for o in lobby_lights:
        o.data.energy = lobby_w
    led_warm_b.inputs['Emission Strength'].default_value = led
    led_upper_b.inputs['Emission Strength'].default_value = led * 0.6
    night = smooth((f - 200) / 26)
    bollard_glow_b.inputs['Emission Strength'].default_value = 12 * night
    plaza_fill.data.energy = 60 if (f < 40 or f > 215) else 0
    term_spot.data.energy = 30 + 30 * night
    sc.view_settings.exposure = expo


# ---------------------------------------------------------------- camera
target = bpy.data.objects.new('Target', None)
sc.collection.objects.link(target)
bpy.ops.object.camera_add()
cam = bpy.context.object
sc.camera = cam
cam.data.lens = 32
cam.data.clip_start = 0.01
cam.data.clip_end = 400
cam.data.dof.use_dof = True
cam.data.dof.focus_object = target
cam.data.dof.aperture_fstop = 4.0
con = cam.constraints.new('TRACK_TO')
con.target, con.track_axis, con.up_axis = target, 'TRACK_NEGATIVE_Z', 'UP_Y'

SCR = TERM + Vector((0, -0.01375, 0.058))      # terminal screen centre (world)
DIVE = 0.085                                    # camera distance from the screen when it fills the frame
GAP = icon_xy(80, 33.5)   # between the two arcs, level with their centres
L = lambda x, y, z: Vector((x, y, z))  # noqa: E731

SHOTS = [
    # morning: through the mark, up to the doors, into the lobby
    (1, L(-1.3, -12.8, 1.8), LOGO_C + L(0.3, 0, 0.1)),
    (12, GAP + L(-0.25, -1.6, 0.05), GAP + L(0.1, 3, 0)),
    (20, GAP + L(0, 0.2, 0), L(0.4, 0, 1.9)),
    (34, L(0.3, -4.2, 1.75), L(0.1, 1, 1.55)),
    (48, L(0.15, -1.6, 1.62), L(0.4, 3, 1.5)),
    (58, SCR + L(-0.75, -1.45, 0.12), SCR + L(-0.3, 0, -0.06)),
    (84, SCR + L(-0.42, -0.62, 0.06), SCR + L(-0.17, 0, -0.07)),
    (110, SCR + L(-0.2, -0.38, 0.03), SCR + L(-0.09, 0, -0.06)),
    (117, SCR + L(0, -0.3, 0.01), SCR),
    (124, SCR + L(0, -DIVE, 0), SCR),
    # data room
    (125, D + L(0, -DIVE, 0), D),
    (131, D + L(0, 1.4, -0.1), D + L(0, 7, -0.2)),
    (146, D + L(3.4, 1.2, 0.9), D + L(-0.4, 7, -0.3)),
    (154, D + L(0.6, 1.2, 0.05), D + L(0, 7, -0.1)),
    (160, D + L(0, -DIVE, 0), D),
    # evening: back out of the screen, tap out
    (161, SCR + L(0, -DIVE, 0), SCR),
    (168, SCR + L(-0.25, -0.75, 0.05), SCR + L(-0.06, 0, -0.05)),
    (196, SCR + L(-0.62, -0.8, 0.1), SCR + L(-0.2, 0, -0.07)),
    # to the laptop on the reception desk, then back out of the building at night
    (206, L(-1.4, 4.4, 1.65), LAPTOP + L(0.05, 0.1, 0.12)),
    (214, L(-3.05, 5.95, 1.38), LAPTOP + L(0.0, 0.1, 0.11)),
    (222, L(-3.18, 6.12, 1.3), LAPTOP + L(0.0, 0.1, 0.11)),
    (228, L(-0.9, 2.2, 1.75), L(-1.2, 6.5, 1.4)),
    (233, L(0.1, -1.8, 1.9), L(0.2, 3, 1.6)),
    (237, GAP + L(0, 0.2, 0), L(0.3, 2, 1.9)),
    (240, L(-1.3, -12.8, 1.8), LOGO_C + L(0.3, 0, 0.1)),
]
for f, c, t in SHOTS:
    key(cam, f, loc=c)
    key(target, f, loc=t)
# hard cuts at the portals: constant interpolation across 124->125 and 160->161
for o in (cam, target):
    act = o.animation_data.action
    fcs = act.fcurves if hasattr(act, 'fcurves') else [fc for layer in act.layers for st in layer.strips for cb in st.channelbags for fc in cb.fcurves]
    for fc in fcs:
        for kp in fc.keyframe_points:
            if int(kp.co[0]) in (124, 160):
                kp.interpolation = 'CONSTANT'

# doors: open as the camera arrives, stay open
for side, leaf in doors:
    key(leaf, 1, loc=leaf.location.copy())
    key(leaf, 38, loc=leaf.location.copy())
    key(leaf, 50, loc=leaf.location + Vector((side * 1.18, 0, 0)))

# tap light + NFC pulses, LED for the face check, pad ring for fingerprints
tap_e = []
for f, method, *_ in story.PUNCHES:
    tap_e.append((f, method))


def apply_terminal(f):
    e_tap, e_nfc, e_led, e_ring = 0.0, 1.0, 0.0, 0.6
    for at, method in tap_e:
        k = 1 - (f - at) / 4 if at <= f < at + 4 else 0.0
        if k <= 0:
            continue
        if method in ('card', 'phone'):
            e_tap, e_nfc = max(e_tap, 0.12 * k), max(e_nfc, 1 + 8 * k)
        elif method == 'face':
            e_led = max(e_led, 25 * k)
        else:
            e_ring = max(e_ring, 0.6 + 8 * k)
    for obj, meth in ((card, 'card'), (phone, 'phone')):
        show = any(p[1] == meth and p[0] - 4 <= f <= p[0] + 5 for p in story.PUNCHES)
        obj.hide_render = not show
        for ch in obj.children:
            ch.hide_render = not show
    screen_b.inputs['Coat Weight'].default_value = 0.0 if (112 <= f <= 124 or 161 <= f <= 170) else 1.0
    tap_light.data.energy = e_tap
    nfc_b.inputs['Emission Strength'].default_value = e_nfc
    led_b.inputs['Emission Strength'].default_value = e_led
    ring_b.inputs['Emission Strength'].default_value = e_ring
    # card face matches whoever is tapping next
    nxt = [p for p in story.PUNCHES if p[1] == 'card' and p[0] + 5 >= f]
    if nxt:
        card_tex.image = img(TEX / f'card_{nxt[0][2]}.png')


_imgs = {}


def img(path):
    path = str(path)
    if path not in _imgs:
        _imgs[path] = bpy.data.images.load(path)
    return _imgs[path]


def portal_alpha(f):
    """Opacity of the portal plane in the data room (1 = shows the screen, 0 = see-through)."""
    if 125 <= f <= 131:
        return 1 - smooth((f - 125) / 5)
    if 155 <= f <= 160:
        return smooth((f - 155) / 5)
    return 0.0


def apply_frame(f):
    sc.frame_set(f)
    apply_light(f)
    apply_terminal(f)
    screen_tex.image = img(TEX / f'screen_{story.screen_for(f)}.png')
    report_tex.image = img(TEX / f'{story.report_for(f)}.png')
    p_mix.inputs['Fac'].default_value = portal_alpha(f)
    near = (113 <= f <= 131) or (154 <= f <= 168) or (210 <= f <= 224)
    cam.data.dof.aperture_fstop = 22.0 if near else (2.8 if f <= 22 or f >= 236 else 5.0)
    mark_light.data.energy = 40 if (f <= 40 or f >= 226) else 0


for f in FRAMES:
    apply_frame(f)
    sc.render.filepath = str(OUT / f'f{f:03d}.png')
    bpy.ops.render.render(write_still=True)
    print('rendered', f, flush=True)
