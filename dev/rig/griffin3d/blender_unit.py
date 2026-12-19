# Runs inside Blender. Any rigged Hi3D unit (first the bats; now also the Minion). Poses from <unit>_rig.npz (built in
# the workspace): each point blends two bones (idx, w0); per frame each bone's W/T (GLB coords). Unlit texture, Cubic.
# The model's green armour is turned into the team colour in the material (the drawn bats': blue hue 216, red 358;
# saturation and brightness matched). Ortho camera on -X (front to the right), turned YAW toward the front, PITCH down.
import bpy, os, numpy as np
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
SRC = globals().get('SRC', r'C:\Users\ethan\Documents\CrownAndCoin-Godot\art3d\bat3d\src')
OUT = globals().get('OUT', os.path.join(SRC, '..', 'renders')); os.makedirs(OUT, exist_ok=True)
YAW, PITCH, ORTHO = globals().get('YAW', 20), globals().get('PITCH', 8), globals().get('ORTHO', 1.25)
TARGET = Vector(globals().get('TARGET', (0.0, 0.0, 0.0))); RES = globals().get('RES', (960, 720)); PFX = globals().get('PFX', 'v1_')
TEAMS = globals().get('TEAMS', ('blue', 'red')); FRAMES = globals().get('FRAMES', None)
UNIT = globals().get('UNIT', 'batA'); sc = bpy.data.scenes.get('Bat3D') or bpy.data.scenes.new('Bat3D'); bpy.context.window.scene = sc
# clear only this render scene (other scenes, such as a rig Ethan is posing, are left alone), then drop unused data
for o in list(sc.objects): bpy.data.objects.remove(o)
for coll in (bpy.data.meshes, bpy.data.materials, bpy.data.images, bpy.data.cameras):
    for d in list(coll):
        if d.users == 0: coll.remove(d)
bpy.ops.import_scene.gltf(filepath=os.path.join(SRC, UNIT + '_hi3d.glb'))
ob = [o for o in sc.objects if o.type == 'MESH'][0]; me = ob.data; ob.name = UNIT + 'Mesh'
mw = ob.matrix_world.copy(); ob.parent = None; ob.matrix_world = mw
for o in list(sc.objects):
    if o is not ob: bpy.data.objects.remove(o)
img = None
for m in me.materials:
    for l in (m.node_tree.links if m and m.node_tree else []):
        if l.to_socket.name == 'Base Color' and l.from_node.bl_idname == 'ShaderNodeTexImage': img = l.from_node.image
mat = bpy.data.materials.new('bat_unlit'); mat.use_nodes = True; nt = mat.node_tree; nt.nodes.clear()
o_ = nt.nodes.new('ShaderNodeOutputMaterial'); e_ = nt.nodes.new('ShaderNodeEmission'); t_ = nt.nodes.new('ShaderNodeTexImage'); t_.image = img; t_.interpolation = 'Cubic'
# green cloth -> team colour: mask = how much greener than red/blue the texel is
sep = nt.nodes.new('ShaderNodeSeparateColor'); nt.links.new(t_.outputs['Color'], sep.inputs[0])
mx = nt.nodes.new('ShaderNodeMath'); mx.operation = 'MAXIMUM'; nt.links.new(sep.outputs[0], mx.inputs[0]); nt.links.new(sep.outputs[2], mx.inputs[1])
sub = nt.nodes.new('ShaderNodeMath'); sub.operation = 'SUBTRACT'
if globals().get('MASKMODE', 'green') in ('purple', 'purple_ratio'):   # purple trim: how much more red AND blue than green the texel is
    mn = nt.nodes.new('ShaderNodeMath'); mn.operation = 'MINIMUM'; nt.links.new(sep.outputs[0], mn.inputs[0]); nt.links.new(sep.outputs[2], mn.inputs[1])
    nt.links.new(mn.outputs[0], sub.inputs[0]); nt.links.new(sep.outputs[1], sub.inputs[1])
    if MASKMODE == 'purple_ratio':   # ... as a share of the texel's brightness, so dark purple folds count and dim greys don't
        mx2 = nt.nodes.new('ShaderNodeMath'); mx2.operation = 'MAXIMUM'; nt.links.new(mx.outputs[0], mx2.inputs[0]); mx2.inputs[1].default_value = 0.004
        dv = nt.nodes.new('ShaderNodeMath'); dv.operation = 'DIVIDE'; nt.links.new(sub.outputs[0], dv.inputs[0]); nt.links.new(mx2.outputs[0], dv.inputs[1]); sub = dv
else:
    nt.links.new(sep.outputs[1], sub.inputs[0]); nt.links.new(mx.outputs[0], sub.inputs[1])
msk = nt.nodes.new('ShaderNodeMapRange'); MK = globals().get('MASK', (0.03, 0.06)); msk.inputs['From Min'].default_value = MK[0]; msk.inputs['From Max'].default_value = MK[1]; nt.links.new(sub.outputs[0], msk.inputs['Value'])
hs = nt.nodes.new('ShaderNodeHueSaturation'); nt.links.new(t_.outputs['Color'], hs.inputs['Color'])
mix = nt.nodes.new('ShaderNodeMix'); mix.data_type = 'RGBA'; nt.links.new(msk.outputs['Result'], mix.inputs['Factor'])
nt.links.new(t_.outputs['Color'], mix.inputs['A'])
TINT = globals().get('TINT')   # per team a flat colour: the trim is greyed and tinted (one even hue, its shading kept)
if TINT:
    tm = nt.nodes.new('ShaderNodeMix'); tm.data_type = 'RGBA'; tm.blend_type = 'MULTIPLY'; tm.inputs['Factor'].default_value = 1.0
    nt.links.new(hs.outputs['Color'], tm.inputs['A']); nt.links.new(tm.outputs['Result'], mix.inputs['B'])
