# Runs inside Blender (scene Hi3D) after the near hind leg bones were placed 1:1 from the model's side view.
# Rebuilds the near hind leg's skin weights from the leg's own shape, so the whole thigh swings with the leg:
#  - the thigh is the big round muscle around the hip; inside it the skin follows the thigh bone fully,
#    fading into the body at its rim
#  - the shin and foot follow their bones within a tube around each bone
# The far hind thigh gets the same treatment (mostly hidden behind the body). Then smoothing and the seam weld
# (both copies of each seam point get the same weights).
import bpy, numpy as np
from mathutils import kdtree
sc = bpy.data.scenes['Hi3D']; ob = sc.objects['TrikeLow']; arm = sc.objects['HiRig']
me = ob.data; mw = ob.matrix_world; n = len(me.vertices)
names = [g.name for g in ob.vertex_groups]; ix = {k: i for i, k in enumerate(names)}
W = np.zeros((n, len(names)), np.float32)
for v in me.vertices:
    for ge in v.groups: W[v.index, ge.group] = ge.weight
co = np.array([tuple(mw @ v.co) for v in me.vertices])
def ss(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def seg(bn):
    b = arm.data.bones[bn]; return np.array(arm.matrix_world @ b.head_local), np.array(arm.matrix_world @ b.tail_local)
def dist(p, a, b):
    ab = b - a; t = np.clip(((p - a) @ ab) / (ab @ ab), 0, 1); return np.linalg.norm(p - (a + t[:, None] * ab), axis=1)
X, Y, Z = co[:, 0], co[:, 1], co[:, 2]
def rebuild(chain, side, thigh_c, thigh_r, tube, low, rim=0.6):
    segs = [seg(b) for b in chain]; d = np.stack([dist(co, *s) for s in segs], 1)
    e = np.sqrt(((X - thigh_c[0]) / thigh_r[0]) ** 2 + ((Z - thigh_c[1]) / thigh_r[1]) ** 2)
    # the thigh's rim blends into the body over a wide band, so the skin stretches instead of opening a gap
    # where the model has no surface under the thigh
    share = np.maximum(1 - ss(rim, 1.05, e), np.maximum(1 - ss(tube, tube + 0.15, d[:, 1]), 1 - ss(tube + 0.05, tube + 0.2, d[:, 2])))
    share *= side
    # everything of the lower leg and foot (heel, toes, claws) belongs to the leg, whatever its distance to a bone
    x0, x1, y0, y1, ztop = low
    box = (1 - ss(ztop, ztop + 0.25, Z)) * ss(x0 - 0.15, x0, X) * (1 - ss(x1, x1 + 0.15, X)) * ss(y0 - 0.1, y0, Y) * (1 - ss(y1, y1 + 0.1, Y))
    share = np.maximum(share, box)
    sw = 1 / (d ** 4 + 1e-4); sw /= sw.sum(1, keepdims=True)
    cols = [ix[b] for b in chain]
    others = W.copy(); others[:, cols] = 0
    osum = others.sum(1, keepdims=True); others[osum[:, 0] == 0, ix['root']] = 1; osum = others.sum(1, keepdims=True)
    others /= osum
    newW = others * (1 - share[:, None]); newW[:, cols] += sw * share[:, None]
    return newW, share
# each leg: bones, side gate, thigh/upper-arm ellipse (centre x,z; radii), tube radius, lower-leg box, rim
# (rim: inside this fraction of the ellipse the skin follows the leg fully; outside it blends into the body)
LEGS = globals().get('LEGS_TO_BUILD', ['nearHind', 'farHind'])
RIM = globals().get('RIM', {})
SPEC = {
    'nearHind': (['nThigh', 'nShin', 'nFoot'], 1 - ss(-0.9, -0.6, Y), (3.75, 2.4), (1.0, 1.1), 0.45, (3.1, 4.85, -2.4, -0.6, 1.25), 0.3),
    'farHind': (['fThigh', 'fShin', 'fFoot'], ss(-0.85, -0.65, Y) * (1 - ss(0.55, 0.8, Y)), (2.55, 2.15), (0.75, 0.65), 0.4, (0.9, 3.2, -0.85, 0.85, 1.25), 0.6),
    'nearFront': (['nUp', 'nFore', 'nPaw'], 1 - ss(-0.6, -0.3, Y), (5.6, 2.0), (0.95, 0.9), 0.4, (5.15, 7.5, -2.2, -0.4, 1.2), 0.25),
    'farFront': (['fUp', 'fFore', 'fPaw'], ss(0.45, 0.75, Y), (5.9, 2.0), (0.95, 0.9), 0.4, (5.3, 7.7, 0.4, 2.3, 1.2), 0.25),
}
shares = {}
# front legs: the back edge of the upper arm stays partly with the chest, so when the arm swings forward the skin
# stretches across the armpit instead of opening onto the unpainted inside of the model
BACK_FADE = {'nearFront': (4.95, 5.45), 'farFront': (5.2, 5.7)}
for leg in LEGS:
    chain, side, c, r, tube, low, rim = SPEC[leg]
    if leg in BACK_FADE:
        x0, x1 = BACK_FADE[leg]
        side = side * np.where(Z > 1.3, ss(x0, x1, X), 1.0)
    W, shares[leg] = rebuild(chain, side, c, r, tube, low, rim=RIM.get(leg, rim))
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
for _ in range(2):
    S = np.zeros_like(W); c = np.zeros(n, np.float32)
    np.add.at(S, E[:, 0], W[E[:, 1]]); np.add.at(S, E[:, 1], W[E[:, 0]]); np.add.at(c, E[:, 0], 1); np.add.at(c, E[:, 1], 1)
    k = c > 0; W[k] = 0.5 * W[k] + 0.5 * S[k] / c[k, None]
acc = np.zeros_like(W); cnt = np.zeros(n, np.float32); np.add.at(acc, rep, W); np.add.at(cnt, rep, 1); W = acc[rep] / cnt[rep, None]
# hind legs never pull on the front legs (a stray bit of hind weight made a nub on the near front elbow)
for chain, xmax in ((['nThigh', 'nShin', 'nFoot'], 4.95), (['fThigh', 'fShin', 'fFoot'], 3.7)):
    far_fwd = X > xmax
    for b in chain: W[far_fwd, ix[b]] = 0
for chain, xmin in ((['nUp', 'nFore', 'nPaw'], 5.0), (['fUp', 'fFore', 'fPaw'], 5.0)):   # and the front legs never pull on the hind ones
    for b in chain: W[X < xmin, ix[b]] = 0
# the lower front legs (below the chest) belong to the leg only: any body weight left there makes the front of the
# forearm lag behind and tear open when the leg swings forward
for chain, sel in ((['nUp', 'nFore', 'nPaw'], (Y < -0.8) & (X > 5.0) & (X < 6.8) & (Z < 1.95)),
                   (['fUp', 'fFore', 'fPaw'], (Y > 0.8) & (X > 5.2) & (X < 7.0) & (Z < 1.95))):
    cols = [ix[b] for b in chain]
    segs = [seg(b) for b in chain]; dd = np.stack([dist(co[sel], *s_) for s_ in segs], 1)
    sw = 1 / (dd ** 2 + 1e-3); sw /= sw.sum(1, keepdims=True)
    W[sel] = 0; W[np.ix_(np.nonzero(sel)[0], cols)] = sw
s = W.sum(1, keepdims=True); s[s == 0] = 1; W /= s; W[W < 0.01] = 0; s = W.sum(1, keepdims=True); s[s == 0] = 1; W /= s
for g in ob.vertex_groups: g.remove(list(range(n)))
for gi, g in enumerate(ob.vertex_groups):
    idx = np.nonzero(W[:, gi])[0]; q = np.round(W[idx, gi] * 100) / 100
    for val in np.unique(q): g.add(idx[q == val].tolist(), float(val), 'REPLACE')
result = {leg: int((sh > 0.5).sum()) for leg, sh in shares.items()}
