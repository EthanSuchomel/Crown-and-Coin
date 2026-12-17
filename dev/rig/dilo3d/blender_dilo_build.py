# Runs inside Blender. Builds the Dilophosaurus rig from Ethan's Hi3D model (scene Dilo3D, mesh DiloMesh, already
# side-on: head +X, near side -Y, feet on the ground, 9 m long including the tail). Bones were placed 1:1 from gridded
# renders of the model's near half, far half and top view.
#  - DiloLow: a decimated copy with an unlit texture material and a flat inner shell (Core)
#  - DiloRig: spine (root, chest, neck, head, jaw), tail1-4, legs (thigh, shin, metatarsus, toes) and arms
#  - weights are built from the shape: body, neck and tail follow the spine by position along the body (x), the jaw
#    takes everything below the mouth line, each leg and arm follows its own bones inside its own shapes, and the
#    model's cut seams are welded so both copies of every seam point move together.
import bpy, numpy as np, math
from mathutils import kdtree
sc = bpy.data.scenes['Dilo3D']; bpy.context.window.scene = sc
src = sc.objects['DiloMesh']
BONES = {   # name: (head, tail, parent) -- placed 1:1 from 200 px/m gridded renders of the near half, far half and top
            # view of the model (2026-12-16)
    'root': ((5.8, 0, 2.3), (7.0, 0, 2.35), None),
    'chest': ((7.0, 0, 2.35), (7.55, 0, 2.55), 'root'),
    'neck': ((7.55, 0, 2.55), (7.95, 0, 2.95), 'chest'),
    'head': ((7.95, 0, 2.95), (9.0, 0, 2.75), 'neck'),
    'jaw': ((8.15, 0, 2.8), (8.85, 0, 2.65), 'head'),
    'tail1': ((5.0, 0, 2.15), (3.8, 0, 2.22), 'root'),
    'tail2': ((3.8, 0, 2.22), (2.6, 0, 2.42), 'tail1'),
    'tail3': ((2.6, 0, 2.42), (1.4, 0, 2.6), 'tail2'),
    'tail4': ((1.4, 0, 2.6), (0.05, 0, 2.65), 'tail3'),
    'nThigh': ((5.8, -0.5, 2.55), (6.05, -0.6, 1.52), 'root'),
    'nShin': ((6.05, -0.6, 1.52), (5.02, -0.72, 0.92), 'nThigh'),
    'nMeta': ((5.02, -0.72, 0.92), (5.1, -0.85, 0.3), 'nShin'),
    'nToe': ((5.1, -0.85, 0.3), (5.6, -1.0, 0.12), 'nMeta'),
    'fThigh': ((5.8, 0.5, 2.55), (6.1, 0.6, 1.45), 'root'),
    'fShin': ((6.1, 0.6, 1.45), (5.6, 0.7, 0.76), 'fThigh'),
    'fMeta': ((5.6, 0.7, 0.76), (6.42, 0.85, 0.25), 'fShin'),
    'fToe': ((6.42, 0.85, 0.25), (6.8, 1.0, 0.07), 'fMeta'),
    'nArm': ((7.2, -0.4, 2.2), (7.05, -0.45, 1.68), 'chest'),
    'nFore': ((7.05, -0.45, 1.68), (7.5, -0.48, 1.5), 'nArm'),
    'nHand': ((7.5, -0.48, 1.5), (7.72, -0.5, 1.12), 'nFore'),
    'fArm': ((7.2, 0.4, 2.1), (7.1, 0.45, 1.7), 'chest'),
    'fFore': ((7.1, 0.45, 1.7), (7.6, 0.5, 1.57), 'fArm'),
    'fHand': ((7.6, 0.5, 1.57), (7.82, 0.5, 1.12), 'fFore'),
}
BONES.update(globals().get('BONE_EDIT', {}))
for nm in ('DiloLow', 'DiloRig'):
    o = sc.objects.get(nm)
    if o: bpy.data.objects.remove(o)
