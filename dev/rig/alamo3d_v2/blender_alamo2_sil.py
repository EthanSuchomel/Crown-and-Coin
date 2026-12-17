# Runs inside Blender on the open Alamo3D scene: renders AlamoMesh from the side (-Y, looking +Y), orthographic, at a
# known scale (PXM px per metre, frame centred on CX, CZ), as an unlit textured image and as a pure silhouette, plus
# an optional MASK_Y: keep only vertices with y < MASK_Y (the near half). Writes to OUTDIR.
import bpy, os, math
from mathutils import Vector
sc = bpy.data.scenes['Alamo3D']; ob = bpy.data.objects['AlamoMesh']
OUTDIR = globals()['OUTDIR']; NAME = globals().get('NAME', 'side')
PXM = globals().get('PXM', 100); W, H = globals().get('RES', (1100, 900)); CX, CZ = globals().get('CENTRE', (4.5, 3.6))
cam = bpy.data.objects.get('SilCam')
if not cam:
    cam = bpy.data.objects.new('SilCam', bpy.data.cameras.new('SilCam')); sc.collection.objects.link(cam)
cam.data.type = 'ORTHO'; cam.data.ortho_scale = max(W, H) / PXM
cam.location = (CX, -40, CZ); cam.rotation_euler = (math.radians(90), 0, 0); cam.data.clip_end = 200
sc.camera = cam; sc.render.resolution_x, sc.render.resolution_y = W, H; sc.render.resolution_percentage = 100
sc.render.film_transparent = True; sc.render.image_settings.file_format = 'PNG'; sc.render.image_settings.color_mode = 'RGBA'
os.makedirs(OUTDIR, exist_ok=True)
sc.render.filepath = os.path.join(OUTDIR, NAME + '.png'); bpy.ops.render.render(write_still=True)
result = {'file': sc.render.filepath, 'ortho': cam.data.ortho_scale}
