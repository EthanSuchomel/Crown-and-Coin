# Runs inside Blender on scene Alamo3D (after blender_alamo_tail.py). Ethan (2026-12-16): "use the images online for the
# entire shape of the alamosaurus". Reference: the Wikipedia life restoration (Alamosaurus-sanjuanensis.jpg), its
# silhouette traced and measured against ours, both in units of hip height H (ground to the back above the hind legs;
# ours H = 3.15 m, hind legs at x 4.4). Rump and tail base already matched. What did not:
#   - the back: the reference rises steadily from the hips (1.0 H) to the shoulders (1.31 H); ours stayed level (0.98 H)
#   - the neck: the reference rises at about 50 deg and curves forward at the top, head top at 2.36 H, 1.15 H ahead of
#     the front legs; ours was steeper and shorter (head top 1.97 H, 0.57 H ahead)
#   - the tail: the reference's runs 2.25 H back from the hind legs and ends in a thin, slightly drooping whip; ours 1.6 H
# The model is warped along its spine's centre line: every body vertex keeps its place along the line (rescaled) and its
# distance across it, and is laid onto the reference-shaped line. The shoulders rise (the chest deepens: top +1.04 m,
# bottom +0.45 m); the front legs stretch by the chest's rise (their feet stay on the ground); the hind legs stay as they
# are. The same warp is applied to the bones, the mouth line and the leg shapes the build uses, so the rig fits.
import bpy, numpy as np, json
sc = bpy.data.scenes['Alamo3D']; ob = sc.objects['AlamoMesh']; me = ob.data
H = 3.15; HX = 4.4
def ss(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
# ---- the current centre line (measured from the mesh: the tail's middle at each x, the body's, the neck's at each z) ----
C = [(-0.65, 1.85), (-0.3, 1.85), (0.1, 1.855), (0.6, 1.86), (1.2, 1.865), (1.8, 1.86), (2.4, 1.855), (3.0, 1.86), (3.4, 1.885),
     (4.0, 2.08), (4.7, 2.2), (5.3, 2.2), (5.9, 2.2), (6.3, 2.17), (6.6, 2.2), (6.8, 2.45), (7.0, 2.65), (7.24, 3.2), (7.46, 3.6),
     (7.62, 4.0), (7.72, 4.4), (7.8, 4.8), (7.92, 5.2), (8.05, 5.55), (8.5, 5.8), (9.0, 5.95)]
C = np.array(C, float); NT_ = len(C)
# ---- the target line ----
LT, LB = globals().get('LIFT_TOP', 1.04), globals().get('LIFT_BOTTOM', 0.45)   # shoulder top / chest bottom rise (m)
LC = (LT + LB) / 2; SN = (LT - LB) / 2 / 1.05                                    # centre rise; chest deepening (half-depth 1.05 m)
ramp = lambda x: ss(4.6, 6.6, x)
# reference tail centre (x/H from the hind legs -> centre/H): level, then the thin whip droops
REF_TAIL = [(-0.5, 0.605), (-0.75, 0.57), (-1.0, 0.59), (-1.3, 0.62), (-1.6, 0.645), (-1.9, 0.63), (-2.1, 0.515), (-2.25, 0.405)]
TAIL_K = globals().get('TAIL_K', 2.25 / 1.6)
T = C.copy()
for i, (x, z) in enumerate(C):
    if x < 4.6:   # tail: stretched back from 0.2 H behind the hips, onto the reference's centre heights
        d = (HX - x) / H; dt = d * (1 + (TAIL_K - 1) * float(ss(0.2, 0.8, d)))
        zr = np.interp(-dt, [p[0] for p in REF_TAIL][::-1], [p[1] for p in REF_TAIL][::-1]) * H
        T[i] = (HX - dt * H, z + (zr - z) * float(ss(0.3, 0.6, d)))
    elif x <= 6.8:   # trunk: the front rises
        T[i] = (x, z + LC * float(ramp(x)))
# the neck and head: resampled along the reference's neck (its centre, 0.42 m in from the traced top line) at the same
# fractions of length as the current neck's nodes
k0 = int(np.nonzero(C[:, 0] >= 6.8)[0][0])
REF_NECK = np.array([(6.8, 2.45 + LC), (7.0, 2.65 + LC), (7.43, 4.17), (8.0, 4.77), (8.59, 5.65), (9.19, 6.44), (9.79, 6.94)] , float)
# the head: its segments turned 4 deg down from the model's own (29 / 16.7 deg up), so the line of the closed mouth slopes
# down about 8 deg like the reference's head top
REF_HEAD = np.array([(9.79, 6.94), (10.21, 7.14), (10.72, 7.25)], float)
def resample(curve, fr):
    seg = np.linalg.norm(np.diff(curve, axis=0), axis=1); acc = np.concatenate([[0], np.cumsum(seg)]) / seg.sum()
    return np.stack([np.interp(fr, acc, curve[:, 0]), np.interp(fr, acc, curve[:, 1])], 1)
kh = int(np.nonzero(C[:, 0] >= 8.05)[0][0])   # the head starts at C[kh]
cn = C[k0:kh + 1]; cl = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(cn, axis=0), axis=1))]); T[k0:kh + 1] = resample(REF_NECK, cl / cl[-1])
ch = C[kh:]; hl = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(ch, axis=0), axis=1))]); T[kh:] = resample(REF_HEAD, hl / hl[-1])
# ---- the warp ----
segC = C[1:] - C[:-1]; LCs = np.linalg.norm(segC, axis=1); TC = segC / LCs[:, None]; NC = np.stack([-TC[:, 1], TC[:, 0]], 1)
segT = T[1:] - T[:-1]; LTs = np.linalg.norm(segT, axis=1); TT = segT / LTs[:, None]; NTs = np.stack([-TT[:, 1], TT[:, 0]], 1)
NODE_N = np.zeros((NT_, 2)); NODE_N[0] = NTs[0]; NODE_N[-1] = NTs[-1]
for i in range(1, NT_ - 1):
    v = NTs[i - 1] + NTs[i]; NODE_N[i] = v / np.linalg.norm(v)
