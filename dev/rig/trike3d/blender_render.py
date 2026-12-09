# Runs inside Blender after blender_build.py and blender_anim.py: renders the rest frame and every action,
# packs each action into a half-size sprite sheet, and saves triceratops.blend and triceratops.glb for Godot.
import bpy, os, numpy as np

D = r'C:\Users\ethan\Documents\CrownAndCoin-Godot\art3d\triceratops'
R = os.path.join(D, 'renders')
os.makedirs(R, exist_ok=True)
sc = bpy.data.scenes['Triceratops']
arm = sc.objects['TrikeRig']
W, H = sc.render.resolution_x, sc.render.resolution_y
w, h = (W + 1) // 2, (H + 1) // 2
ACTIONS = [('walk', list(range(1, 25)), 6), ('idle', list(range(1, 37, 3)), 6), ('attack', list(range(1, 22)), 7), ('hit', list(range(1, 14)), 7)]

def use(act):
    a = bpy.data.actions[act] if act else None
    arm.animation_data.action = a
    if a:
        try:
            arm.animation_data.action_slot = a.slots[0]
        except Exception:
            pass
    else:
        for pb in arm.pose.bones:
            pb.rotation_quaternion = (1, 0, 0, 0); pb.location = (0, 0, 0)

def render(path, frame=None):
    if frame is not None:
        sc.frame_set(frame)
    sc.render.filepath = path
    bpy.ops.render.render(write_still=True, scene=sc.name)

def sheet(name, files, cols):
    rows = (len(files) + cols - 1) // cols
    out = np.zeros((rows * h, cols * w, 4), np.float32)
    for i, f in enumerate(files):
        im = bpy.data.images.load(f); im.scale(w, h)
        px = np.empty(w * h * 4, np.float32); im.pixels.foreach_get(px)
        r, c = divmod(i, cols); out[(rows - 1 - r) * h:(rows - r) * h, c * w:(c + 1) * w] = px.reshape(h, w, 4)
        bpy.data.images.remove(im)
    img = bpy.data.images.new('sheet_' + name, cols * w, rows * h, alpha=True)
    img.pixels.foreach_set(out.ravel()); img.filepath_raw = os.path.join(R, f'sheet_{name}.png'); img.file_format = 'PNG'; img.save()
    bpy.data.images.remove(img)
    return {'cols': cols, 'rows': rows, 'frames': len(files), 'w': w, 'h': h}

info = {}
use(None); render(os.path.join(R, 'rest.png')); info['rest'] = sheet('rest', [os.path.join(R, 'rest.png')], 1)
for act, frames, cols in ACTIONS:
    use(act); files = []
    for f in frames:
        p = os.path.join(R, f'{act}_{f:02d}.png'); render(p, f); files.append(p)
    info[act] = sheet(act, files, cols)
use('walk'); sc.frame_set(1)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(D, 'triceratops.blend'), copy=True)
try:
    for o in bpy.context.view_layer.objects:
        o.select_set(o.name in ('TrikeRig', 'body', 'nearHind', 'nearFront', 'farHind', 'farFront'))
    bpy.ops.export_scene.gltf(filepath=os.path.join(D, 'triceratops.glb'), export_format='GLB', use_selection=True, export_animations=True)
    info['glb'] = True
except Exception as e:
    info['glb'] = str(e)[:300]
result = info
