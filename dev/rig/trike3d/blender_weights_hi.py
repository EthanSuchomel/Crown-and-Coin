# Runs inside Blender on the Hi3D scene after automatic weights. Cleans the skin weights of Ethan's Hi3D model:
#  1. leg bones fade out above their own hip/shoulder (the flank stays with the body instead of swinging with a leg)
#  2. a few rounds of smoothing over the mesh edges
#  3. the model is made of parts cut along flat planes, so the same point exists twice along every cut; both copies
#     get the same weights so the cuts never open when it moves (these were the tears and holes in the first walk)
# A thin inner shell (Solidify, 'Core') hides any small gap left between parts.
import bpy, numpy as np
from mathutils import kdtree
sc = bpy.data.scenes[globals().get('SCENE', 'Hi3D')]
ob = sc.objects[globals().get('MESH', 'TrikeLow')]; arm = sc.objects[globals().get('ARM', 'HiRig')]
me = ob.data; mw = ob.matrix_world; n = len(me.vertices)
names = [g.name for g in ob.vertex_groups]; ix = {k: i for i, k in enumerate(names)}
W = np.zeros((n, len(names)), np.float32)
for v in me.vertices:
    for ge in v.groups: W[v.index, ge.group] = ge.weight
co = np.array([tuple(mw @ v.co) for v in me.vertices])
LEGS = {'nF': ['nUp', 'nFore', 'nPaw'], 'fF': ['fUp', 'fFore', 'fPaw'], 'nH': ['nThigh', 'nShin', 'nFoot'], 'fH': ['fThigh', 'fShin', 'fFoot']}
SPINE = [ix['root'], ix['chest'], ix['tail1']]
for ch in LEGS.values():
    hz = (arm.matrix_world @ arm.data.bones[ch[0]].head_local).z
    m = np.clip(((hz + 0.2) - co[:, 2]) / 0.55, 0, 1); m = m * m * (3 - 2 * m)
    cols = [ix[b] for b in ch]
    removed = (W[:, cols] * (1 - m[:, None])).sum(1); W[:, cols] *= m[:, None]
    ssum = W[:, SPINE].sum(1); has = ssum > 1e-4
    for c in SPINE: W[has, c] += removed[has] * W[has, c] / ssum[has]
    no = ~has & (removed > 0); tgt = np.where(co[:, 0] > 4.6, ix['chest'], ix['root'])
    W[np.nonzero(no)[0], tgt[no]] += removed[no]
kd = kdtree.KDTree(n)
for i in range(n): kd.insert(co[i], i)
kd.balance()
rep = np.arange(n)
for i in range(n):
    if rep[i] != i: continue
    for (_, j, _) in kd.find_range(co[i], 0.0008):
        if j > i and rep[j] == j: rep[j] = i
e = np.zeros(len(me.edges) * 2, np.int64); me.edges.foreach_get('vertices', e); e = e.reshape(-1, 2)
E = np.vstack([e, np.array([[i, rep[i]] for i in range(n) if rep[i] != i]).reshape(-1, 2)])
for _ in range(3):
    S = np.zeros_like(W); c = np.zeros(n, np.float32)
    np.add.at(S, E[:, 0], W[E[:, 1]]); np.add.at(S, E[:, 1], W[E[:, 0]]); np.add.at(c, E[:, 0], 1); np.add.at(c, E[:, 1], 1)
    k = c > 0; W[k] = 0.5 * W[k] + 0.5 * S[k] / c[k, None]
acc = np.zeros_like(W); cnt = np.zeros(n, np.float32); np.add.at(acc, rep, W); np.add.at(cnt, rep, 1); W = acc[rep] / cnt[rep, None]
s = W.sum(1, keepdims=True); s[s == 0] = 1; W /= s; W[W < 0.01] = 0; s = W.sum(1, keepdims=True); s[s == 0] = 1; W /= s
for g in ob.vertex_groups: g.remove(list(range(n)))
for gi, g in enumerate(ob.vertex_groups):
    idx = np.nonzero(W[:, gi])[0]; q = np.round(W[idx, gi] * 100) / 100
    for val in np.unique(q): g.add(idx[q == val].tolist(), float(val), 'REPLACE')
core = ob.modifiers.get('Core') or ob.modifiers.new('Core', 'SOLIDIFY')
core.thickness, core.offset, core.use_rim = 0.06, -1, False
result = {'verts': n, 'seam_pairs': int((rep != np.arange(n)).sum())}