S_NECK0 = float(np.sum(LCs[:k0])); S_NECK1 = float(np.sum(LCs[:k0 + 3]))   # the chest deepening fades out up the neck base
SC0 = np.concatenate([[0], np.cumsum(LCs)])
def path_map(P):   # P: (n,2) x,z -> mapped (n,2)
    best = np.full(len(P), np.inf); K = np.zeros(len(P), int); Tt = np.zeros(len(P)); Nn = np.zeros(len(P))
    for k in range(len(segC)):
        v = P - C[k]; t = np.clip(v @ TC[k], 0, LCs[k]); q = C[k] + t[:, None] * TC[k]; w = P - q; d2 = (w ** 2).sum(1)
        m = d2 < best; best[m] = d2[m]; K[m] = k; Tt[m] = t[m] / LCs[k]; Nn[m] = (w @ NC[k])[m]
    s = SC0[K] + Tt * LCs[K]
    xs = C[K, 0] + Tt * segC[K, 0]
    sn = 1 + SN * ramp(xs) * (1 - ss(S_NECK0, S_NECK1, s))
    base = T[K] + Tt[:, None] * segT[K]
    nrm = NODE_N[K] * (1 - Tt)[:, None] + NODE_N[K + 1] * Tt[:, None]; nrm /= np.linalg.norm(nrm, axis=1)[:, None]
    return base + (Nn * sn)[:, None] * nrm
def warp(co):
    X, Y, Z = co[:, 0], co[:, 1], co[:, 2]
    pm = path_map(co[:, [0, 2]])
    hind = ss(3.55, 3.75, X) * (1 - ss(5.35, 5.55, X)); front = ss(5.65, 5.85, X) * (1 - ss(7.35, 7.55, X))
    # the front legs, all the way up their outer side to the shoulder, move with the chest's own lift (centre rise and
    # deepening) and not with the centre line, which bends up into the neck right above them (that sheared the upper
    # leg forward into a fold). Below the chest (z < 1.15) the leg stretches, its foot staying on the ground.
    gate_y = ss(0.4, 0.55, np.abs(Y))
    lf_front = front * np.maximum(1 - ss(1.0, 1.28, Z), gate_y * (1 - ss(2.3, 2.6, Z)))
    lf_hind = hind * (1 - ss(1.0, 1.28, Z))
    a = ss(1.15, 2.4, Z)
    lift_trunk = ramp(X) * (LC + (Z - 2.2) * SN)
    fz = Z + front * LB * ramp(X) * ss(0.2, 1.15, Z) * (1 - a) + lift_trunk * a
    out = co.copy()
    out[:, 0] = pm[:, 0] * (1 - lf_front - lf_hind) + X * (lf_front + lf_hind)
    out[:, 2] = pm[:, 1] * (1 - lf_front - lf_hind) + fz * lf_front + Z * lf_hind
    return out
if globals().get('APPLY', True):
    n = len(me.vertices); co = np.zeros(n * 3); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3)
    assert co[:, 0].min() > -1.0, 'the reshape is already applied'
    new = warp(co); me.vertices.foreach_set('co', new.ravel()); me.update()
# the same warp for the build's points: bones, mouth line, leg shapes
def W3(p): return warp(np.array([p], float))[0]
BW = {}
src = globals().get('BONES_IN')
if src:
    for nm, (h, t, par) in src.items():
        BW[nm] = (tuple(round(float(v), 4) for v in W3(h)), tuple(round(float(v), 4) for v in W3(t)), par)
# the tail bones lie on the new centre line (the old ones sat 0.3 m above the levelled tail)
if BW:
    tx = [3.8, 2.1, 0.4, -1.3, float(T[0, 0])]; tz = [float(np.interp(x, T[::-1, 0][::-1] if False else T[:, 0], T[:, 1])) for x in tx]
    for i, nm in enumerate(['tail1', 'tail2', 'tail3', 'tail4']):
        BW[nm] = ((tx[i], 0.0, round(tz[i], 4)), (tx[i + 1], 0.0, round(tz[i + 1], 4)), BW[nm][2])
result = {'T': [[round(float(a), 3), round(float(b), 3)] for a, b in T], 'BONE_EDIT': BW,
          'MOUTH': [[round(float(W3((x, 0, z))[0]), 3), round(float(W3((x, 0, z))[2]), 3)] for x, z in [(8.5, 5.745), (8.7, 5.735), (8.9, 5.715), (9.1, 5.70)]],
          'front_ellipse': [round(float(v), 3) for v in W3((6.55, -0.6, 1.85))][::2],
          'jaw_hinge_x': round(float(W3((8.52, 0, 5.73))[0]), 3), 'jaw_zmin': round(float(W3((8.7, 0, 5.5))[2]), 3), 'jaw_cut': round(float(W3((8.4, 0, 5.7))[0]), 3)}
