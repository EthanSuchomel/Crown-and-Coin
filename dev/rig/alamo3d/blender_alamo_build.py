# Runs inside Blender. Builds the Alamosaurus rig from Ethan's Hi3D model (scene Alamo3D, mesh AlamoMesh, already
# side-on: head +X, near side -Y, feet on the ground, 9 m long including the tail). Bones were placed 1:1 from gridded
# renders of the model's near half, far half and top view.
#  - AlamoLow: a decimated copy with an unlit texture material (the baked scaly skin) and a flat inner shell (Core)
#  - AlamoRig: spine (root, chest, neck, neck2, neck3, head), tail1-4, and three bones per leg
#  - weights are built from the shape: the body, tail and neck follow the spine by their distance ALONG a centre line
#    that runs tail -> hips -> shoulders -> up the neck -> head (the neck rises almost straight up, so position along
#    x alone would mix its bones); each leg follows its own bones inside its thigh/upper-arm ellipse, tubes round its
#    bones and a box round its lower leg; the model's cut seams are welded so both copies of a seam point move together.
import bpy, numpy as np, math
from mathutils import kdtree
sc = bpy.data.scenes['Alamo3D']; bpy.context.window.scene = sc
src = sc.objects['AlamoMesh']
BONES = {   # name: (head, tail, parent) -- placed 1:1 from the straightened model: gridded 200 px/m near/far/top renders and
            # slices of the mesh (leg centres at z 0.05-1.45, the neck's middle at each height, the tail's at each x)
    'root': ((4.7, 0, 2.2), (5.9, 0, 2.2), None),
    'chest': ((5.9, 0, 2.2), (6.9, 0, 2.5), 'root'),
    'neck': ((6.9, 0, 2.5), (7.45, 0, 3.6), 'chest'),
    'neck2': ((7.45, 0, 3.6), (7.78, 0, 4.8), 'neck'),
    'neck3': ((7.78, 0, 4.8), (8.0, 0, 5.65), 'neck2'),
    'head': ((8.0, 0, 5.65), (9.0, 0, 5.95), 'neck3'),
    'jaw': ((8.52, 0, 5.73), (8.95, 0, 5.66), 'head'),   # hinge at the back of the mouth (600 px/m head render)
    'tail1': ((3.8, 0, 2.05), (2.6, 0, 1.8), 'root'),
    'tail2': ((2.6, 0, 1.8), (1.4, 0, 1.95), 'tail1'),
    'tail3': ((1.4, 0, 1.95), (0.3, 0, 2.15), 'tail2'),
    'tail4': ((0.3, 0, 2.15), (-0.65, 0, 2.26), 'tail3'),
    'nThigh': ((4.65, -0.55, 2.3), (4.6, -0.82, 1.1), 'root'),
    'nShin': ((4.6, -0.82, 1.1), (4.17, -0.85, 0.5), 'nThigh'),
    'nFoot': ((4.17, -0.85, 0.5), (4.5, -0.95, 0.05), 'nShin'),
    'fThigh': ((4.75, 0.55, 2.3), (4.72, 0.82, 1.1), 'root'),
    'fShin': ((4.72, 0.82, 1.1), (4.5, 0.86, 0.5), 'fThigh'),
    'fFoot': ((4.5, 0.86, 0.5), (4.95, 0.95, 0.05), 'fShin'),
    'nUp': ((6.55, -0.5, 2.3), (6.45, -0.7, 1.3), 'chest'),
    'nFore': ((6.45, -0.7, 1.3), (6.4, -0.75, 0.45), 'nUp'),
    'nPaw': ((6.4, -0.75, 0.45), (6.75, -0.82, 0.05), 'nFore'),
    'fUp': ((6.55, 0.5, 2.3), (6.5, 0.65, 1.3), 'chest'),
    'fFore': ((6.5, 0.65, 1.3), (6.62, 0.72, 0.45), 'fUp'),
    'fPaw': ((6.62, 0.72, 0.45), (7.1, 0.75, 0.05), 'fFore'),
}
BONES.update(globals().get('BONE_EDIT', {}))
for nm in ('AlamoLow', 'AlamoRig'):
    o = sc.objects.get(nm)
    if o: bpy.data.objects.remove(o)
