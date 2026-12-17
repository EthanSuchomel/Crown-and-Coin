# Runs inside Blender after blender_ptero_setup.py (scene Ptero3D, PteroMesh: head +X, near side -Y, 9 m from the
# feet to the beak tip, wings raised as modelled). Builds PteroLow (decimated, unlit skin, inner shell) and PteroRig.
# Bones were placed 1:1 from slices of the mesh: torso x 2.0-4.8 (z 0.6-2.0, half-width 0.55-0.6), neck and head
# x 4.6-9.0 (beak tip 9.0, 2.36), wing leading edge from the shoulder (4.6, -0.55, 2.3) up to the hand claws (4.35,
# -1.0, 5.0) and back to the wingtip (1.3, -1.65, 8.5), legs trailing back to the feet at x 0.2.
# Weights: each wing goes rigidly with its wing bone outside the torso (beyond |y| 0.72, or above the torso's top near
# the shoulder), blending over |y| 0.45-0.72; the wingtip part above the hand (z > 5) goes with the finger bone.
# The wing turns about a hinge along the torso's top side (see blender_ptero_anim.py), so its root stays attached.
import bpy, numpy as np
from mathutils import kdtree
sc = bpy.data.scenes['Ptero3D']; bpy.context.window.scene = sc
src = sc.objects['PteroMesh']
BONES = {
    'root': ((2.0, 0, 1.2), (4.6, 0, 1.6), None),
    'neck': ((4.6, 0, 1.9), (5.4, 0, 2.45), 'root'),
    'head': ((5.4, 0, 2.5), (9.0, 0, 2.36), 'neck'),
    'nWing': ((4.6, -0.55, 2.3), (4.35, -1.0, 5.0), 'root'),
    'nFinger': ((4.35, -1.0, 5.0), (1.3, -1.65, 8.5), 'nWing'),
    'fWing': ((4.6, 0.55, 2.3), (4.35, 1.0, 5.0), 'root'),
    'fFinger': ((4.35, 1.0, 5.0), (1.3, 1.65, 8.5), 'fWing'),
    'nThigh': ((2.3, -0.35, 1.0), (1.5, -0.45, 0.6), 'root'),
    'nShin': ((1.5, -0.45, 0.6), (0.8, -0.5, 0.3), 'nThigh'),
    'nFoot': ((0.8, -0.5, 0.3), (0.2, -0.5, 0.1), 'nShin'),
    'fThigh': ((2.3, 0.35, 1.0), (1.5, 0.45, 0.6), 'root'),
    'fShin': ((1.5, 0.45, 0.6), (0.8, 0.5, 0.3), 'fThigh'),
    'fFoot': ((0.8, 0.5, 0.3), (0.2, 0.5, 0.1), 'fShin'),
}
for nm in ('PteroLow', 'PteroRig'):
    o = sc.objects.get(nm)
    if o: bpy.data.objects.remove(o)
low = src.copy(); low.data = src.data.copy(); low.name = 'PteroLow'; sc.collection.objects.link(low)
for m in list(low.modifiers): low.modifiers.remove(m)
dec = low.modifiers.new('Dec', 'DECIMATE'); dec.ratio = globals().get('DEC', 0.08)
bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); ev = low.evaluated_get(dg)
me = bpy.data.meshes.new_from_object(ev); old = low.data; low.modifiers.clear(); low.data = me; bpy.data.meshes.remove(old)
src.hide_render = True; src.hide_viewport = True
me.materials.clear(); me.materials.append(bpy.data.materials['ptero_unlit'])
ad = bpy.data.armatures.new('PteroRig'); arm = bpy.data.objects.new('PteroRig', ad); sc.collection.objects.link(arm)
for o in sc.objects: o.select_set(False)
bpy.context.view_layer.objects.active = arm; arm.select_set(True)
bpy.ops.object.mode_set(mode='EDIT')
for nm, (h, t, p) in BONES.items():
    b = ad.edit_bones.new(nm); b.head = h; b.tail = t; b.roll = 0
for nm, (h, t, p) in BONES.items():
    if p: ad.edit_bones[nm].parent = ad.edit_bones[p]