low = src.copy(); low.data = src.data.copy(); low.name = 'DiloLow'; sc.collection.objects.link(low)
for m in list(low.modifiers): low.modifiers.remove(m)
for g in list(low.vertex_groups): low.vertex_groups.remove(g)
low.hide_viewport = False; low.hide_render = False
dec = low.modifiers.new('Dec', 'DECIMATE'); dec.ratio = globals().get('DEC', 0.065)   # 1M verts -> about 65k
bpy.context.view_layer.update()
dg = bpy.context.evaluated_depsgraph_get(); ev = low.evaluated_get(dg)
me = bpy.data.meshes.new_from_object(ev); old = low.data; low.modifiers.clear(); low.data = me; bpy.data.meshes.remove(old)
src.hide_render = True; src.hide_viewport = True
inner = bpy.data.materials.get('dilo_inner') or bpy.data.materials.new('dilo_inner')
inner.use_nodes = True; nt = inner.node_tree; nt.nodes.clear()
o_ = nt.nodes.new('ShaderNodeOutputMaterial'); e_ = nt.nodes.new('ShaderNodeEmission'); e_.inputs['Color'].default_value = (0.40, 0.22, 0.10, 1)   # brown like the skin: gaps at seams don't show
nt.links.new(e_.outputs[0], o_.inputs['Surface'])
me.materials.clear(); me.materials.append(bpy.data.materials['dilo_unlit']); me.materials.append(inner)
ad = bpy.data.armatures.new('DiloRig'); arm = bpy.data.objects.new('DiloRig', ad); sc.collection.objects.link(arm)
for o in sc.objects: o.select_set(False)
bpy.context.view_layer.objects.active = arm; arm.select_set(True)
bpy.ops.object.mode_set(mode='EDIT')
for nm, (h, t, p) in BONES.items():
    b = ad.edit_bones.new(nm); b.head = h; b.tail = t; b.roll = 0
for nm, (h, t, p) in BONES.items():
    if p: b = ad.edit_bones[nm]; b.parent = ad.edit_bones[p]; b.use_connect = False
