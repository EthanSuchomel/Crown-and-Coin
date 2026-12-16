# Runs inside Blender. Builds the Stegosaurus rig from Ethan's Hi3D model (scene Stego3D, mesh StegoMesh, already turned
# side-on: head +X, near side -Y, feet on the ground, 9 m long). Bones were placed 1:1 from gridded renders of the model
# (near half and far half rendered separately so each leg could be read on its own).
#  - StegoLow: a decimated copy (about 60k verts) with an unlit texture material and a flat brown inner shell (Core)
#  - StegoRig: spine (root, chest, neck, head), tail1-4, and three bones per leg
#  - weights are built from the shape, not computed by heat: the body and plates follow the nearest spine/tail bone,
#    each leg follows its bones inside its thigh/upper-arm ellipse, a tube round its lower bones and a box round its foot.
#    (the far feet reach in under the body, to about y -0.3, so their boxes do too)
#    The model's parts are cut along flat planes, so both copies of every seam point get the same weights.
import bpy, numpy as np, math
from mathutils import Vector, kdtree
sc = bpy.data.scenes['Stego3D']; bpy.context.window.scene = sc
src = sc.objects['StegoMesh']
BONES = {   # name: (head, tail, parent)
    'root': ((4.2, 0, 2.7), (5.6, 0, 2.5), None),
    'chest': ((5.6, 0, 2.5), (7.0, 0, 2.15), 'root'),
    'neck': ((7.0, 0, 2.15), (7.9, -0.05, 1.85), 'chest'),
    'head': ((7.9, -0.05, 1.85), (9.0, -0.2, 1.6), 'neck'),
    'tail1': ((3.6, 0, 2.75), (2.6, 0, 2.85), 'root'),
    'tail2': ((2.6, 0, 2.85), (1.7, 0, 3.35), 'tail1'),
    'tail3': ((1.7, 0, 3.35), (1.15, 0, 3.95), 'tail2'),
    'tail4': ((1.15, 0, 3.95), (0.55, 0, 4.45), 'tail3'),
    'nThigh': ((4.4, -1.0, 2.85), (4.6, -1.25, 1.35), 'root'),
    'nShin': ((4.6, -1.25, 1.35), (4.35, -1.35, 0.45), 'nThigh'),
    'nFoot': ((4.35, -1.35, 0.45), (4.8, -1.4, 0.05), 'nShin'),
    'fThigh': ((3.35, 0.75, 2.85), (3.1, 0.85, 1.4), 'root'),
    'fShin': ((3.1, 0.85, 1.4), (2.3, 0.7, 0.7), 'fThigh'),
    'fFoot': ((2.3, 0.7, 0.7), (2.95, 0.7, 0.05), 'fShin'),
    'nUp': ((6.15, -0.95, 2.55), (6.05, -1.2, 1.15), 'chest'),
    'nFore': ((6.05, -1.2, 1.15), (6.25, -1.4, 0.4), 'nUp'),
    'nPaw': ((6.25, -1.4, 0.4), (6.65, -1.5, 0.05), 'nFore'),
    'fUp': ((6.55, 0.8, 2.3), (6.4, 0.85, 1.2), 'chest'),
    'fFore': ((6.4, 0.85, 1.2), (7.15, 0.85, 0.4), 'fUp'),
    'fPaw': ((7.15, 0.85, 0.4), (7.7, 0.8, 0.05), 'fFore'),
}
BONES.update(globals().get('BONE_EDIT', {}))
# ---- low-poly copy ----
for nm in ('StegoLow', 'StegoRig'):
    o = sc.objects.get(nm)
    if o: bpy.data.objects.remove(o)
