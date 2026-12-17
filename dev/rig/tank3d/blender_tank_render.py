# Runs inside Blender after blender_tank_setup.py (scene Tank3D). Renders, all from one fixed camera:
#   v1_body_0.png   standing;  v1_body_1..6.png  the tread runs slid forward 1/6 link each (6 frames = one link: loops)
#   v1_cannon.png   the cannon alone;  v1_full.png  everything (preview)
# and reports where the cannon's pivot (its back end, at the turret) and the orb land in the frame (0..1, from top-left).
import bpy, os, numpy as np
from mathutils import Vector, Euler
from bpy_extras.object_utils import world_to_camera_view
SRC = globals().get('SRC', r'C:\Users\ethan\Documents\CrownAndCoin-Godot\art3d\lasertank3d\src')
OUT = globals().get('OUT', os.path.join(SRC, '..', 'renders')); os.makedirs(OUT, exist_ok=True)
YAW, PITCH_DEG, ORTHO = globals().get('YAW', 20), globals().get('PITCH_DEG', 10), globals().get('ORTHO', 11.0)
TARGET = Vector(globals().get('TARGET', (0.0, 0.0, 3.4))); RES = globals().get('RES', (900, 600)); NF = globals().get('NF', 6)
PFX = globals().get('PFX', 'v1_'); ONLY = globals().get('ONLY', None)
sc = bpy.context.scene; body = sc.objects['TankBody']; cann = sc.objects['TankCannon']
cam = sc.objects.get('TankCam')
if not cam:
    cd = bpy.data.cameras.new('TankCam'); cam = bpy.data.objects.new('TankCam', cd); sc.collection.objects.link(cam)
cam.data.type = 'ORTHO'; cam.data.ortho_scale = ORTHO; sc.camera = cam
y, p = np.radians(YAW), np.radians(PITCH_DEG)
dirv = Vector((np.sin(y) * np.cos(p), -np.cos(y) * np.cos(p), np.sin(p)))     # from the target toward the camera: near side -Y, turned toward the front
cam.location = TARGET + dirv * 40; cam.rotation_euler = (TARGET - cam.location).to_track_quat('-Z', 'Y').to_euler()
sc.render.resolution_x, sc.render.resolution_y = RES; sc.render.resolution_percentage = 100; sc.render.film_transparent = True
sc.render.filter_size = 1.5; sc.render.image_settings.file_format = 'PNG'; sc.render.image_settings.color_mode = 'RGBA'
me = body.data; base = np.load(os.path.join(SRC, 'tank_body_base.npy')); bx = base[:, 0].copy()
Z1, Z2, P = body['clip']; copies = [list(c) for c in body['copies']]
lv = np.zeros(len(me.polygons) * 3, np.int32); me.loops.foreach_get('vertex_index', lv); T = lv.reshape(-1, 3)
def set_shift(sh):
    x = bx.copy(); mi = np.zeros(len(me.polygons), np.int32)
    for v0, nvv, f0, nf, k, sgn in copies:
        off = k * P + sgn * (sh % P); x[v0:v0 + nvv] += off
    co = base.copy(); co[:, 0] = x
    for v0, nvv, f0, nf, k, sgn in copies:
        cz = co[T[f0:f0 + nf], 0].mean(1); mi[f0:f0 + nf] = np.where((cz >= Z1) & (cz <= Z2), 0, 1)
    me.vertices.foreach_set('co', co.ravel()); me.polygons.foreach_set('material_index', mi); me.update()
def render(name):
    sc.render.filepath = os.path.join(OUT, PFX + name + '.png'); bpy.ops.render.render(write_still=True)
done = []
if ONLY in (None, 'body'):
    cann.hide_render = True; body.hide_render = False
    for i in range(NF + 1):
        set_shift(0 if i == 0 else (i - 1) * P / NF); render('body_%d' % i); done.append('body_%d' % i)
if ONLY in (None, 'cannon'):
    set_shift(0); cann.hide_render = False; body.hide_render = True; render('cannon'); done.append('cannon')
if ONLY in (None, 'full'):
    set_shift(0); cann.hide_render = False; body.hide_render = False; render('full'); done.append('full')
cann.hide_render = False; body.hide_render = False; set_shift(0)
S = 10.0; YMIN = -0.33102
def proj(g):   # GLB point -> frame fraction (x right, y down)
    w = Vector((S * g[2], S * g[0], S * (g[1] - YMIN))); v = world_to_camera_view(sc, cam, w); return [round(v.x, 4), round(1 - v.y, 4)]
result = {'done': done, 'pivot': proj((0.015, 0.140, -0.297)), 'muzzle': proj((0.0325, 0.1135, 0.465)), 'out': OUT}
