# Runs inside Blender. Robot Archer (Ethan's Hi3D model). Poses come from archer_rig.npz: each point's part (lab) and, per
# frame, each part's matrix W and position T about its pivot (GLB coords), from the rig built in the workspace
# (12 frames, the game's: 0 standing | 1-8 run | 9 aimed | 10 firing | 11 recoiling).
# Unlit texture, Cubic; ortho camera on -X (front to the right), turned YAW toward the front, as the drawn Archer's run, PITCH
# down. Also reports where the probe points (the two muzzles, and one stride along the ground) land in the frame.
import bpy, os, numpy as np
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
SRC = globals().get('SRC', r'C:\Users\ethan\Documents\CrownAndCoin-Godot\art3d\archer3d\src')
OUT = globals().get('OUT', os.path.join(SRC, '..', 'renders')); os.makedirs(OUT, exist_ok=True)
YAW, PITCH, ORTHO = globals().get('YAW', 25), globals().get('PITCH', 6), globals().get('ORTHO', 1.15)
TARGET = Vector(globals().get('TARGET', (0.0, 0.0, 0.0))); RES = globals().get('RES', (640, 640)); PFX = globals().get('PFX', 'v1_')
sc = bpy.data.scenes.get('Archer3D') or bpy.data.scenes.new('Longbow3D'); bpy.context.window.scene = sc
for s_ in list(bpy.data.scenes):
    if s_ is not sc: bpy.data.scenes.remove(s_)
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
for coll in (bpy.data.meshes, bpy.data.materials, bpy.data.images, bpy.data.cameras):
    for d in list(coll): coll.remove(d)
bpy.ops.import_scene.gltf(filepath=os.path.join(SRC, 'archer_hi3d.glb'))
ob = [o for o in sc.objects if o.type == 'MESH'][0]; me = ob.data; ob.name = 'ArcherMesh'
mw = ob.matrix_world.copy(); ob.parent = None; ob.matrix_world = mw
for o in list(sc.objects):
    if o is not ob: bpy.data.objects.remove(o)
img = None
for m in me.materials:
    for l in (m.node_tree.links if m and m.node_tree else []):
        if l.to_socket.name == 'Base Color' and l.from_node.bl_idname == 'ShaderNodeTexImage': img = l.from_node.image
mat = bpy.data.materials.new('archer_unlit'); mat.use_nodes = True; nt = mat.node_tree; nt.nodes.clear()
o_ = nt.nodes.new('ShaderNodeOutputMaterial'); e_ = nt.nodes.new('ShaderNodeEmission'); t_ = nt.nodes.new('ShaderNodeTexImage'); t_.image = img; t_.interpolation = 'Cubic'
nt.links.new(t_.outputs['Color'], e_.inputs['Color']); nt.links.new(e_.outputs[0], o_.inputs['Surface']); me.materials.clear(); me.materials.append(mat)
if globals().get('LOOK') == 'longbow':
    # v4 (Ethan: "use the longbow texture and look for the archer's look"): the 3D Longbow's finish — near-black armour whose
    # edges turn a cool blue-grey where the surface turns away from the camera (its painted bevels) — with the model's own
    # blue joint lights kept from the texture. Colours from the Longbow's sheet (sRGB): dark 20,23,26; mid 35,40,48;
    # edge 81,92,121 (the Longbow's 97th percentile).
    lin = lambda c: tuple(((v / 255 + 0.055) / 1.055) ** 2.4 if v / 255 > 0.04045 else v / 255 / 12.92 for v in c) + (1.0,)
    sep = nt.nodes.new('ShaderNodeSeparateColor'); nt.links.new(t_.outputs['Color'], sep.inputs[0])
    sub = nt.nodes.new('ShaderNodeMath'); sub.operation = 'SUBTRACT'; nt.links.new(sep.outputs[2], sub.inputs[0]); nt.links.new(sep.outputs[0], sub.inputs[1])
    lightm = nt.nodes.new('ShaderNodeMapRange'); lightm.inputs['From Min'].default_value = 0.12; lightm.inputs['From Max'].default_value = 0.30
    nt.links.new(sub.outputs[0], lightm.inputs['Value'])
    lw = nt.nodes.new('ShaderNodeLayerWeight'); lw.inputs['Blend'].default_value = 0.5
    rim = nt.nodes.new('ShaderNodeMapRange'); rim.inputs['From Min'].default_value = 0.36; rim.inputs['From Max'].default_value = 0.90
    nt.links.new(lw.outputs['Facing'], rim.inputs['Value'])
    pw = nt.nodes.new('ShaderNodeMath'); pw.operation = 'POWER'; pw.inputs[1].default_value = 1.3; nt.links.new(rim.outputs['Result'], pw.inputs[0])
    m1 = nt.nodes.new('ShaderNodeMix'); m1.data_type = 'RGBA'; m1.inputs['A'].default_value = lin((20, 23, 26)); m1.inputs['B'].default_value = lin((42, 48, 60))
    tl = nt.nodes.new('ShaderNodeMapRange'); tl.inputs['From Min'].default_value = 0.0; tl.inputs['From Max'].default_value = 0.06   # the texture's own light and dark, lightly
    bw = nt.nodes.new('ShaderNodeRGBToBW'); nt.links.new(t_.outputs['Color'], bw.inputs[0]); nt.links.new(bw.outputs[0], tl.inputs['Value'])
    nt.links.new(tl.outputs['Result'], m1.inputs['Factor'])
    m2 = nt.nodes.new('ShaderNodeMix'); m2.data_type = 'RGBA'; nt.links.new(pw.outputs[0], m2.inputs['Factor']); nt.links.new(m1.outputs['Result'], m2.inputs['A'])
    m2.inputs['B'].default_value = lin((81, 92, 121))
    m3 = nt.nodes.new('ShaderNodeMix'); m3.data_type = 'RGBA'; nt.links.new(lightm.outputs['Result'], m3.inputs['Factor'])
    nt.links.new(m2.outputs['Result'], m3.inputs['A']); nt.links.new(t_.outputs['Color'], m3.inputs['B'])
    nt.links.new(m3.outputs['Result'], e_.inputs['Color'])
