# Runs inside Blender. Robot Knight (Ethan's Hi3D model). Poses come from knight_rig.npz: each point's part (lab) and, per
# frame, each part's rotation W and position T about its pivot (GLB coords), from the rigid rig built in the workspace
# (12 frames: 0 stand | 1-8 march | 9 wind-up | 10 swing | 11 follow-through). Blender keeps the GLB's point order.
# Unlit texture, Cubic; side camera on -X looking +X (front, -Y in Blender, to the right), YAW toward the front, PITCH down.
import bpy, os, numpy as np
from mathutils import Vector
SRC = globals().get('SRC', r'C:\Users\ethan\Documents\CrownAndCoin-Godot\art3d\knight3d\src')
OUT = globals().get('OUT', os.path.join(SRC, '..', 'renders')); os.makedirs(OUT, exist_ok=True)
YAW, PITCH, ORTHO = globals().get('YAW', 12), globals().get('PITCH', 6), globals().get('ORTHO', 1.3)
SIDE = globals().get('SIDE', -1)   # -1: camera on -X (front to the right); +1: on +X, the shield side (front to the left: mirror the picture)
TARGET = Vector(globals().get('TARGET', (0.0, 0.0, 0.0))); RES = globals().get('RES', (640, 640)); PFX = globals().get('PFX', 'v1_')
sc = bpy.data.scenes.get('Knight3D') or bpy.data.scenes.new('Knight3D'); bpy.context.window.scene = sc
for s_ in list(bpy.data.scenes):
    if s_ is not sc: bpy.data.scenes.remove(s_)
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
for coll in (bpy.data.meshes, bpy.data.materials, bpy.data.images, bpy.data.cameras):
    for d in list(coll): coll.remove(d)
bpy.ops.import_scene.gltf(filepath=os.path.join(SRC, 'knight_hi3d.glb'))
ob = [o for o in sc.objects if o.type == 'MESH'][0]; me = ob.data; ob.name = 'KnightMesh'
mw = ob.matrix_world.copy(); ob.parent = None; ob.matrix_world = mw
for o in list(sc.objects):
    if o is not ob: bpy.data.objects.remove(o)
img = None
for m in me.materials:
    for l in (m.node_tree.links if m and m.node_tree else []):
        if l.to_socket.name == 'Base Color' and l.from_node.bl_idname == 'ShaderNodeTexImage': img = l.from_node.image
mat = bpy.data.materials.new('knight_unlit'); mat.use_nodes = True; nt = mat.node_tree; nt.nodes.clear()
o_ = nt.nodes.new('ShaderNodeOutputMaterial'); e_ = nt.nodes.new('ShaderNodeEmission'); t_ = nt.nodes.new('ShaderNodeTexImage'); t_.image = img; t_.interpolation = 'Cubic'
nt.links.new(t_.outputs['Color'], e_.inputs['Color']); nt.links.new(e_.outputs[0], o_.inputs['Surface']); me.materials.clear(); me.materials.append(mat)
D = np.load(os.path.join(SRC, 'knight_rig.npz')); lab = D['lab'].astype(np.int64); W, T, piv = D['W'], D['T'], D['piv']
n = len(me.vertices); assert len(lab) == n, (len(lab), n)
co = np.zeros(n * 3, np.float32); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3)
G = np.stack([co[:, 0], co[:, 2], -co[:, 1]], 1)                       # Blender -> GLB
if 'fix_idx' in D: G[D['fix_idx'], 1] += D['fix_dy']                    # the taller shield (its panel stretched above and below the grip)
if 'fix_dx' in D: G[D['fix_idx'], 0] += D['fix_dx']                    # v5b: and a little wider
cd = bpy.data.cameras.new('KnightCam'); cam = bpy.data.objects.new('KnightCam', cd); sc.collection.objects.link(cam); sc.camera = cam
cd.type = 'ORTHO'; cd.ortho_scale = ORTHO
y, p = np.radians(YAW), np.radians(PITCH)
cam.location = TARGET + Vector((SIDE * np.cos(y) * np.cos(p), -np.sin(y) * np.cos(p), np.sin(p))) * 10
cam.rotation_euler = (TARGET - cam.location).to_track_quat('-Z', 'Y').to_euler()
sc.render.engine = 'BLENDER_EEVEE'; sc.render.film_transparent = True; sc.view_settings.view_transform = 'Standard'
sc.render.resolution_x, sc.render.resolution_y = RES; sc.render.resolution_percentage = 100; sc.render.filter_size = 1.5
sc.render.image_settings.file_format = 'PNG'; sc.render.image_settings.color_mode = 'RGBA'
for f in range(W.shape[0]):
    out = np.empty_like(G)
    for k in range(W.shape[1]):
        m = lab == k
        if m.any(): out[m] = (G[m] - piv[k]) @ W[f, k].T + T[f, k]
    B = np.stack([out[:, 0], -out[:, 2], out[:, 1]], 1).astype(np.float32)
    me.vertices.foreach_set('co', B.ravel()); me.update()
    sc.render.filepath = os.path.join(OUT, f'{PFX}f_{f:02d}.png'); bpy.ops.render.render(write_still=True)
me.vertices.foreach_set('co', co.ravel()); me.update()
result = {'frames': int(W.shape[0]), 'out': OUT}