low = src.copy(); low.data = src.data.copy(); low.name = 'AlamoLow'; sc.collection.objects.link(low)
for m in list(low.modifiers): low.modifiers.remove(m)
for g in list(low.vertex_groups): low.vertex_groups.remove(g)
low.hide_viewport = False; low.hide_render = False
dec = low.modifiers.new('Dec', 'DECIMATE'); dec.ratio = globals().get('DEC', 0.065)   # 1M verts -> about 65k
bpy.context.view_layer.update()
dg = bpy.context.evaluated_depsgraph_get(); ev = low.evaluated_get(dg)
me = bpy.data.meshes.new_from_object(ev); old = low.data; low.modifiers.clear(); low.data = me; bpy.data.meshes.remove(old)
src.hide_render = True; src.hide_viewport = True
inner = bpy.data.materials.get('alamo_inner') or bpy.data.materials.new('alamo_inner')
inner.use_nodes = True; nt = inner.node_tree; nt.nodes.clear()
o_ = nt.nodes.new('ShaderNodeOutputMaterial'); e_ = nt.nodes.new('ShaderNodeEmission'); e_.inputs['Color'].default_value = (0.40, 0.22, 0.10, 1)   # brown like the skin: gaps at seams don't show
nt.links.new(e_.outputs[0], o_.inputs['Surface'])
me.materials.clear(); me.materials.append(bpy.data.materials['alamo_unlit']); me.materials.append(inner)
ad = bpy.data.armatures.new('AlamoRig'); arm = bpy.data.objects.new('AlamoRig', ad); sc.collection.objects.link(arm)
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
core = low.modifiers.new('Core', 'SOLIDIFY'); core.thickness, core.offset, core.use_rim, core.material_offset = 0.05, -1, False, globals().get('CORE_MAT', 0)
# (CORE_MAT 0: the inner shell wears the skin texture, so a gap in the model shows skin; the plain brown shell showed
# as a flat plate through the gap under the jaw)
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
# ---- spine: distance along the centre line (side plane) ----
SPINE = ['tail4', 'tail3', 'tail2', 'tail1', 'root', 'chest', 'neck', 'neck2', 'neck3', 'head']   # tail tip -> head
PATH = np.array([BONES['tail4'][1][::2]] + [BONES[b][0][::2] for b in SPINE] + [BONES['head'][1][::2]], float)[:, [0, 1]]
PATH = np.array([(p[0], p[1]) for p in PATH])
seg = PATH[1:] - PATH[:-1]; segL = np.linalg.norm(seg, axis=1); segT = seg / segL[:, None]; S0 = np.concatenate([[0], np.cumsum(segL)])
Pxz = co[:, [0, 2]]; bd = np.full(n, np.inf); s_along = np.zeros(n)
for k in range(len(seg)):
    v = Pxz - PATH[k]; t = np.clip(v @ segT[k], 0, segL[k]); q = PATH[k] + t[:, None] * segT[k]; d2 = ((Pxz - q) ** 2).sum(1)
    m = d2 < bd; bd[m] = d2[m]; s_along[m] = S0[k] + t[m]
# bone k covers path segment k+1 (segment 0 runs from the tail tip to tail4's head); blends at each joint
# path nodes: 0 tail tip, 1-4 the heads of tail4..tail1, 5 root's head (hips), 6 chest's head, 7-10 the heads of
# neck, neck2, neck3, head, 11 the snout. Each bone owns its stretch of the path (root owns 4-6: the hips from the
# tail's base to the shoulders); blends of BLEND m at each joint
BOUNDS = [1, 2, 3, 4, 6, 7, 8, 9, 10]
BWS = globals().get('BLENDS', [0.35, 0.4, 0.4, 0.4, 0.4, 0.35, 0.3, 0.3, 0.2])
def spine_w(sv):
    out = np.zeros((len(sv), len(SPINE)))
    tt = [ss(S0[b] - w, S0[b] + w, sv) for b, w in zip(BOUNDS, BWS)]
    for k in range(len(SPINE)):
        lo = tt[k - 1] if k > 0 else np.ones(len(sv)); hi = tt[k] if k < len(tt) else np.zeros(len(sv))
        out[:, k] = lo * (1 - hi)
    return out
