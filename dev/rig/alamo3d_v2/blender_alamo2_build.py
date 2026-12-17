# v2 (2026-12-17): the GPT Image 2.6 redraw -> Hi3D model, slimmed and lined-up legs. Copied from the v1 build with
# new bone positions and leg regions measured on this model.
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
BONES = {   # name: (head, tail, parent) -- placed 1:1 on the v2 model (alamo2_aligned.glb) from slices of the mesh:
            # the midline strip's top and bottom along the body and tail (centre line), the neck's middle at each
            # height, and each leg's centre at each height (legs are straight pillars; ankles where the foot flares, z 0.3)
    'root': ((5.12, 0, 1.66), (5.95, 0, 1.8), None),
    'chest': ((5.95, 0, 1.8), (6.95, 0, 2.4), 'root'),
    'neck': ((6.95, 0, 2.4), (7.35, 0, 3.25), 'chest'),
    'neck2': ((7.35, 0, 3.25), (7.68, 0, 4.0), 'neck'),
    'neck3': ((7.68, 0, 4.0), (8.18, 0, 4.92), 'neck2'),
    'head': ((8.18, 0, 4.92), (9.0, 0, 5.1), 'neck3'),
    'jaw': ((8.6, 0, 5.0), (8.95, 0, 5.0), 'head'),      # unused: the v2 model's mouth is closed (no jaw weights)
    'tail1': ((4.3, 0, 1.42), (3.0, 0, 1.39), 'root'),
    'tail2': ((3.0, 0, 1.39), (1.9, 0, 1.66), 'tail1'),
    'tail3': ((1.9, 0, 1.66), (0.9, 0, 1.64), 'tail2'),
    'tail4': ((0.9, 0, 1.64), (0.0, 0, 1.2), 'tail3'),
    'nThigh': ((5.12, -0.5, 1.7), (5.13, -0.57, 0.85), 'root'),
    'nShin': ((5.13, -0.57, 0.85), (5.1, -0.64, 0.3), 'nThigh'),
    'nFoot': ((5.1, -0.64, 0.3), (5.42, -0.69, 0.04), 'nShin'),
    'fThigh': ((5.12, 0.5, 1.7), (5.14, 0.57, 0.85), 'root'),
    'fShin': ((5.14, 0.57, 0.85), (5.1, 0.64, 0.3), 'fThigh'),
    'fFoot': ((5.1, 0.64, 0.3), (5.42, 0.69, 0.04), 'fShin'),
    'nUp': ((6.76, -0.4, 1.95), (6.73, -0.43, 0.9), 'chest'),
    'nFore': ((6.73, -0.43, 0.9), (6.76, -0.46, 0.3), 'nUp'),
    'nPaw': ((6.76, -0.46, 0.3), (7.05, -0.47, 0.04), 'nFore'),
    'fUp': ((6.76, 0.42, 1.95), (6.76, 0.476, 0.9), 'chest'),
    'fFore': ((6.76, 0.476, 0.9), (6.75, 0.49, 0.3), 'fUp'),
    'fPaw': ((6.75, 0.49, 0.3), (7.03, 0.5, 0.04), 'fFore'),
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
JX0, JX1 = globals().get('JAW_X', (98.0, 99.0)); jaw = ss(JX0, JX1, X) * (1 - ss(mz - 0.012, mz + 0.012, Z)) * (Z > globals().get('JAW_ZMIN', 5.5))
W *= (1 - jaw[:, None]); W[:, ix['jaw']] += jaw
# the front legs' upper-arm ellipse and how high their lower box reaches (moved by the reshape: the front legs are longer)
FC = tuple(globals().get('FRONT_C', (6.76, 1.55))); FR = tuple(globals().get('FRONT_R', (0.5, 0.6))); FZ = globals().get('FRONT_BOXZ', 0.85)
HC = tuple(globals().get('HIND_C', (5.12, 1.4))); HR = tuple(globals().get('HIND_R', (0.55, 0.6))); HZ = globals().get('HIND_BOXZ', 0.85)
SPEC = {   # bones, side gate, thigh/upper-arm ellipse centre (x,z) and radii, tube radius, lower box (x0,x1,y0,y1,ztop), rim
    # v2 model: belly at z 0.95-1.05 over the legs, legs 0.37-0.6 m across, leg centres |y| 0.45-0.69
    'nearHind': (['nThigh', 'nShin', 'nFoot'], (1 - ss(-0.45, -0.3, Y)) * ss(HZ, HZ + 0.25, Z) + (1 - ss(-0.06, 0.0, Y)) * (1 - ss(HZ, HZ + 0.25, Z)), HC, HR, 0.3, (4.7, 5.6, -1.1, -0.2, HZ), 0.55),
    'farHind': (['fThigh', 'fShin', 'fFoot'], ss(0.3, 0.45, Y) * ss(HZ, HZ + 0.25, Z) + ss(0.0, 0.06, Y) * (1 - ss(HZ, HZ + 0.25, Z)), HC, HR, 0.3, (4.7, 5.6, 0.2, 1.1, HZ), 0.55),
    'nearFront': (['nUp', 'nFore', 'nPaw'], (1 - ss(-0.4, -0.25, Y)) * ss(FZ, FZ + 0.25, Z) + (1 - ss(-0.06, 0.0, Y)) * (1 - ss(FZ, FZ + 0.25, Z)), FC, FR, 0.28, (6.4, 7.25, -0.9, -0.15, FZ), globals().get('FRONT_RIM', 0.55)),
    'farFront': (['fUp', 'fFore', 'fPaw'], ss(0.25, 0.4, Y) * ss(FZ, FZ + 0.25, Z) + ss(0.0, 0.06, Y) * (1 - ss(FZ, FZ + 0.25, Z)), FC, FR, 0.28, (6.4, 7.25, 0.15, 0.9, FZ), globals().get('FRONT_RIM', 0.55)),
}
SPEC.update(globals().get('SPEC_EDIT', {}))
# behind the upper arm the belly skin also blends in over a longer stretch: with a short blend it tore into a
# wedge under the chest when the front foot lifted for the stomp (v2)
BACK_FADE = globals().get('BACK_FADE', {'nearFront': 1.6, 'farFront': 1.6})
FRONT_FADE = globals().get('FRONT_FADE', {'nearHind': 1.6, 'farHind': 1.6, 'nearFront': 1.3, 'farFront': 1.3})
THIGH_TUBE_Z = globals().get('THIGH_TUBE_Z', {'nearHind': (1.1, 1.35), 'farHind': (1.1, 1.35), 'nearFront': (FZ + 0.55, FZ + 0.85), 'farFront': (FZ + 0.55, FZ + 0.85)})
shares = {}
for leg, (chain, side, c, r, tube, box_, rim) in SPEC.items():
    dd = np.stack([dist(co, *BONES[b][:2]) for b in chain], 1)
    e = np.sqrt(((X - c[0]) / r[0]) ** 2 + ((Z - c[1]) / r[1]) ** 2)
    # in front of the thigh the blend into the body is longer (FRONT_FADE): with a short blend the thigh's front edge
    # slid under the belly skin when the leg swung forward and showed as a cut through the thigh (Ethan 2026-12-16)
    fo = np.where(X > c[0], FRONT_FADE.get(leg, 1.05), BACK_FADE.get(leg, 1.05))
    share = 1 - np.clip((e - rim) / (fo - rim), 0, 1) ** 2 * (3 - 2 * np.clip((e - rim) / (fo - rim), 0, 1))
    for k in range(1, len(chain)):
        share = np.maximum(share, 1 - ss(tube, tube + 0.15, dd[:, k]))
    # the lower thigh down to the knee is solidly leg too (below the hip blend), so the knee doesn't leave skin behind
    TZ = THIGH_TUBE_Z.get(leg)
    if TZ: share = np.maximum(share, (1 - ss(tube, tube + 0.15, dd[:, 0])) * (1 - ss(TZ[0], TZ[1], Z)))
    share = share * side
    x0, x1, y0, y1, ztop = box_
    box = (1 - ss(ztop, ztop + 0.25, Z)) * ss(x0 - 0.15, x0, X) * (1 - ss(x1, x1 + 0.15, X)) * ss(y0 - 0.1, y0, Y) * (1 - ss(y1, y1 + 0.1, Y))
    share = np.maximum(share, box)
    # v2: each point of a leg follows its NEAREST bone, with only a short blend (LEG_TAU m) at the knee and ankle, so the
    # pillar legs move as solid pieces. The old inverse-distance blend spread each joint's bend along the whole leg
    # and the legs wobbled like jelly (Ethan 2026-12-17)
    TAU = globals().get('LEG_TAU', None)
    if TAU:
        lw = np.exp(-(dd - dd.min(1, keepdims=True)) / TAU); lw /= lw.sum(1, keepdims=True)
    else:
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
# v2: smoothing passes skip the legs below the body, so the knee and ankle keep a sharp bend (LEG_SMOOTH_ZMAX)
_keep = None
if globals().get('LEG_SMOOTH_ZMAX'):
    _legcols = [ix[b] for b in ('nThigh', 'nShin', 'nFoot', 'fThigh', 'fShin', 'fFoot', 'nUp', 'nFore', 'nPaw', 'fUp', 'fFore', 'fPaw')]
    _keep = (Z < LEG_SMOOTH_ZMAX) & (W[:, _legcols].sum(1) > 0.99); _W0 = W.copy()
for _ in range(globals().get('SMOOTH', 2)):
    S_ = np.zeros_like(W); cn = np.zeros(n, np.float32)
    np.add.at(S_, E[:, 0], W[E[:, 1]]); np.add.at(S_, E[:, 1], W[E[:, 0]]); np.add.at(cn, E[:, 0], 1); np.add.at(cn, E[:, 1], 1)
    k = cn > 0; W[k] = 0.5 * W[k] + 0.5 * S_[k] / cn[k, None]
if _keep is not None: W[_keep] = _W0[_keep]
acc = np.zeros_like(W); cnt = np.zeros(n, np.float32); np.add.at(acc, rep, W); np.add.at(cnt, rep, 1); W = acc[rep] / cnt[rep, None]
# hind legs never pull on the front legs, neck or tail, and the other way round
for chain, sel in ((['nThigh', 'nShin', 'nFoot', 'fThigh', 'fShin', 'fFoot'], (X > globals().get('HIND_XMAX', 6.05)) | (X < globals().get('HIND_XMIN', 4.25))),
                   (['nUp', 'nFore', 'nPaw', 'fUp', 'fFore', 'fPaw'], (X < globals().get('FRONT_XMIN', 6.0)) | (Z > globals().get('FRONT_ZCUT', 2.7))), (['jaw'], X < globals().get('JAW_CUT', 99.0))):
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
