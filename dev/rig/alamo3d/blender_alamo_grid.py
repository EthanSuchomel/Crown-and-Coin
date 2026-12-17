# Runs inside Blender after blender_alamo_setup.py. Renders AlamoMesh at exactly 200 px per metre, orthographic, for
# placing bones 1:1: the near half (y < 0) and the far half (y > 0) seen from the near side, and the top view.
# Pixel (u, v) of a side view is world x = X0 + u/200, z = Z1 - v/200; of the top view x = X0 + u/200, y = Y1 - v/200.
import bpy, os
from mathutils import Vector, Euler
import math
OUT = globals().get('GRID_OUT', r'C:\Users\ethan\Documents\CrownAndCoin-Godot\art3d\alamosaurus3d\grid')
os.makedirs(OUT, exist_ok=True)
sc = bpy.data.scenes['Alamo3D']; ob = sc.objects['AlamoMesh']
PX = globals().get('GRID_PX', 200); X0, X1, Z0, Z1, Y0, Y1 = globals().get('GRID_BOX', (-0.3, 9.3, -0.2, 6.6, -1.6, 1.6))
for g in list(ob.vertex_groups): ob.vertex_groups.remove(g)
import numpy as np
n = len(ob.data.vertices); co = np.zeros(n * 3); ob.data.vertices.foreach_get('co', co); co = co.reshape(-1, 3)
near = ob.vertex_groups.new(name='near'); far = ob.vertex_groups.new(name='far')
near.add(np.nonzero(co[:, 1] <= 0)[0].tolist(), 1.0, 'REPLACE'); far.add(np.nonzero(co[:, 1] >= 0)[0].tolist(), 1.0, 'REPLACE')
mk = ob.modifiers.get('TmpMask') or ob.modifiers.new('TmpMask', 'MASK')
cd = bpy.data.cameras.get('TmpCam') or bpy.data.cameras.new('TmpCam'); cd.type = 'ORTHO'; cd.clip_end = 100
cam = sc.objects.get('TmpCam') or bpy.data.objects.new('TmpCam', cd)
if cam.name not in sc.objects: sc.collection.objects.link(cam)
sc.camera = cam; sc.render.resolution_percentage = 100
for nd in bpy.data.materials['alamo_unlit'].node_tree.nodes:
    if nd.bl_idname == 'ShaderNodeTexImage': nd.interpolation = 'Linear'
def shot(name, w, h, loc, rot):
    sc.render.resolution_x, sc.render.resolution_y = int(round(w * PX)), int(round(h * PX)); cd.ortho_scale = max(w, h)
    cam.location = loc; cam.rotation_euler = Euler(rot, 'XYZ')
    sc.render.filepath = os.path.join(OUT, name + '.png'); bpy.ops.render.render(write_still=True, scene=sc.name)
W, H = X1 - X0, Z1 - Z0
for grp in ('near', 'far'):
    mk.vertex_group = grp; mk.show_render = True
    shot(grp, W, H, Vector(((X0 + X1) / 2, -30, (Z0 + Z1) / 2)), (math.radians(90), 0, 0))
mk.show_render = False
shot('top', W, Y1 - Y0, Vector(((X0 + X1) / 2, (Y0 + Y1) / 2, 30)), (0, 0, 0))
ob.modifiers.remove(mk)
result = {'res': [sc.render.resolution_x, sc.render.resolution_y]}