SW = spine_w(s_along)
for k, b in enumerate(SPINE): W[:, ix[b]] = SW[:, k]
# the lower jaw: the head below the mouth line, in front of the hinge (measured from a 600 px/m render of the head)
MOUTH = globals().get('MOUTH', [(8.5, 5.745), (8.7, 5.735), (8.9, 5.715), (9.1, 5.70)])
mz = np.interp(X, [q[0] for q in MOUTH], [q[1] for q in MOUTH])
JX0, JX1 = globals().get('JAW_X', (8.47, 8.6)); jaw = ss(JX0, JX1, X) * (1 - ss(mz - 0.012, mz + 0.012, Z)) * (Z > globals().get('JAW_ZMIN', 5.5))
W *= (1 - jaw[:, None]); W[:, ix['jaw']] += jaw
# the front legs' upper-arm ellipse and how high their lower box reaches (moved by the reshape: the front legs are longer)
FC = tuple(globals().get('FRONT_C', (6.55, 1.85))); FR = tuple(globals().get('FRONT_R', (0.52, 0.58))); FZ = globals().get('FRONT_BOXZ', 0.95)
SPEC = {   # bones, side gate, thigh/upper-arm ellipse centre (x,z) and radii, tube radius, lower box (x0,x1,y0,y1,ztop), rim
    # side gates: at the body each leg takes only its own side (|y| > 0.35-0.55); below the belly (z < 1.0) it takes
    # everything on its side of the middle. Lower boxes reach z 1.0 (the belly is at z ~1.15-1.25).
    'nearHind': (['nThigh', 'nShin', 'nFoot'], (1 - ss(-0.55, -0.35, Y)) * ss(0.95, 1.2, Z) + (1 - ss(-0.06, 0.0, Y)) * (1 - ss(0.95, 1.2, Z)), (4.65, 1.85), (0.6, 0.62), 0.38, (3.6, 5.2, -1.7, -0.4, 0.95), 0.55),
    'farHind': (['fThigh', 'fShin', 'fFoot'], ss(0.35, 0.55, Y) * ss(0.95, 1.2, Z) + ss(0.0, 0.06, Y) * (1 - ss(0.95, 1.2, Z)), (4.75, 1.85), (0.6, 0.62), 0.38, (3.9, 5.4, 0.4, 1.7, 0.95), 0.55),
    'nearFront': (['nUp', 'nFore', 'nPaw'], (1 - ss(-0.5, -0.3, Y)) * ss(FZ, FZ + 0.25, Z) + (1 - ss(-0.06, 0.0, Y)) * (1 - ss(FZ, FZ + 0.25, Z)), FC, FR, 0.36, (5.85, 7.25, -1.6, -0.35, FZ), 0.55),
    'farFront': (['fUp', 'fFore', 'fPaw'], ss(0.3, 0.5, Y) * ss(FZ, FZ + 0.25, Z) + ss(0.0, 0.06, Y) * (1 - ss(FZ, FZ + 0.25, Z)), FC, FR, 0.36, (6.0, 7.5, 0.35, 1.6, FZ), 0.55),
}
SPEC.update(globals().get('SPEC_EDIT', {}))
FRONT_FADE = globals().get('FRONT_FADE', {'nearHind': 1.6, 'farHind': 1.6, 'nearFront': 1.3, 'farFront': 1.3})
THIGH_TUBE_Z = globals().get('THIGH_TUBE_Z', {'nearHind': (1.5, 1.8), 'farHind': (1.5, 1.8), 'nearFront': (FZ + 0.55, FZ + 0.85), 'farFront': (FZ + 0.55, FZ + 0.85)})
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
# hind legs never pull on the front legs, neck or tail, and the other way round
for chain, sel in ((['nThigh', 'nShin', 'nFoot', 'fThigh', 'fShin', 'fFoot'], (X > 5.7) | (X < 3.5)),
                   (['nUp', 'nFore', 'nPaw', 'fUp', 'fFore', 'fPaw'], (X < 5.6) | (Z > globals().get('FRONT_ZCUT', 2.9))), (['jaw'], X < globals().get('JAW_CUT', 8.4))):
    for b in chain: W[sel, ix[b]] = 0
# any point the cut-offs left with no weight at all goes with its stretch of spine (a point with no weight stays put
# when the body moves and floats in the air)
_z = W.sum(1) < 1e-6
if _z.any():
    for k, b in enumerate(SPINE): W[_z, ix[b]] = SW[_z, k]
s = W.sum(1, keepdims=True); s[s == 0] = 1; W /= s; W[W < 0.01] = 0; s = W.sum(1, keepdims=True); s[s == 0] = 1; W /= s
for nm in names:
    g = low.vertex_groups.new(name=nm); gi = ix[nm]
    idx = np.nonzero(W[:, gi])[0]; q = np.round(W[idx, gi] * 100) / 100
    for val in np.unique(q): g.add(idx[q == val].tolist(), float(val), 'REPLACE')
result = {'jaw': int((jaw > 0.5).sum()), 'unweighted_fixed': int(_z.sum()), 'verts': n, 'seam_pairs': int((rep != np.arange(n)).sum()), 'path_len': round(float(S0[-1]), 2), 'parts': {k: int((v > 0.5).sum()) for k, v in shares.items()}}
