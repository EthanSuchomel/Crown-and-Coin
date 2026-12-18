# Runs inside Blender. Robot Drone (Ethan's Hi3D voxel model, body smoothed in the workspace: drone_v1.glb has Body,
# Lens, Mast, Rotor). The 3D Longbow's finish: unlit near-black armour, a soft light from the upper left (the model has
# no texture of its own, so this gives the ball its roundness), edges turning the Longbow's blue-grey where the surface
# turns away from the camera; the lens glows the Robots' blue. 12 frames as the game's drawn Drone: 0-5 the rotor
# turning 30 degrees a frame (two blades: 180 degrees repeats), 6-11 the same with the lens flaring (the strike).
# Ortho camera on -X (front, GLB +z, to the right), turned YAW toward the front, PITCH down; reports the lens's place.
import bpy, os, math, numpy as np
from mathutils import Vector, Matrix
from bpy_extras.object_utils import world_to_camera_view
SRC = globals().get('SRC', r'C:\Users\ethan\Documents\CrownAndCoin-Godot\art3d\drone3d\src')
OUT = globals().get('OUT', os.path.join(SRC, '..', 'renders')); os.makedirs(OUT, exist_ok=True)
GLB = globals().get('GLB', 'drone_v1.glb'); LOOK = globals().get('LOOK', 'longbow')
YAW, PITCH, ORTHO = globals().get('YAW', 60), globals().get('PITCH', 8), globals().get('ORTHO', 1.15)
TARGET = Vector(globals().get('TARGET', (0.0, 0.0, 0.0))); RES = globals().get('RES', (640, 640)); PFX = globals().get('PFX', 'v1_')
SPIN_AXIS = globals().get('SPIN_AXIS', (-0.005, -0.008))        # GLB (x, z) of the rotor's turning axis
LENS = globals().get('LENS', (0.0679, -0.1586, 0.2646))         # GLB, centre of the lens
LIGHT = Vector(globals().get('LIGHT', (-0.45, 0.35, 0.82))).normalized()   # view space: left, toward camera, up
NF = globals().get('NF', 12); FLARE = globals().get('FLARE', 3.0)
sc = bpy.data.scenes.get('Drone3D') or bpy.data.scenes.new('Drone3D'); bpy.context.window.scene = sc
for s_ in list(bpy.data.scenes):
    if s_ is not sc: bpy.data.scenes.remove(s_)
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
for coll in (bpy.data.meshes, bpy.data.materials, bpy.data.images, bpy.data.cameras, bpy.data.lights):
    for d in list(coll): coll.remove(d)
bpy.ops.import_scene.gltf(filepath=os.path.join(SRC, GLB))
obs = {}
for o in list(sc.objects):
    if o.type == 'MESH':
        mw = o.matrix_world.copy(); o.parent = None; o.matrix_world = mw; obs[o.name.split('.')[0]] = o
for o in list(sc.objects):
    if o.type != 'MESH': bpy.data.objects.remove(o)
for o in obs.values():
    o.data.shade_smooth() if hasattr(o.data, 'shade_smooth') else None
    for p in o.data.polygons: p.use_smooth = True
