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
GLB = globals().get('GLB', 'drone_v1.glb')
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
def glow():
    mat = bpy.data.materials.new('drone_lens'); mat.use_nodes = True; nt = mat.node_tree; nt.nodes.clear()
    o_ = nt.nodes.new('ShaderNodeOutputMaterial'); e_ = nt.nodes.new('ShaderNodeEmission'); nt.links.new(e_.outputs[0], o_.inputs['Surface'])
    lw = nt.nodes.new('ShaderNodeLayerWeight'); lw.inputs['Blend'].default_value = 0.35
    mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.inputs['A'].default_value = lin((175, 225, 255)); mx.inputs['B'].default_value = lin((40, 120, 235))
    nt.links.new(lw.outputs['Facing'], mx.inputs['Factor']); nt.links.new(mx.outputs['Result'], e_.inputs['Color'])
    return mat, e_
A = armour(); G, gE = glow()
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