else:
    nt.links.new(hs.outputs['Color'], mix.inputs['B'])
nt.links.new(mix.outputs['Result'], e_.inputs['Color']); nt.links.new(e_.outputs[0], o_.inputs['Surface'])
me.materials.clear(); me.materials.append(mat)
# a second, invisible material for the torn triangles of each frame (see build_npz.py)
mat_hide = bpy.data.materials.new('bat_hidden'); mat_hide.use_nodes = True; nh = mat_hide.node_tree; nh.nodes.clear()
oh = nh.nodes.new('ShaderNodeOutputMaterial'); th = nh.nodes.new('ShaderNodeBsdfTransparent'); nh.links.new(th.outputs[0], oh.inputs['Surface'])
for m_ in (mat, mat_hide):
    for attr, val in (('surface_render_method', 'DITHERED'), ('blend_method', 'HASHED')):
        try: setattr(m_, attr, val)
        except Exception: pass
me.materials.append(mat_hide)
TEAM_HSV = globals()['TEAM_HSV']
D = np.load(os.path.join(SRC, globals().get('NPZ', UNIT + '_rig.npz'))); idx = D['idx'].astype(np.int64); w0 = D['w0'].astype(np.float32)[:, None]; W, T, J = D['W'], D['T'], D['J']
n = len(me.vertices); assert len(idx) == n, (len(idx), n)
HIDE = D['hide'] if 'hide' in D.files else None
if HIDE is not None:   # the triangles must be in the glTF's order
    NF = int(D['nface']); assert len(me.polygons) == NF, (len(me.polygons), NF)
    pv = np.zeros(len(me.polygons) * 3, np.int64); me.polygons.foreach_get('vertices', pv); pv = pv.reshape(-1, 3)
    assert (np.sort(pv[:2000], 1) == np.sort(D['tri_check'], 1)).all(), 'triangle order differs'
co = np.zeros(n * 3, np.float32); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3)
G = np.stack([co[:, 0], co[:, 2], -co[:, 1]], 1)                       # Blender -> GLB
cd = bpy.data.cameras.new('BatCam'); cam = bpy.data.objects.new('BatCam', cd); sc.collection.objects.link(cam); sc.camera = cam
cd.type = 'ORTHO'; cd.ortho_scale = ORTHO; cd.shift_x = globals().get('SHIFTX', 0.0)
y, p = np.radians(YAW), np.radians(PITCH)
cam.location = TARGET + Vector((-np.cos(y) * np.cos(p), -np.sin(y) * np.cos(p), np.sin(p))) * 10
cam.rotation_euler = (TARGET - cam.location).to_track_quat('-Z', 'Y').to_euler()
sc.render.engine = 'BLENDER_EEVEE'; sc.render.film_transparent = True; sc.view_settings.view_transform = 'Standard'
sc.render.resolution_x, sc.render.resolution_y = RES; sc.render.resolution_percentage = 100; sc.render.filter_size = 1.5
sc.render.image_settings.file_format = 'PNG'; sc.render.image_settings.color_mode = 'RGBA'
bpy.context.view_layer.update(); probes = []
fl = FRAMES if FRAMES is not None else range(W.shape[0])
MORPH = (D['mi'].astype(np.int64), D['md'].astype(np.float32), D['mw']) if 'mi' in D.files else None   # a shape change on the rest pose (e.g. folded wings), weighted per frame
for f in fl:
    out = np.zeros_like(G); Gf = G
    if MORPH is not None and MORPH[2][f] != 0: Gf = G.copy(); Gf[MORPH[0]] += MORPH[2][f] * MORPH[1]
    for slot, w in ((0, w0), (1, 1 - w0)):
        b = idx[:, slot]
        out += w * (np.einsum('nij,nj->ni', W[f][b], Gf - J[b]) + T[f][b])
    B = np.stack([out[:, 0], -out[:, 2], out[:, 1]], 1).astype(np.float32)
    me.vertices.foreach_set('co', B.ravel())
    if HIDE is not None: me.polygons.foreach_set('material_index', np.unpackbits(HIDE[f])[:NF].astype(np.int32))
    me.update()
    for team in TEAMS:
        h, s_, v = TEAM_HSV[team]; hs.inputs['Hue'].default_value = h; hs.inputs['Saturation'].default_value = s_; hs.inputs['Value'].default_value = v
        if TINT: hs.inputs['Hue'].default_value = 0.5; hs.inputs['Saturation'].default_value = 0.0; tm.inputs['B'].default_value = tuple(TINT[team]) + (1.0,)
        sc.render.filepath = os.path.join(OUT, f'{PFX}{team}_{f:02d}.png'); bpy.ops.render.render(write_still=True)
    pr = []
    for g in D['probe'][f]:
        vv = world_to_camera_view(sc, cam, Vector((float(g[0]), -float(g[2]), float(g[1])))); pr.append([round(vv.x, 5), round(1 - vv.y, 5)])
    probes.append(pr)
me.vertices.foreach_set('co', co.ravel())
if HIDE is not None: me.polygons.foreach_set('material_index', np.zeros(NF, np.int32))
me.update()
result = {'frames': len(list(fl)), 'out': OUT, 'probes': probes[:1]}
import json; open(os.path.join(OUT, PFX + 'probes.json'), 'w').write(json.dumps(probes))