D = np.load(os.path.join(SRC, 'archer_rig.npz')); lab = D['lab'].astype(np.int64); W, T, piv = D['W'], D['T'], D['piv']
n = len(me.vertices); assert len(lab) == n, (len(lab), n)
co = np.zeros(n * 3, np.float32); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3)
G = np.stack([co[:, 0], co[:, 2], -co[:, 1]], 1)                       # Blender -> GLB
cd = bpy.data.cameras.new('ArcherCam'); cam = bpy.data.objects.new('LongbowCam', cd); sc.collection.objects.link(cam); sc.camera = cam
cd.type = 'ORTHO'; cd.ortho_scale = ORTHO
y, p = np.radians(YAW), np.radians(PITCH)
cam.location = TARGET + Vector((-np.cos(y) * np.cos(p), -np.sin(y) * np.cos(p), np.sin(p))) * 10
cam.rotation_euler = (TARGET - cam.location).to_track_quat('-Z', 'Y').to_euler()
sc.render.engine = 'BLENDER_EEVEE'; sc.render.film_transparent = True; sc.view_settings.view_transform = 'Standard'
sc.render.resolution_x, sc.render.resolution_y = RES; sc.render.resolution_percentage = 100; sc.render.filter_size = 1.5
sc.render.image_settings.file_format = 'PNG'; sc.render.image_settings.color_mode = 'RGBA'
bpy.context.view_layer.update(); probes = []
if globals().get('REST'):   # the model exactly as imported (no rig, no pose): Blender's own picture of it, for comparing
    sc.render.filepath = os.path.join(OUT, f'{PFX}model_rest.png'); bpy.ops.render.render(write_still=True)
for f in range(W.shape[0]):
    out = np.empty_like(G)
    for k in range(W.shape[1]):
        m = lab == k
        if m.any(): out[m] = (G[m] - piv[k]) @ W[f, k].T + T[f, k]
    B = np.stack([out[:, 0], -out[:, 2], out[:, 1]], 1).astype(np.float32)
    me.vertices.foreach_set('co', B.ravel()); me.update()
    sc.render.filepath = os.path.join(OUT, f'{PFX}f_{f:02d}.png'); bpy.ops.render.render(write_still=True)
    if 'probe' in D:
        pr = []
        for g in D['probe'][f]:
            v = world_to_camera_view(sc, cam, Vector((float(g[0]), -float(g[2]), float(g[1])))); pr.append([round(v.x, 5), round(1 - v.y, 5)])
        probes.append(pr)
me.vertices.foreach_set('co', co.ravel()); me.update()
result = {'frames': int(W.shape[0]), 'out': OUT, 'probes': probes}