bpy.ops.object.mode_set(mode='OBJECT')
low.parent = arm
am = low.modifiers.new('Armature', 'ARMATURE'); am.object = arm
core = low.modifiers.new('Core', 'SOLIDIFY'); core.thickness, core.offset, core.use_rim, core.material_offset = 0.05, -1, False, 1
# ---- weights ----
n = len(me.vertices); co = np.zeros(n * 3); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3)
X, Y, Z = co[:, 0], co[:, 1], co[:, 2]
names = list(BONES); ix = {k: i for i, k in enumerate(names)}
def ss(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def dist(p, a, b):
    a = np.array(a); b = np.array(b); ab = b - a; t = np.clip(((p - a) @ ab) / (ab @ ab), 0, 1)
    return np.linalg.norm(p - (a + t[:, None] * ab), axis=1)
W = np.zeros((n, len(names)), np.float32)
JOINTS = globals().get('JOINTS', [(1.4, 0.4), (2.6, 0.45), (3.8, 0.45), (5.0, 0.4), (7.0, 0.35), (7.55, 0.2), (7.95, 0.12)])
ORDER_X = ['tail4', 'tail3', 'tail2', 'tail1', 'root', 'chest', 'neck', 'head']
t_ = [ss(b - w, b + w, X) for b, w in JOINTS]
for i, b in enumerate(ORDER_X):
    lo = t_[i - 1] if i > 0 else np.ones(n); hi = t_[i] if i < len(t_) else np.zeros(n)
    W[:, ix[b]] = lo * (1 - hi)
# the back of the skull and its knobs reach back over the neck: all of it moves with the head, so the knobs don't
# stay behind as a spike when the head drops for the headbutt
SKX, SKZ = globals().get('SKULL', (7.92, 3.1))   # the crest and the top of the skull go with the head
sk = ss(SKX - 0.08, SKX + 0.08, X) * ss(SKZ - 0.08, SKZ + 0.08, Z)
W *= (1 - sk[:, None]); W[:, ix['head']] += sk
# the lower jaw: everything in the head below the mouth line
# the mouth line, measured from the gap between the jaws in the model: the lower jaw ends at x 8.55, so in front of
# that the line drops away and the whole snout stays with the head (a straight line put the snout tip on the jaw,
# and it poked up through the head when the jaw closed)
MOUTH = globals().get('MOUTH', [(8.15, 2.85), (8.5, 2.78), (8.9, 2.68), (9.2, 2.66)])   # the closed mouth line, measured from the model
mz = np.interp(X, [p[0] for p in MOUTH], [p[1] for p in MOUTH])
JX = globals().get('JAWX', (8.0, 8.2)); jaw = ss(JX[0], JX[1], X) * (1 - ss(mz - 0.03, mz + 0.03, Z))
# the red roof of the mouth at the back corner: with the jaw shut it showed as a red wedge above the jaw, so it goes
# partly with the jaw and tucks up inside the head when the mouth closes
uvl = me.uv_layers.active.data; lv = np.zeros(len(me.loops), np.int64); me.loops.foreach_get('vertex_index', lv)
uv = np.zeros(len(uvl) * 2); uvl.foreach_get('uv', uv); uv = uv.reshape(-1, 2)
vuv = np.zeros((n, 2)); vuv[lv] = uv
_img = [nd.image for nd in bpy.data.materials['dilo_unlit'].node_tree.nodes if nd.bl_idname == 'ShaderNodeTexImage'][0].copy()
_img.scale(1024, 1024); _px = np.zeros(1024 * 1024 * 4, np.float32); _img.pixels.foreach_get(_px); _px = _px.reshape(1024, 1024, 4); bpy.data.images.remove(_img)
_c = _px[np.clip((vuv[:, 1] * 1024).astype(int), 0, 1023), np.clip((vuv[:, 0] * 1024).astype(int), 0, 1023), :3]
red = (_c[:, 0] > 1.35 * _c[:, 1]) & (_c[:, 0] > 1.35 * _c[:, 2]) & (_c[:, 0] > 0.2)
palate = globals().get('USE_PALATE', False) & red & (X > 7.85) & (X < 8.6) & (Z > 2.9) & (Z < 3.3) & (jaw < 0.5)
jaw = np.where(palate, np.maximum(jaw, globals().get('PALATE', 0.65)), jaw)
W *= (1 - jaw[:, None]); W[:, ix['jaw']] += jaw
SPEC = {   # bones, side gate, upper ellipse centre (x,z) and radii, tube radius, lower box (x0,x1,y0,y1,ztop), rim
    # lower boxes reach z 1.25: nothing below the belly (z ~1.35) is body, and the thick knees sit up to 0.35 m from
    # their bones (the far knee's front stayed partly with the body and stuck out as a flap in the walk)
    # side gates: up at the belly the legs only take their own side (|y| > 0.12-0.3); below the belly (z < 1.45) the
    # inner faces of the thighs and knees reach in to y +-0.25, so there each leg takes everything on its side of the
    # middle -- the inner knee skin otherwise stayed with the body and stuck out as a flap when the leg swung back
    'nearLeg': (['nThigh', 'nShin', 'nMeta', 'nToe'], (1 - ss(-0.3, -0.12, Y)) * ss(1.45, 1.75, Z) + (1 - ss(-0.06, 0.0, Y)) * (1 - ss(1.45, 1.75, Z)), (5.8, 2.1), (0.6, 0.6), 0.3, (4.6, 6.45, -1.8, -0.35, 1.25), 0.55),
    'farLeg': (['fThigh', 'fShin', 'fMeta', 'fToe'], ss(0.12, 0.3, Y) * ss(1.45, 1.75, Z) + ss(0.0, 0.06, Y) * (1 - ss(1.45, 1.75, Z)), (5.8, 2.1), (0.6, 0.6), 0.3, (5.2, 7.05, 0.35, 1.8, 1.25), 0.55),
    'nearArm': (['nArm', 'nFore', 'nHand'], 1 - ss(-0.25, -0.12, Y), (7.15, 1.95), (0.25, 0.32), 0.2, (7.3, 8.1, -1.0, -0.12, 1.6), 0.7),
    'farArm': (['fArm', 'fFore', 'fHand'], ss(0.12, 0.25, Y), (7.15, 1.9), (0.25, 0.32), 0.2, (7.3, 8.1, 0.12, 1.0, 1.6), 0.7),
}
SPEC.update(globals().get('SPEC_EDIT', {}))
FRONT_FADE = globals().get('FRONT_FADE', {'nearLeg': 1.6, 'farLeg': 1.6})
THIGH_TUBE_Z = globals().get('THIGH_TUBE_Z', {'nearLeg': (1.6, 1.9), 'farLeg': (1.6, 1.9)})
shares = {}
for leg, (chain, side, c, r, tube, box_, rim) in SPEC.items():
    dd = np.stack([dist(co, *BONES[b][:2]) for b in chain], 1)
    e = np.sqrt(((X - c[0]) / r[0]) ** 2 + ((Z - c[1]) / r[1]) ** 2)
    # in front of the thigh the blend into the body is longer (FRONT_FADE): with a short blend the thigh's front edge
    # slid under the belly skin when the leg swung forward and showed as a cut through the thigh (Ethan 2026-12-16)
    fo = np.where(X > c[0], FRONT_FADE.get(leg, 1.05), 1.05)
    share = 1 - np.clip((e - rim) / (fo - rim), 0, 1) ** 2 * (3 - 2 * np.clip((e - rim) / (fo - rim), 0, 1))
    for k in range(1, len(chain)):
        share = np.maximum(share, 1 - ss(tube, tube + 0.15, dd[:, k]))
    # the lower thigh down to the knee is solidly leg too (below the hip blend), so the knee doesn't leave skin behind
    TZ = globals().get('THIGH_TUBE_Z', {}).get(leg)
    if TZ: share = np.maximum(share, (1 - ss(tube, tube + 0.15, dd[:, 0])) * (1 - ss(TZ[0], TZ[1], Z)))
    share = share * side
    x0, x1, y0, y1, ztop = box_
    box = (1 - ss(ztop, ztop + 0.25, Z)) * ss(x0 - 0.15, x0, X) * (1 - ss(x1, x1 + 0.15, X)) * ss(y0 - 0.1, y0, Y) * (1 - ss(y1, y1 + 0.1, Y))
    share = np.maximum(share, box)
    lw = 1 / (dd ** 4 + 1e-4); lw /= lw.sum(1, keepdims=True)
    cols = [ix[b] for b in chain]
    W *= (1 - share[:, None]); W[:, cols] += lw * share[:, None]; shares[leg] = share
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
for _ in range(globals().get('SMOOTH', 2)):
    S_ = np.zeros_like(W); cn = np.zeros(n, np.float32)
    np.add.at(S_, E[:, 0], W[E[:, 1]]); np.add.at(S_, E[:, 1], W[E[:, 0]]); np.add.at(cn, E[:, 0], 1); np.add.at(cn, E[:, 1], 1)
    k = cn > 0; W[k] = 0.5 * W[k] + 0.5 * S_[k] / cn[k, None]
acc = np.zeros_like(W); cnt = np.zeros(n, np.float32); np.add.at(acc, rep, W); np.add.at(cnt, rep, 1); W = acc[rep] / cnt[rep, None]
# legs never pull on the arms or head, and the other way round
for chain, sel in ((['nThigh', 'nShin', 'nMeta', 'nToe', 'fThigh', 'fShin', 'fMeta', 'fToe'], X > 7.1),
                   (['nArm', 'nFore', 'nHand', 'fArm', 'fFore', 'fHand'], X < 6.8), (['jaw'], X < 7.9)):
    for b in chain: W[sel, ix[b]] = 0
# any point the cut-offs left with no weight at all goes with its stretch of spine (a point with no weight stays put
# when the body moves and floats in the air)
_z = W.sum(1) < 1e-6
if _z.any():
    for i_, b_ in enumerate(ORDER_X):
        lo_ = t_[i_ - 1] if i_ > 0 else np.ones(n); hi_ = t_[i_] if i_ < len(t_) else np.zeros(n)
        W[_z, ix[b_]] = (lo_ * (1 - hi_))[_z]
s = W.sum(1, keepdims=True); s[s == 0] = 1; W /= s; W[W < 0.01] = 0; s = W.sum(1, keepdims=True); s[s == 0] = 1; W /= s
for nm in names:
    g = low.vertex_groups.new(name=nm); gi = ix[nm]
    idx = np.nonzero(W[:, gi])[0]; q = np.round(W[idx, gi] * 100) / 100
    for val in np.unique(q): g.add(idx[q == val].tolist(), float(val), 'REPLACE')
result = {'unweighted_fixed': int(_z.sum()), 'palate': int(palate.sum()), 'verts': n, 'seam_pairs': int((rep != np.arange(n)).sum()), 'jaw': int((jaw > 0.5).sum()), 'parts': {k: int((v > 0.5).sum()) for k, v in shares.items()}}
