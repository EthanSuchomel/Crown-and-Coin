# Runs inside Blender after blender_alamo_anim.py: renders every action with AlamoCam into one horizontal raw sheet
# per action (renders\px\<VER><action>.png) for px_post.py.
import bpy, os, numpy as np
D = globals().get('RDIR', r'C:\Users\ethan\Documents\CrownAndCoin-Godot\art3d\pterodactyl3d\renders')
PX = os.path.join(D, 'px'); TMP = os.path.join(D, 'tmp'); os.makedirs(PX, exist_ok=True); os.makedirs(TMP, exist_ok=True)
sc = bpy.data.scenes['Ptero3D']; bpy.context.window.scene = sc; arm = sc.objects['PteroRig']
# rendered straight at game size with the texture's pixels kept crisp (no blur from scaling down), using the
# re-themed texture (tex/retheme.py): Ethan found the first version soft and off theme next to the game art
sc.render.resolution_x, sc.render.resolution_y = globals().get('RES', (900, 800)); sc.render.resolution_percentage = globals().get('PCT', 100)
sc.render.filter_size = globals().get('FILTER', 0.7); sc.render.use_freestyle = False
# camera: side-on, turned 8 deg toward the head, looking down PITCH deg (Ethan 2026-12-15: less from above; was 12)
import math
from mathutils import Vector, Euler
_cam = sc.objects.get('PteroCam')
if _cam is None:
    _cd = bpy.data.cameras.new('PteroCam'); _cd.type = 'ORTHO'; _cd.ortho_scale = 13.0; _cd.clip_end = 200
    _cam = bpy.data.objects.new('PteroCam', _cd); sc.collection.objects.link(_cam)
sc.camera = _cam; _pitch = globals().get('PITCH', 5); _tgt = Vector(globals().get('CAM_TARGET', (4.5, 0, 2.95))); _cam.data.ortho_scale = globals().get('ORTHO', 12.6)   # the long neck and tail need a wider view
_cam.rotation_euler = Euler((math.radians(90 - _pitch), 0, math.radians(8)), 'XYZ')
_cam.location = _tgt - (_cam.rotation_euler.to_matrix() @ Vector((0, 0, -1))) * 40
_nt = bpy.data.materials['ptero_unlit'].node_tree; _tn = [n for n in _nt.nodes if n.bl_idname == 'ShaderNodeTexImage'][0]
_tex = globals().get('TEX', r'C:\Users\ethan\Documents\CrownAndCoin-Godot\art3d\alamosaurus3d\src\alamo_tex_v2.png')
if _tex:
    _im = next((i for i in bpy.data.images if i.filepath and bpy.path.abspath(i.filepath).lower() == _tex.lower()), None) or bpy.data.images.load(_tex)
    _tn.image = _im
_tn.interpolation = globals().get('TEXINTERP', 'Closest')   # v2 (Ethan 2026-12-17 'not as pixelated'): Cubic + a 2x render scaled down
VER = globals().get('VER', 'v1_'); PFX = globals().get('PFX', 'pt_')
ACTS = globals().get('ACTS', [('walk', list(range(1, 17))), ('idle', list(range(1, 19))), ('attack', list(range(1, 17))), ('hit', list(range(1, 14)))])
def use(name):
    a = bpy.data.actions[PFX + name]; arm.animation_data.action = a
    try: arm.animation_data.action_slot = a.slots[0]
    except Exception: pass
info = {}
for name, frames in ACTS:
    use(name); tiles = []
    for f in frames:
        sc.frame_set(f); p = os.path.join(TMP, f'{name}_{f:02d}.png'); sc.render.filepath = p
        bpy.ops.render.render(write_still=True, scene=sc.name)
        im = bpy.data.images.load(p); w, h = im.size; px = np.empty(w * h * 4, np.float32); im.pixels.foreach_get(px)
        tiles.append(px.reshape(h, w, 4)); bpy.data.images.remove(im)
    out = np.concatenate(tiles, 1); H, W = out.shape[:2]
    img = bpy.data.images.new('raw_' + name, W, H, alpha=True); img.pixels.foreach_set(out.ravel())
    img.filepath_raw = os.path.join(PX, f'{VER}{name}.png'); img.file_format = 'PNG'; img.save(); bpy.data.images.remove(img)
    info[name] = [len(frames), w, h]
use('walk'); sc.frame_set(1)
result = info