lin = lambda c: tuple(((v / 255 + 0.055) / 1.055) ** 2.4 if v / 255 > 0.04045 else v / 255 / 12.92 for v in c) + (1.0,)
# camera first: the light is set in its frame
cd = bpy.data.cameras.new('DroneCam'); cam = bpy.data.objects.new('DroneCam', cd); sc.collection.objects.link(cam); sc.camera = cam
cd.type = 'ORTHO'; cd.ortho_scale = ORTHO
y, p = math.radians(YAW), math.radians(PITCH)
cam.location = TARGET + Vector((-math.cos(y) * math.cos(p), -math.sin(y) * math.cos(p), math.sin(p))) * 10
cam.rotation_euler = (TARGET - cam.location).to_track_quat('-Z', 'Y').to_euler()
bpy.context.view_layer.update()
Lw = (cam.matrix_world.to_3x3() @ Vector((LIGHT.x, LIGHT.z, LIGHT.y))).normalized()   # camera axes: x right, y up, z back
Vw = (cam.matrix_world.to_3x3() @ Vector((0, 0, 1))).normalized(); Uw = (cam.matrix_world.to_3x3() @ Vector((-0.35, 1, 0))).normalized()
def armour():
    mat = bpy.data.materials.new('drone_armour'); mat.use_nodes = True; nt = mat.node_tree; nt.nodes.clear()
    o_ = nt.nodes.new('ShaderNodeOutputMaterial'); e_ = nt.nodes.new('ShaderNodeEmission'); nt.links.new(e_.outputs[0], o_.inputs['Surface'])
    geo = nt.nodes.new('ShaderNodeNewGeometry'); dot = nt.nodes.new('ShaderNodeVectorMath'); dot.operation = 'DOT_PRODUCT'
    nt.links.new(geo.outputs['Normal'], dot.inputs[0]); dot.inputs[1].default_value = tuple(Lw)
    lam = nt.nodes.new('ShaderNodeMapRange'); lam.inputs['From Min'].default_value = -0.3; lam.inputs['From Max'].default_value = 1.0
    nt.links.new(dot.outputs['Value'], lam.inputs['Value'])
    m1 = nt.nodes.new('ShaderNodeMix'); m1.data_type = 'RGBA'; m1.inputs['A'].default_value = lin((16, 18, 21)); m1.inputs['B'].default_value = lin((50, 57, 70))
    nt.links.new(lam.outputs['Result'], m1.inputs['Factor'])
    lw = nt.nodes.new('ShaderNodeLayerWeight'); lw.inputs['Blend'].default_value = 0.5
    rim = nt.nodes.new('ShaderNodeMapRange'); rim.inputs['From Min'].default_value = 0.36; rim.inputs['From Max'].default_value = 0.90
    nt.links.new(lw.outputs['Facing'], rim.inputs['Value'])
    pw = nt.nodes.new('ShaderNodeMath'); pw.operation = 'POWER'; pw.inputs[1].default_value = 1.3; nt.links.new(rim.outputs['Result'], pw.inputs[0])
    m2 = nt.nodes.new('ShaderNodeMix'); m2.data_type = 'RGBA'; nt.links.new(pw.outputs[0], m2.inputs['Factor']); nt.links.new(m1.outputs['Result'], m2.inputs['A'])
    m2.inputs['B'].default_value = lin((81, 92, 121)); nt.links.new(m2.outputs['Result'], e_.inputs['Color'])
    return mat
