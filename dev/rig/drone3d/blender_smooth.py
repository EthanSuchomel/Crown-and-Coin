# Runs inside Blender. Robot Drone (Ethan's Hi3D voxel model): "smooth out the rounded parts". The ball body and its
# top cap (everything below the mast, GLB y < SPLIT) are rebuilt as a smooth surface: voxel remesh (OpenVDB) at VOX, then
# Laplacian smoothing with volume kept, which melts the voxel stair-steps. The mast, hub and propeller stay as built.
# Writes src/drone_smooth.glb (two meshes: Body, Rotor) for the rig and renders.
import bpy, bmesh, os
SRC = globals().get('SRC', r'C:\Users\ethan\Documents\CrownAndCoin-Godot\art3d\drone3d\src')
SPLIT = globals().get('SPLIT', 0.172); VOX = globals().get('VOX', 0.004)
LAP_ITER = globals().get('LAP_ITER', 30); LAP_L = globals().get('LAP_L', 1.0); OUTNAME = globals().get('OUTNAME', 'drone_smooth.glb')
sc = bpy.data.scenes.get('Drone3D') or bpy.data.scenes.new('Drone3D'); bpy.context.window.scene = sc
for s_ in list(bpy.data.scenes):
    if s_ is not sc: bpy.data.scenes.remove(s_)
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
for coll in (bpy.data.meshes, bpy.data.materials, bpy.data.images, bpy.data.cameras, bpy.data.lights):
    for d in list(coll): coll.remove(d)
bpy.ops.import_scene.gltf(filepath=os.path.join(SRC, 'drone_hi3d.glb'))
ob = [o for o in sc.objects if o.type == 'MESH'][0]; ob.name = 'Rotor'
bpy.context.view_layer.objects.active = ob; ob.select_set(True)
bpy.ops.object.mode_set(mode='EDIT'); bm = bmesh.from_edit_mesh(ob.data)
for f in bm.faces: f.select = all(v.co.z < SPLIT for v in f.verts)        # Blender z = GLB y (up)
bmesh.update_edit_mesh(ob.data); bpy.ops.mesh.separate(type='SELECTED'); bpy.ops.object.mode_set(mode='OBJECT')
body = [o for o in sc.objects if o.type == 'MESH' and o != ob][0]; body.name = 'Body'
body.data.remesh_voxel_size = VOX; body.data.remesh_voxel_adaptivity = 0.0
bpy.ops.object.select_all(action='DESELECT'); body.select_set(True); bpy.context.view_layer.objects.active = body
bpy.ops.object.voxel_remesh()
m = body.modifiers.new('lap', 'LAPLACIANSMOOTH'); m.iterations = LAP_ITER; m.lambda_factor = LAP_L; m.use_volume_preserve = True
m.use_normalized = True
bpy.ops.object.modifier_apply(modifier='lap')
for o in (body, ob):
    o.select_set(True)
bpy.ops.export_scene.gltf(filepath=os.path.join(SRC, OUTNAME), use_selection=True, export_format='GLB', export_normals=True,
                          export_materials='NONE', export_apply=True)
result = {'body_verts': len(body.data.vertices), 'body_faces': len(body.data.polygons), 'rotor_verts': len(ob.data.vertices)}