bpy.ops.object.mode_set(mode='OBJECT')
low.parent = arm
am = low.modifiers.new('Armature', 'ARMATURE'); am.object = arm
core = low.modifiers.new('Core', 'SOLIDIFY'); core.thickness, core.offset, core.use_rim = 0.03, -1, False
n = len(me.vertices); co = np.zeros(n * 3); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3)
X, Y, Z = co[:, 0], co[:, 1], co[:, 2]
names = list(BONES); ix = {k: i for i, k in enumerate(names)}
def ss(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def dist(p, a, b):
    a = np.array(a); b = np.array(b); ab = b - a; t = np.clip(((p - a) @ ab) / (ab @ ab), 0, 1)
    return np.linalg.norm(p - (a + t[:, None] * ab), axis=1)
W = np.zeros((n, len(names)), np.float32)
# body: root, neck from x 4.7, head from x 5.35
hb = ss(5.2, 5.5, X); nb = ss(4.55, 4.85, X) * (1 - hb)
W[:, ix['head']] = hb; W[:, ix['neck']] = nb; W[:, ix['root']] = 1 - hb - nb
# legs: behind the hips and low, each on its own side; nearest bone with a short blend at the joints
TAU = globals().get('LEG_TAU', 0.03)
legzone = (1 - ss(2.2, 2.6, X)) * (1 - ss(1.2, 1.5, Z))
for s_, chain in ((-1, ['nThigh', 'nShin', 'nFoot']), (1, ['fThigh', 'fShin', 'fFoot'])):
    side = ss(0.0, 0.08, s_ * Y)
    dd = np.stack([dist(co, *BONES[b][:2]) for b in chain], 1)
    lw = np.exp(-(dd - dd.min(1, keepdims=True)) / TAU); lw /= lw.sum(1, keepdims=True)
    share = legzone * side * (1 - ss(0.35, 0.55, dd.min(1)))
    W *= (1 - share[:, None]); W[:, [ix[b] for b in chain]] += lw * share[:, None]
# wings
ztop = np.interp(X, [1.6, 4.6], [1.2, 2.1])
for s_, wb, fb in ((-1, 'nWing', 'nFinger'), (1, 'fWing', 'fFinger')):
    out = ss(0.45, 0.72, s_ * Y)                                             # beyond the torso's side
    above = ss(ztop + 0.1, ztop + 0.45, Z) * ss(0.12, 0.3, s_ * Y)            # or above its top, near the shoulder
    g = np.maximum(out, above) * (1 - ss(4.75, 5.0, X))                       # not the neck and head
    g = g * np.maximum(ss(0.9, 1.8, Z), ss(1.3, 1.7, X))                      # the trailing corner blends into the legs
    fw = ss(4.7, 5.3, Z)
    W *= (1 - g[:, None]); W[:, ix[wb]] += g * (1 - fw); W[:, ix[fb]] += g * fw
# seam weld (both copies of a cut point move together) and a light smoothing outside the wings
kd = kdtree.KDTree(n)
for i in range(n): kd.insert(co[i], i)
kd.balance(); rep = np.arange(n)
for i in range(n):
    if rep[i] != i: continue
    for (_, j, _) in kd.find_range(co[i], 0.002):
        if j > i and rep[j] == j: rep[j] = i
ed = np.zeros(len(me.edges) * 2, np.int64); me.edges.foreach_get('vertices', ed); ed = ed.reshape(-1, 2)
E = np.vstack([ed, np.array([[i, rep[i]] for i in range(n) if rep[i] != i]).reshape(-1, 2)])
keep = W[:, [ix[b] for b in ('nWing', 'nFinger', 'fWing', 'fFinger')]].sum(1) > 0.99; W0 = W.copy()
for _ in range(globals().get('SMOOTH', 2)):
    S_ = np.zeros_like(W); cn = np.zeros(n, np.float32)
    np.add.at(S_, E[:, 0], W[E[:, 1]]); np.add.at(S_, E[:, 1], W[E[:, 0]]); np.add.at(cn, E[:, 0], 1); np.add.at(cn, E[:, 1], 1)
    k = cn > 0; W[k] = 0.5 * W[k] + 0.5 * S_[k] / cn[k, None]
W[keep] = W0[keep]
acc = np.zeros_like(W); cnt = np.zeros(n, np.float32); np.add.at(acc, rep, W); np.add.at(cnt, rep, 1); W = acc[rep] / cnt[rep, None]
s = W.sum(1, keepdims=True); s[s == 0] = 1; W /= s; W[W < 0.01] = 0; s = W.sum(1, keepdims=True); s[s == 0] = 1; W /= s
for nm in names:
    g_ = low.vertex_groups.new(name=nm); gi = ix[nm]
    idx = np.nonzero(W[:, gi])[0]; q = np.round(W[idx, gi] * 100) / 100
    for val in np.unique(q): g_.add(idx[q == val].tolist(), float(val), 'REPLACE')
result = {'verts': n, 'parts': {nm: int((W[:, ix[nm]] > 0.5).sum()) for nm in names}}