low = src.copy(); low.data = src.data.copy(); low.name = 'StegoLow'; sc.collection.objects.link(low)
for m in list(low.modifiers): low.modifiers.remove(m)
for g in list(low.vertex_groups): low.vertex_groups.remove(g)
low.hide_viewport = False; low.hide_render = False
dec = low.modifiers.new('Dec', 'DECIMATE'); dec.ratio = globals().get('DEC', 0.235)
bpy.context.view_layer.update()
dg = bpy.context.evaluated_depsgraph_get(); ev = low.evaluated_get(dg)
me = bpy.data.meshes.new_from_object(ev); old = low.data; low.modifiers.clear(); low.data = me; bpy.data.meshes.remove(old)
src.hide_render = True; src.hide_viewport = True
# materials: unlit texture + flat brown inner shell
img = [n.image for n in bpy.data.materials['stego_unlit'].node_tree.nodes if n.bl_idname == 'ShaderNodeTexImage'][0]
inner = bpy.data.materials.get('stego_inner') or bpy.data.materials.new('stego_inner')
inner.use_nodes = True; nt = inner.node_tree; nt.nodes.clear()
o_ = nt.nodes.new('ShaderNodeOutputMaterial'); e_ = nt.nodes.new('ShaderNodeEmission'); e_.inputs['Color'].default_value = (0.36, 0.2, 0.09, 1)
nt.links.new(e_.outputs[0], o_.inputs['Surface'])
me.materials.clear(); me.materials.append(bpy.data.materials['stego_unlit']); me.materials.append(inner)
# ---- armature ----
ad = bpy.data.armatures.new('StegoRig'); arm = bpy.data.objects.new('StegoRig', ad); sc.collection.objects.link(arm)
for o in sc.objects: o.select_set(False)
bpy.context.view_layer.objects.active = arm; arm.select_set(True)
bpy.ops.object.mode_set(mode='EDIT')
for nm, (h, t, p) in BONES.items():
    b = ad.edit_bones.new(nm); b.head = h; b.tail = t; b.roll = 0
for nm, (h, t, p) in BONES.items():
    if p:
        b = ad.edit_bones[nm]; b.parent = ad.edit_bones[p]; b.use_connect = False
