# Runs inside Blender (empty file). Imports Ethan's Alamosaurus Hi3D GLB into scene Alamo3D as AlamoMesh, side-on like
# the other dinosaurs: head +X, near side -Y, 9 m long from tail tip (x 0) to snout, feet on the ground (z 0), body
# centred on y 0. Unlit texture material alamo_unlit. Saves src\alamo_hi3d_rigged.blend.
import bpy, os, numpy as np
from mathutils import Matrix
SRC = r'C:\Users\ethan\Documents\CrownAndCoin-Godot\art3d\alamosaurus3d\src'
sc = bpy.context.scene; sc.name = 'Alamo3D'
bpy.ops.import_scene.gltf(filepath=os.path.join(SRC, 'alamo_hi3d.glb'))
meshes = [o for o in sc.objects if o.type == 'MESH']
for o in sc.objects: o.select_set(False)
for o in meshes: o.select_set(True)
bpy.context.view_layer.objects.active = meshes[0]
if len(meshes) > 1: bpy.ops.object.join()
ob = bpy.context.view_layer.objects.active; ob.name = 'AlamoMesh'
mw = ob.matrix_world.copy(); ob.parent = None; ob.matrix_world = mw
ob.data.transform(ob.matrix_world); ob.matrix_world = Matrix.Identity(4)
for o in list(sc.objects):
    if o is not ob: bpy.data.objects.remove(o)
ob.data.transform(Matrix.Rotation(np.radians(90), 4, 'Z'))   # glTF head (+Z) imports as -Y: turn it to +X
n = len(ob.data.vertices); co = np.zeros(n * 3); ob.data.vertices.foreach_get('co', co); co = co.reshape(-1, 3)
mn, mx = co.min(0), co.max(0); s = 9.0 / (mx[0] - mn[0])
co = (co - [mn[0], (mn[1] + mx[1]) / 2, mn[2]]) * s
ob.data.vertices.foreach_set('co', co.ravel()); ob.data.update()
img = None
for m in ob.data.materials:
    for nd in m.node_tree.nodes:
        if nd.bl_idname == 'ShaderNodeTexImage' and nd.image and img is None and 'metal' not in nd.image.name.lower(): img = nd.image
# the base colour is the first image the glTF material uses
for m in ob.data.materials:
    for l in m.node_tree.links:
        if l.to_node.bl_idname == 'ShaderNodeBsdfPrincipled' and l.to_socket.name == 'Base Color' and l.from_node.bl_idname == 'ShaderNodeTexImage':
            img = l.from_node.image
mat = bpy.data.materials.new('alamo_unlit'); mat.use_nodes = True; nt = mat.node_tree; nt.nodes.clear()
o_ = nt.nodes.new('ShaderNodeOutputMaterial'); e_ = nt.nodes.new('ShaderNodeEmission'); t_ = nt.nodes.new('ShaderNodeTexImage'); t_.image = img
nt.links.new(t_.outputs['Color'], e_.inputs['Color']); nt.links.new(e_.outputs[0], o_.inputs['Surface'])
ob.data.materials.clear(); ob.data.materials.append(mat)
img.pack() if img and not img.filepath else None
sc.render.engine = 'BLENDER_EEVEE'; sc.render.film_transparent = True
sc.view_settings.view_transform = 'Standard'
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(SRC, 'alamo_hi3d_rigged.blend'))
result = {'verts': n, 'size_m': [round(float(v), 3) for v in (co.max(0) - co.min(0))], 'scale': round(float(s), 3), 'img': img.name if img else None, 'imgsize': list(img.size) if img else None}
