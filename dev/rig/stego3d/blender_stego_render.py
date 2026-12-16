# Runs inside Blender after blender_stego_build.py and blender_anim.py: renders every action of the Stegosaurus with
# StegoCam and packs each into one horizontal raw sheet (renders\px\<VER><action>.png) for px_post.py.
import bpy, os, numpy as np
D = r'C:\Users\ethan\Documents\CrownAndCoin-Godot\art3d\stegosaurus\renders'
PX = os.path.join(D, 'px'); TMP = os.path.join(D, 'tmp'); os.makedirs(PX, exist_ok=True); os.makedirs(TMP, exist_ok=True)
sc = bpy.data.scenes['Stego3D']; bpy.context.window.scene = sc; arm = sc.objects['StegoRig']
sc.render.resolution_y = 720   # tall enough for the tail swing (68% -> 648x489)
VER = globals().get('VER', 'v1_'); PFX = globals().get('PFX', 'st_')
ACTS = globals().get('ACTS', [('walk', list(range(1, 25))), ('idle', list(range(1, 37, 2))), ('attack', list(range(1, 31))), ('hit', list(range(1, 13)))])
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