def drawn(cattr):
    # v2 (Ethan: "better match the coloring and texture of the 2d drone"): the drawn Drone's gloss black. Measured on the
    # drawn sheet: a quarter of it pure black (3,3,3: the seam lines), median 21,22,22 (neutral, not blue), 75% 37,39,45,
    # 90% 52,57,72, top 3% 80,86,113 (crisp blue-grey highlights on the upper bevels). So: a near-black neutral body, a soft
    # light from the upper left, crisp highlights where the surface faces that light, the blue-grey edge only on edges that
    # face up, the seams inked black, a dark socket round the lens, and a faint mottle like the drawing's pixel texture.
    mat = bpy.data.materials.new('drone_drawn'); mat.use_nodes = True; nt = mat.node_tree; nt.nodes.clear(); N_ = nt.nodes.new; L_ = nt.links.new
    o_ = N_('ShaderNodeOutputMaterial'); e_ = N_('ShaderNodeEmission'); L_(e_.outputs[0], o_.inputs['Surface'])
    geo = N_('ShaderNodeNewGeometry')
    def dot(vec):
        d = N_('ShaderNodeVectorMath'); d.operation = 'DOT_PRODUCT'; L_(geo.outputs['Normal'], d.inputs[0]); d.inputs[1].default_value = tuple(vec); return d.outputs['Value']
    def mrange(src, a, b, pw=1.0):
        m = N_('ShaderNodeMapRange'); m.inputs['From Min'].default_value = a; m.inputs['From Max'].default_value = b; L_(src, m.inputs['Value'])
        if pw == 1.0: return m.outputs['Result']
        p_ = N_('ShaderNodeMath'); p_.operation = 'POWER'; p_.inputs[1].default_value = pw; L_(m.outputs['Result'], p_.inputs[0]); return p_.outputs[0]
    def mix(fac, a, b):
        m = N_('ShaderNodeMix'); m.data_type = 'RGBA'; L_(fac, m.inputs['Factor'])
        (L_(a, m.inputs['A']) if not isinstance(a, tuple) else m.inputs['A'].__setattr__('default_value', a))
        (L_(b, m.inputs['B']) if not isinstance(b, tuple) else m.inputs['B'].__setattr__('default_value', b))
        return m.outputs['Result']
    def mul(a, b):
        m = N_('ShaderNodeMath'); m.operation = 'MULTIPLY'; L_(a, m.inputs[0]); L_(b, m.inputs[1]); return m.outputs[0]
    lam = mrange(dot(Lw), -0.3, 1.0, 1.15)
    col = mix(lam, lin((11, 11, 12)), lin((46, 49, 56)))
    Hw = (Lw + Vw).normalized(); spec = mrange(dot(Hw), 0.86, 0.97, 1.0)
    col = mix(spec, col, lin((96, 106, 142)))
    lw = N_('ShaderNodeLayerWeight'); lw.inputs['Blend'].default_value = 0.5
    rim = mrange(lw.outputs['Facing'], 0.45, 0.92, 1.4); up = mrange(dot(Uw), 0.05, 0.7)
    col = mix(mul(rim, up), col, lin((82, 92, 126)))
    tex = N_('ShaderNodeTexCoord'); nz = N_('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 110.0; nz.inputs['Detail'].default_value = 3.0
    L_(tex.outputs['Object'], nz.inputs['Vector']); mot = mrange(nz.outputs['Fac'], 0.3, 0.7)
    mm = N_('ShaderNodeMix'); mm.data_type = 'RGBA'; mm.blend_type = 'MULTIPLY'; mm.inputs['Factor'].default_value = 1.0
    L_(col, mm.inputs['A']); mt = N_('ShaderNodeMapRange'); mt.inputs['To Min'].default_value = 0.7; mt.inputs['To Max'].default_value = 1.3
    L_(nz.outputs['Fac'], mt.inputs['Value']); cj = N_('ShaderNodeCombineColor'); [L_(mt.outputs['Result'], cj.inputs[i]) for i in range(3)]
    L_(cj.outputs[0], mm.inputs['B']); col = mm.outputs['Result']
    if cattr:
        at = N_('ShaderNodeAttribute'); at.attribute_name = cattr; sp = N_('ShaderNodeSeparateColor'); L_(at.outputs['Color'], sp.inputs[0])
        col = mix(mrange(sp.outputs[0], 0.15, 0.6), col, lin((3, 3, 3)))
        col = mix(mrange(sp.outputs[1], 0.0, 0.8), col, lin((6, 7, 9)))
        edge = mul(mrange(sp.outputs[2], 0.2, 0.9), mrange(dot(Uw), -0.6, 0.6))     # the bevel beside a seam, lit where it faces up
        col = mix(edge, col, lin((66, 72, 94)))
    L_(col, e_.inputs['Color'])
    return mat
def glow():
    mat = bpy.data.materials.new('drone_lens'); mat.use_nodes = True; nt = mat.node_tree; nt.nodes.clear()
    o_ = nt.nodes.new('ShaderNodeOutputMaterial'); e_ = nt.nodes.new('ShaderNodeEmission'); nt.links.new(e_.outputs[0], o_.inputs['Surface'])
    lw = nt.nodes.new('ShaderNodeLayerWeight'); lw.inputs['Blend'].default_value = 0.35
    mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'
    mx.inputs['A'].default_value = lin((175, 225, 255) if LOOK != 'drawn' else (95, 175, 255)); mx.inputs['B'].default_value = lin((40, 120, 235) if LOOK != 'drawn' else (22, 72, 215))
    nt.links.new(lw.outputs['Facing'], mx.inputs['Factor']); nt.links.new(mx.outputs['Result'], e_.inputs['Color'])
    return mat, e_
cattr = None
if 'Body' in obs and obs['Body'].data.color_attributes: cattr = obs['Body'].data.color_attributes[0].name
A = drawn(cattr) if LOOK == 'drawn' else armour(); G, gE = glow()
for k, o in obs.items():
    o.data.materials.clear(); o.data.materials.append(G if k == 'Lens' else A)
sc.render.engine = 'BLENDER_EEVEE'; sc.render.film_transparent = True; sc.view_settings.view_transform = 'Standard'
sc.render.resolution_x, sc.render.resolution_y = RES; sc.render.resolution_percentage = 100; sc.render.filter_size = 1.5
sc.render.image_settings.file_format = 'PNG'; sc.render.image_settings.color_mode = 'RGBA'
rotor = obs['Rotor']; base = rotor.matrix_world.copy()
ax = Vector((SPIN_AXIS[0], -SPIN_AXIS[1], 0.0))
probes = []
for f in range(NF):
    a = math.radians(30 * (f % 6))
    rotor.matrix_world = Matrix.Translation(ax) @ Matrix.Rotation(a, 4, 'Z') @ Matrix.Translation(-ax) @ base
    gE.inputs['Strength'].default_value = FLARE if f >= 6 else 1.0
    bpy.context.view_layer.update()
    sc.render.filepath = os.path.join(OUT, f'{PFX}f_{f:02d}.png'); bpy.ops.render.render(write_still=True)
    v = world_to_camera_view(sc, cam, Vector((LENS[0], -LENS[2], LENS[1]))); probes.append([round(v.x, 5), round(1 - v.y, 5)])
rotor.matrix_world = base
result = {'frames': NF, 'out': OUT, 'probes': probes}
