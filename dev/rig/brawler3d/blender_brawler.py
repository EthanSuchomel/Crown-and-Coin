# Runs inside Blender. Robot Brawler (Ethan's Hi3D model, fixed: brawler_fixed.glb). Poses come from brawler_frames.npz
# (17 frames posed in the workspace with a rigid rig: 0 stand | 1-10 run | 11-13 near-arm cross | 14-16 far-arm jab),
# set straight onto the mesh's points (Blender keeps the GLB's point order). Unlit texture, Cubic; side camera on -X
# looking +X (front, -Y in Blender, to the right), turned YAW toward the front and PITCH down. Renders f_00..f_16.
import bpy, os, numpy as np
from mathutils import Vector
SRC = globals().get('SRC', r'C:\Users\ethan\Documents\CrownAndCoin-Godot\art3d\brawler3d\src')
OUT = globals().get('OUT', os.path.join(SRC, '..', 'renders')); os.makedirs(OUT, exist_ok=True)
YAW, PITCH, ORTHO = globals().get('YAW', 12), globals().get('PITCH', 6), globals().get('ORTHO', 1.12)
TARGET = Vector(globals().get('TARGET', (0.0, -0.02, -0.02))); RES = globals().get('RES', (480, 480)); PFX = globals().get('PFX', 'v1_')
sc = bpy.data.scenes.get('Brawler3D') or bpy.data.scenes.new('Brawler3D'); bpy.context.window.scene = sc
for s_ in list(bpy.data.scenes):
    if s_ is not sc: bpy.data.scenes.remove(s_)
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
for coll in (bpy.data.meshes, bpy.data.materials, bpy.data.images, bpy.data.cameras):
    for d in list(coll): coll.remove(d)
bpy.ops.import_scene.gltf(filepath=os.path.join(SRC, 'brawler_fixed.glb'))
ob = [o for o in sc.objects if o.type == 'MESH'][0]; me = ob.data; ob.name = 'BrawlerMesh'
mw = ob.matrix_world.copy(); ob.parent = None; ob.matrix_world = mw
for o in list(sc.objects):
    if o is not ob: bpy.data.objects.remove(o)
img = None
for m in me.materials:
    for l in (m.node_tree.links if m and m.node_tree else []):
        if l.to_socket.name == 'Base Color' and l.from_node.bl_idname == 'ShaderNodeTexImage': img = l.from_node.image
mat = bpy.data.materials.new('brawler_unlit'); mat.use_nodes = True; nt = mat.node_tree; nt.nodes.clear()
o_ = nt.nodes.new('ShaderNodeOutputMaterial'); e_ = nt.nodes.new('ShaderNodeEmission'); t_ = nt.nodes.new('ShaderNodeTexImage'); t_.image = img; t_.interpolation = 'Cubic'
nt.links.new(t_.outputs['Color'], e_.inputs['Color']); nt.links.new(e_.outputs[0], o_.inputs['Surface']); me.materials.clear(); me.materials.append(mat)
F = np.load(os.path.join(SRC, 'brawler_frames.npz'))['co']; assert F.shape[1] == len(me.vertices), (F.shape, len(me.vertices))
cd = bpy.data.cameras.new('BrawlerCam'); cam = bpy.data.objects.new('BrawlerCam', cd); sc.collection.objects.link(cam); sc.camera = cam
cd.type = 'ORTHO'; cd.ortho_scale = ORTHO
y, p = np.radians(YAW), np.radians(PITCH)
cam.location = TARGET + Vector((-np.cos(y) * np.cos(p), -np.sin(y) * np.cos(p), np.sin(p))) * 10
cam.rotation_euler = (TARGET - cam.location).to_track_quat('-Z', 'Y').to_euler()
sc.render.engine = 'BLENDER_EEVEE'; sc.render.film_transparent = True; sc.view_settings.view_transform = 'Standard'
sc.render.resolution_x, sc.render.resolution_y = RES; sc.render.resolution_percentage = 100; sc.render.filter_size = 1.5
sc.render.image_settings.file_format = 'PNG'; sc.render.image_settings.color_mode = 'RGBA'
for i in range(len(F)):
    me.vertices.foreach_set('co', F[i].ravel()); me.update()
    sc.render.filepath = os.path.join(OUT, f'{PFX}f_{i:02d}.png'); bpy.ops.render.render(write_still=True)
me.vertices.foreach_set('co', F[0].ravel()); me.update()
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(SRC, 'brawler_anim.blend'))
result = {'frames': len(F), 'out': OUT}
