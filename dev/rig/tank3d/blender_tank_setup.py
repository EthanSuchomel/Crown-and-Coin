# Runs inside Blender. Laser Tank (Ethan's Hi3D model, 2026-12-17) -> scene Tank3D with
#   TankBody   : chassis + treads, with the straight runs of the treads rebuilt from one link each (copies slid along per frame)
#   TankCannon : the coil cannon and its three rings (the game turns this layer to aim)
# Coordinates: X forward (cannon), Y = model x, Z up; X = S*gz, Y = S*gx, Z = S*(gy - ymin) from the GLB's (gx, gy, gz).
# Data from tank_data.npz (made from the GLB's own vertex order, which Blender keeps): cannon mask, straight-run triangles, links.
import bpy, os, numpy as np
SRC = globals().get('SRC', r'C:\Users\ethan\Documents\CrownAndCoin-Godot\art3d\lasertank3d\src'); S = 10.0
sc = bpy.data.scenes.get('Tank3D') or bpy.data.scenes.new('Tank3D'); bpy.context.window.scene = sc
for s_ in list(bpy.data.scenes):
    if s_ is not sc: bpy.data.scenes.remove(s_)
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
for coll in (bpy.data.meshes, bpy.data.materials, bpy.data.images, bpy.data.armatures, bpy.data.actions, bpy.data.cameras):
    for d in list(coll): coll.remove(d)
bpy.ops.import_scene.gltf(filepath=os.path.join(SRC, 'tank_hi3d.glb'))
src = [o for o in sc.objects if o.type == 'MESH'][0]; me = src.data
D = np.load(os.path.join(SRC, 'tank_data.npz')); nv = int(D['nv'][0]); nt = int(D['nt'][0])
can = np.unpackbits(D['can'])[:nv].astype(bool); st = np.unpackbits(D['st'])[:nt].astype(bool)
G0T, G0B, Z1, Z2, PITCH, YMIN = [float(v) for v in D['g']]
assert len(me.vertices) == nv and len(me.polygons) == nt
co = np.zeros(nv * 3, np.float32); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3)
G = np.stack([co[:, 0], co[:, 2], -co[:, 1]], 1)                         # back to GLB (gx, gy, gz)
X = np.stack([S * G[:, 2], S * G[:, 0], S * (G[:, 1] - YMIN)], 1).astype(np.float32)
lv = np.zeros(nt * 3, np.int32); me.loops.foreach_get('vertex_index', lv); T = lv.reshape(-1, 3)
uvl = np.zeros(nt * 3 * 2, np.float32); me.uv_layers.active.data.foreach_get('uv', uvl); uvl = uvl.reshape(-1, 2)
UV = np.zeros((nv, 2), np.float32); UV[lv] = uvl                          # one UV per vertex (the GLB has one)
img = None
for m in me.materials:
    for l in (m.node_tree.links if m and m.node_tree else []):
        if l.to_socket.name == 'Base Color' and l.from_node.bl_idname == 'ShaderNodeTexImage': img = l.from_node.image
if img and not img.packed_file: img.pack()
def unlit(name):
    mat = bpy.data.materials.new(name); mat.use_nodes = True; nt_ = mat.node_tree; nt_.nodes.clear()
    o_ = nt_.nodes.new('ShaderNodeOutputMaterial'); e_ = nt_.nodes.new('ShaderNodeEmission'); t_ = nt_.nodes.new('ShaderNodeTexImage')
    t_.image = img; t_.interpolation = 'Cubic'; nt_.links.new(t_.outputs['Color'], e_.inputs['Color']); nt_.links.new(e_.outputs[0], o_.inputs['Surface'])
    return mat
def hidden():
    mat = bpy.data.materials.new('tank_hidden'); mat.use_nodes = True; nt_ = mat.node_tree; nt_.nodes.clear()
    o_ = nt_.nodes.new('ShaderNodeOutputMaterial'); h_ = nt_.nodes.new('ShaderNodeBsdfTransparent'); nt_.links.new(h_.outputs[0], o_.inputs['Surface'])
    try: mat.surface_render_method = 'DITHERED'
    except Exception: pass
    return mat   # see-through (a Holdout would punch holes in whatever is behind the clipped links)
MAT, HID = unlit('tank_unlit'), hidden()
def make(name, V, F, UVv, mats):
    m = bpy.data.meshes.new(name); m.vertices.add(len(V)); m.vertices.foreach_set('co', V.ravel())
    m.loops.add(len(F) * 3); m.loops.foreach_set('vertex_index', F.ravel().astype(np.int32))
    m.polygons.add(len(F)); m.polygons.foreach_set('loop_start', np.arange(0, len(F) * 3, 3, dtype=np.int32)); m.polygons.foreach_set('loop_total', np.full(len(F), 3, np.int32))
    m.update(); m.validate(clean_customdata=False)
    uv = m.uv_layers.new(name='UVMap'); uv.data.foreach_set('uv', UVv[F.ravel()].ravel())
    for mt in mats: m.materials.append(mt)
    ob = bpy.data.objects.new(name, m); sc.collection.objects.link(ob); return ob
# cannon
Tc = T[can[T].all(1)]; vc = np.unique(Tc); rc = -np.ones(nv, np.int64); rc[vc] = np.arange(len(vc))
make('TankCannon', X[vc], rc[Tc], UV[vc], [MAT]); np.save(os.path.join(SRC, 'tank_cannon_vc.npy'), vc)
# body: static triangles (no cannon, no straight-run belt) + link copies
Ts = T[~can[T].any(1) & ~st]; vb = np.unique(Ts); rb = -np.ones(nv, np.int64); rb[vb] = np.arange(len(vb))
V = [X[vb]]; F = [rb[Ts]]; U = [UV[vb]]; n = len(vb); copies = []
for key, g0, sgn in (('lt', G0T, 1), ('lb', G0B, -1)):
    vs = D[key + '_vs'].astype(np.int64); Tl = D[key + '_T'].astype(np.int64)
    kmin = int(np.floor((Z1 - g0) / PITCH)) - 1; kmax = int(np.ceil((Z2 - g0) / PITCH)) + 1
    for k in range(kmin, kmax + 1):
        f0 = sum(len(f) for f in F)
        copies.append((n, len(vs), f0, len(Tl), k, sgn)); V.append(X[vs]); F.append(Tl + n); U.append(UV[vs]); n += len(vs)
body = make('TankBody', np.concatenate(V), np.concatenate(F), np.concatenate(U), [MAT, HID])
np.save(os.path.join(SRC, 'tank_body_base.npy'), np.concatenate(V).astype(np.float32))
body['copies'] = [list(map(int, c)) for c in copies]; body['clip'] = [S * Z1, S * Z2, S * PITCH]
bpy.data.objects.remove(src)
for o in list(sc.objects):
    if o.name not in ('TankBody', 'TankCannon'): bpy.data.objects.remove(o)
sc.render.engine = 'BLENDER_EEVEE'; sc.render.film_transparent = True; sc.view_settings.view_transform = 'Standard'
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(SRC, 'tank_rigged.blend'))
result = {'body_verts': n, 'body_tris': int(sum(len(f) for f in F)), 'cannon_verts': int(len(vc)), 'copies': len(copies),
          'X_range': [round(float(v), 3) for v in X.min(0)] + [round(float(v), 3) for v in X.max(0)]}
