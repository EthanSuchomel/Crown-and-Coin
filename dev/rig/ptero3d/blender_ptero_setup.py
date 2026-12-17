# Runs inside Blender. Imports Ethan's Pterodactyl Hi3D GLB into scene Ptero3D as PteroMesh, side-on like the other dinosaurs: head +X, near side -Y, 9 m long from tail tip
# (x 0) to snout, feet on the ground (z 0), body centred on y 0. The head end is found from the model itself (the end
# with the tallest points), not assumed. Unlit texture material alamo_unlit. Saves src\alamo2_rigged.blend.
import bpy, os, numpy as np
from mathutils import Matrix
SRC = globals().get('SRC', r'C:\Users\ethan\Documents\CrownAndCoin-Godot\art3d\pterodactyl3d\src')
GLB = globals().get('GLB', 'ptero_hi3d.glb'); OUTBLEND = globals().get('OUTBLEND', 'ptero_rigged.blend')
# start clean without reloading the file (reloading drops the Blender MCP connection)
sc = bpy.data.scenes.get('Ptero3D') or bpy.data.scenes.new('Ptero3D'); bpy.context.window.scene = sc
for s_ in list(bpy.data.scenes):
    if s_ is not sc: bpy.data.scenes.remove(s_)
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
for coll in (bpy.data.meshes, bpy.data.materials, bpy.data.images, bpy.data.armatures, bpy.data.actions, bpy.data.cameras):
    for d in list(coll): coll.remove(d)
bpy.ops.import_scene.gltf(filepath=os.path.join(SRC, GLB))
meshes = [o for o in sc.objects if o.type == 'MESH']
for o in sc.objects: o.select_set(False)
for o in meshes:
    mw = o.matrix_world.copy(); o.parent = None; o.matrix_world = mw
    o.data.transform(o.matrix_world); o.matrix_world = Matrix.Identity(4); o.select_set(True)
bpy.context.view_layer.objects.active = meshes[0]
if len(meshes) > 1: bpy.ops.object.join()
ob = bpy.context.view_layer.objects.active; ob.name = 'PteroMesh'
for o in list(sc.objects):
    if o is not ob: bpy.data.objects.remove(o)
me = ob.data
n = len(me.vertices); co = np.zeros(n * 3); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3)
ext = co.max(0) - co.min(0)
up = int(np.argmin(ext)) if False else 2
# long horizontal axis = body length; head end = where the tallest 5% of points sit
h = [a for a in (0, 1) if a != up]; L = h[int(np.argmax(ext[h]))]
top = co[:, up] > np.quantile(co[:, up], 0.95)
head_pos = co[top, L].mean() > (co[:, L].min() + co[:, L].max()) / 2
# rotate about Z so the head points +X
ang = {(0, True): 0, (0, False): 180, (1, True): -90, (1, False): 90}[(L, bool(head_pos))]
if globals().get('ROT_DEG') is not None: ang = globals()['ROT_DEG']   # the raised wing tips are the tallest points, so the head end is given
me.transform(Matrix.Rotation(np.radians(ang), 4, 'Z'))
co = np.zeros(n * 3); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3)
mn, mx = co.min(0), co.max(0); s = 9.0 / (mx[0] - mn[0])
co = (co - [mn[0], (mn[1] + mx[1]) / 2, mn[2]]) * s
me.vertices.foreach_set('co', co.ravel()); me.update()
img = None
for m in me.materials:
    if not m or not m.node_tree: continue
    for l in m.node_tree.links:
        if l.to_node.bl_idname == 'ShaderNodeBsdfPrincipled' and l.to_socket.name == 'Base Color' and l.from_node.bl_idname == 'ShaderNodeTexImage':
            img = l.from_node.image
mat = bpy.data.materials.new('ptero_unlit'); mat.use_nodes = True; nt = mat.node_tree; nt.nodes.clear()
o_ = nt.nodes.new('ShaderNodeOutputMaterial'); e_ = nt.nodes.new('ShaderNodeEmission'); t_ = nt.nodes.new('ShaderNodeTexImage'); t_.image = img
nt.links.new(t_.outputs['Color'], e_.inputs['Color']); nt.links.new(e_.outputs[0], o_.inputs['Surface'])
me.materials.clear(); me.materials.append(mat)
if img and not img.packed_file: img.pack()
sc.render.engine = 'BLENDER_EEVEE'; sc.render.film_transparent = True
sc.view_settings.view_transform = 'Standard'
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(SRC, OUTBLEND))
result = {'verts': n, 'raw_ext': [round(float(v), 3) for v in ext], 'long_axis': L, 'rot': ang,
          'size_m': [round(float(v), 3) for v in (co.max(0) - co.min(0))], 'scale': round(float(s), 4),
          'img': img.name if img else None, 'imgsize': list(img.size) if img else None, 'mats': len(me.materials)}