bpy.ops.object.mode_set(mode='OBJECT')
low.parent = arm
am = low.modifiers.new('Armature', 'ARMATURE'); am.object = arm
core = low.modifiers.new('Core', 'SOLIDIFY'); core.thickness, core.offset, core.use_rim, core.material_offset = 0.06, -1, False, 1
# ---- weights ----
n = len(me.vertices); co = np.zeros(n * 3); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3)
X, Y, Z = co[:, 0], co[:, 1], co[:, 2]
names = list(BONES); ix = {k: i for i, k in enumerate(names)}
def ss(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def dist(p, a, b):
    a = np.array(a); b = np.array(b); ab = b - a; t = np.clip(((p - a) @ ab) / (ab @ ab), 0, 1)
    return np.linalg.norm(p - (a + t[:, None] * ab), axis=1)
SPINE = ['root', 'chest', 'neck', 'head', 'tail1', 'tail2', 'tail3', 'tail4']
W = np.zeros((n, len(names)), np.float32)
# body, plates and tail follow the spine by position along the body (x) only, so everything standing on the back
# (the plates) moves exactly with the stretch of back below it instead of stretching when the tail or hips move.
# Each plate (found as the thin part above the back ridge) is then made rigid: all of it takes the weights of the
# middle of its base. The spikes at the end of the tail go wholly with tail4. (Ethan, 2026-12-15: "the tail and back
# fins are lumped into movement together stretching the back fins when the tail bobs")
JOINTS = globals().get('JOINTS', [(1.3, 0.15), (1.75, 0.18), (2.6, 0.25), (3.4, 0.3), (5.6, 0.35), (7.0, 0.3), (7.9, 0.25)])
ORDER_X = ['tail4', 'tail3', 'tail2', 'tail1', 'root', 'chest', 'neck', 'head']   # back to front
def spine_w(x):
    t = [ss(b - w, b + w, x) for b, w in JOINTS]
    out = []
    for i in range(len(ORDER_X)):
        lo = t[i - 1] if i > 0 else np.ones_like(x); hi = t[i] if i < len(t) else np.zeros_like(x)
        out.append(lo * (1 - hi))
    return np.stack(out, 1)
W = np.zeros((n, len(names)), np.float32)
SW = spine_w(X)
for k, b in enumerate(ORDER_X): W[:, ix[b]] = SW[:, k]
# the back ridge: going up through each slice of the body, where it narrows to the plates
xs = np.arange(1.3, 8.05, 0.1); rz = np.full(len(xs), np.nan)
for i, xv in enumerate(xs):
    sl = co[np.abs(X - xv) < 0.06]
    if len(sl) < 30: continue
    wide = False
    for zv in np.arange(1.5, 5.8, 0.05):
        t_ = sl[np.abs(sl[:, 2] - zv) < 0.04]
        wd = np.ptp(t_[:, 1]) if len(t_) > 3 else 0
        if wd > 0.6: wide = True
        elif wide and wd <= 0.45: rz[i] = zv; break
okr = ~np.isnan(rz); rz = np.interp(xs, xs[okr], rz[okr]); rz = np.convolve(np.pad(rz, 2, mode='edge'), np.ones(5) / 5, 'valid')
RIDGE = np.interp(X, xs, rz)
plate = (X > 1.3) & (X < 8.0) & (Z > RIDGE + 0.05) & (np.abs(Y) < 0.6)
spike = (X < 1.2) | ((X <= 1.6) & (Z > 4.15))
ed0 = np.zeros(len(me.edges) * 2, np.int64); me.edges.foreach_get('vertices', ed0); ed0 = ed0.reshape(-1, 2)
pe = ed0[plate[ed0[:, 0]] & plate[ed0[:, 1]]]
par_ = np.arange(n)
def fnd(a):
    r = a
    while par_[r] != r: r = par_[r]
    while par_[a] != r: par_[a], a = r, par_[a]
    return r
for a_, b_ in pe:
    ra, rb = fnd(a_), fnd(b_)
    if ra != rb: par_[ra] = rb
groups = {}
for i in np.nonzero(plate)[0]: groups.setdefault(fnd(i), []).append(i)
n_plates = 0
for g in groups.values():
    g = np.array(g)
    if len(g) < 20: continue
    base = g[Z[g] <= np.percentile(Z[g], 15)]
    W[g] = spine_w(np.array([X[base].mean()]))[0][[ORDER_X.index(b) if b in ORDER_X else 0 for b in names]] * \
        np.array([1.0 if b in ORDER_X else 0.0 for b in names])
    n_plates += 1
W[spike] = 0; W[spike, ix['tail4']] = 1
RIGID = plate | spike
SPEC = {   # bones, side gate, thigh/upper-arm ellipse centre (x,z) and radii, tube radius, lower-leg box (x0,x1,y0,y1,ztop), rim
    'nearHind': (['nThigh', 'nShin', 'nFoot'], 1 - ss(-0.7, -0.45, Y), (4.45, 1.95), (0.75, 0.75), 0.45, (3.9, 5.3, -2.1, -0.55, 1.3), 0.5),
    'farHind': (['fThigh', 'fShin', 'fFoot'], ss(0.3, 0.5, Y), (3.35, 1.95), (0.65, 0.7), 0.4, (1.55, 3.4, -0.35, 1.4, 1.3), 0.5),
    'nearFront': (['nUp', 'nFore', 'nPaw'], 1 - ss(-0.6, -0.4, Y), (6.2, 1.6), (0.55, 0.55), 0.35, (5.65, 7.05, -2.1, -0.55, 1.1), 0.45),
    'farFront': (['fUp', 'fFore', 'fPaw'], ss(0.35, 0.55, Y), (6.58, 1.6), (0.5, 0.5), 0.35, (6.05, 8.05, -0.3, 1.4, 1.1), 0.45),
}
SPEC.update(globals().get('SPEC_EDIT', {}))
shares = {}
for leg, (chain, side, c, r, tube, low_box, rim) in SPEC.items():
    dd = np.stack([dist(co, *BONES[b][:2]) for b in chain], 1)
    e = np.sqrt(((X - c[0]) / r[0]) ** 2 + ((Z - c[1]) / r[1]) ** 2)
    share = np.maximum(1 - ss(rim, 1.05, e), np.maximum(1 - ss(tube, tube + 0.15, dd[:, 1]), 1 - ss(tube + 0.05, tube + 0.2, dd[:, 2]))) * side
    x0, x1, y0, y1, ztop = low_box
    box = (1 - ss(ztop, ztop + 0.25, Z)) * ss(x0 - 0.15, x0, X) * (1 - ss(x1, x1 + 0.15, X)) * ss(y0 - 0.1, y0, Y) * (1 - ss(y1, y1 + 0.1, Y))
    share = np.maximum(share, box)
    lw = 1 / (dd ** 4 + 1e-4); lw /= lw.sum(1, keepdims=True)
    cols = [ix[b] for b in chain]
    W *= (1 - share[:, None]); W[:, cols] += lw * share[:, None]; shares[leg] = share
# seam weld + smoothing
kd = kdtree.KDTree(n)
for i in range(n): kd.insert(co[i], i)
kd.balance()
rep = np.arange(n)
for i in range(n):
    if rep[i] != i: continue
    for (_, j, _) in kd.find_range(co[i], 0.002):
        if j > i and rep[j] == j: rep[j] = i
ed = np.zeros(len(me.edges) * 2, np.int64); me.edges.foreach_get('vertices', ed); ed = ed.reshape(-1, 2)
E = np.vstack([ed, np.array([[i, rep[i]] for i in range(n) if rep[i] != i]).reshape(-1, 2)])
W_RIGID = W[RIGID].copy()
for _ in range(globals().get('SMOOTH', 2)):
    S_ = np.zeros_like(W); cn = np.zeros(n, np.float32)
    np.add.at(S_, E[:, 0], W[E[:, 1]]); np.add.at(S_, E[:, 1], W[E[:, 0]]); np.add.at(cn, E[:, 0], 1); np.add.at(cn, E[:, 1], 1)
    k = cn > 0; W[k] = 0.5 * W[k] + 0.5 * S_[k] / cn[k, None]
acc = np.zeros_like(W); cnt = np.zeros(n, np.float32); np.add.at(acc, rep, W); np.add.at(cnt, rep, 1); W = acc[rep] / cnt[rep, None]
W[RIGID] = W_RIGID   # plates and spikes stay rigid
# hind legs never pull on the front legs and the other way round
for chain, sel in ((['nThigh', 'nShin', 'nFoot'], X > 5.6), (['fThigh', 'fShin', 'fFoot'], X > 4.4),
                   (['nUp', 'nFore', 'nPaw'], X < 5.4), (['fUp', 'fFore', 'fPaw'], X < 5.7)):
    for b in chain: W[sel, ix[b]] = 0
s = W.sum(1, keepdims=True); s[s == 0] = 1; W /= s; W[W < 0.01] = 0; s = W.sum(1, keepdims=True); s[s == 0] = 1; W /= s
for nm in names:
    g = low.vertex_groups.new(name=nm); gi = ix[nm]
    idx = np.nonzero(W[:, gi])[0]; q = np.round(W[idx, gi] * 100) / 100
    for val in np.unique(q): g.add(idx[q == val].tolist(), float(val), 'REPLACE')
result = {'plates': n_plates, 'rigid': int(RIGID.sum()), 'verts': n, 'seam_pairs': int((rep != np.arange(n)).sum()), 'legs': {k: int((v > 0.5).sum()) for k, v in shares.items()}}
