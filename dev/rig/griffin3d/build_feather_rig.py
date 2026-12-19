# a Blender skeleton for the Griffin with a bone for each visible wing feather, for Ethan to pose.
# writes frig.npz: bone names, parents, heads/tails (glTF coords), 2-bone skin weights, and the key poses filled in from
# the current animation (stand with the folded wings, the top and bottom of the wing beat, the glide) as world affines.
import numpy as np, anim_g, feathers
from rig_g import *
P = np.load('grif_P.npy').astype(float); N = len(P); lab = np.load('grif_comp.npy')
def ss_(a, b, v): return ss(a, b, v)
names, parent, head, tail = [], [], [], []
def add(nm, par, h, t): names.append(nm); parent.append(-1 if par is None else names.index(par)); head.append(np.array(h, float)); tail.append(np.array(t, float)); return len(names) - 1
NICE = {'body': 'Body', 'chest': 'Chest', 'head': 'Head', 'tail': 'Tail', 'tail2': 'Tail 2'}
LEGN = {'nh': 'Near hind leg', 'fh': 'Far hind leg', 'nf': 'Near front leg', 'ff': 'Far front leg'}
TAILS = {'body': J['chest'], 'chest': J['head'], 'head': (0, 0.05, 0.45), 'tail': J['tail2'], 'tail2': (0, -0.25, -0.45)}
old2new = {}
for k in ['body', 'chest', 'head', 'tail', 'tail2']:
    old2new[k] = add(NICE[k], NICE[PARENT[k]] if PARENT[k] else None, J[k], TAILS[k])
for l in ('nh', 'fh', 'nf', 'ff'):
    pts = [LEGJ[l][c] for c in 'abcd']
    for i in range(3):
        par = NICE[PARENT[l + '1']] if i == 0 else f'{LEGN[l]} {i}'
        old2new[l + str(i + 1)] = add(f'{LEGN[l]} {i + 1}', par, pts[i], pts[i + 1])
# skin: the body as before (the rig's 2-bone weights), mapped to the new bones
idx_old = np.load('idx.npy'); w0_old = np.load('w0.npy')
idx = np.zeros((N, 2), np.int64); w0 = w0_old.astype(np.float64).copy()
for k, nm in enumerate(ORDER):
    if nm in old2new:
        for c in (0, 1): idx[idx_old[:, c] == k, c] = old2new[nm]
WING = {}
HARD = -np.ones(N, np.int64)
for s, side in (('n', 'Near'), ('f', 'Far')):
    m, q, f1, wr, fl, tp, dv, *_ = feathers.tips(s)
    # the arm: from the wing's hinge to the wrist; the hand: from the wrist out to the farthest point
    S = SH[s]
    def to3(v2): return S - v2[0] * WU[s] + fl * v2[1] * WV[s]   # back from the wing's plane (q) to 3D
    piv = np.array(PIVOT[s]); wr3 = np.array(WRIST[s]); far = q[np.argmax(np.hypot(*(q - wr).T))]
    ia = add(f'{side} wing arm', 'Chest', piv, wr3); ih = add(f'{side} wing hand', f'{side} wing arm', wr3, to3(far))
    arm_d = (wr - f1) / np.linalg.norm(wr - f1)
    # feathers: one per tip of the outline that sits well out from the arm (not the leading-edge bumps)
    keep = [i for i in range(len(tp)) if dv[i] > 0.06]
    tp = tp[keep]; ang = np.arctan2(*(tp - wr)[:, ::-1].T); order = np.argsort(-((tp - wr) @ arm_d))   # outermost first
    tp = tp[order]
    fb = []
    for k, t2 in enumerate(tp):
        beyond = (t2 - wr) @ arm_d > 0
        if beyond: base = wr.copy(); par = f'{side} wing hand'
        else:
            ab = wr - f1; u = np.clip(((t2 - f1) @ ab) / (ab @ ab), 0.05, 1.0); base = f1 + u * ab; par = f'{side} wing arm'
        fb.append(add(f'{side} feather {k + 1}', par, to3(base), to3(t2)))
    WING[s] = dict(m=m, q=q, f1=f1, wr=wr, arm=ia, hand=ih, fb=fb, tips=tp, fl=fl)
    # the wing's points: the area Ethan painted in Blender (wing_paint.npz), if there is one
    import os
    if os.path.exists('wing_paint.npz'):
        WP = np.load('wing_paint.npz'); m = np.nonzero(WP['near' if s == 'n' else 'far'] >= 0.5)[0]
        dd = P[m] - S; q = np.stack([-(dd @ WU[s]), fl * (dd @ WV[s])], 1); WING[s]['m'] = m; WING[s]['q'] = q
    # weights for the wing's points: hand vs arm by the line through the wrist, softly
    along = (q - wr) @ arm_d; wh = ss(-0.015, 0.015, along)
    base_b = np.where(wh > 0.5, ih, ia)
    # each feather: its axis from base to tip; a point goes to the nearest axis, blending into its neighbour,
    # and into the arm/hand near the feather's base
    H = np.stack([(np.array(head[b]) - S) for b in fb]); Tt = np.stack([(np.array(tail[b]) - S) for b in fb])
    hb = np.stack([-H @ WU[s], fl * (H @ WV[s])], 1); tb = np.stack([-Tt @ WU[s], fl * (Tt @ WV[s])], 1)
    Dm = np.zeros((len(m), len(fb))); Um = np.zeros_like(Dm)
    for j in range(len(fb)):
        ab = tb[j] - hb[j]; u = ((q - hb[j]) @ ab) / (ab @ ab); uc = np.clip(u, 0, 1)
        Dm[:, j] = np.linalg.norm(q - (hb[j] + uc[:, None] * ab), axis=1); Um[:, j] = u
    o = np.argsort(Dm, 1); j1, j2 = o[:, 0], o[:, 1]; r = np.arange(len(m))
    d1, d2 = Dm[r, j1], Dm[r, j2]
    share = 0.5 + 0.5 * ss(0.0, 0.02, d2 - d1)           # 1 = all on the nearest feather
    outw = ss(0.25, 0.55, Um[r, j1])                     # 0 near the feather's base -> the arm/hand there
    wf = outw * share                                     # the nearest feather's weight
    fbA = np.array(fb)[j1]
    # two bones a point: the nearest feather and the arm/hand under it (the neighbour feather's share goes to the base)
    idx[m, 0] = fbA; idx[m, 1] = base_b; w0[m] = wf
    # one bone per point, for the no-stretch rig: the whole feather (from a little past its base) on its feather bone
    HARD[m] = np.where(Um[r, j1] > 0.12, fbA, base_b)
    print(side, 'feathers', len(fb), 'hand/arm split points', (wh > 0.5).sum(), (wh <= 0.5).sum())
# the wing's root pieces (coverts at the base of each wing, mostly over the back) go with the wing arm too, easing to the
# chest right at the hinge (Ethan saw them left behind when he moved the wing)
ROOTP = {'n': [54, 62, 67, 68, 71, 72], 'f': [103, 104, 105, 106, 109, 113, 114]}
chest_b = names.index('Chest')
import os
PAINTED = os.path.exists('wing_paint.npz')
if PAINTED:
    # anything not painted as wing on either side but left on a wing bone goes to the chest
    WP = np.load('wing_paint.npz'); wing_any = (WP['near'] >= 0.5) | (WP['far'] >= 0.5)
    wingb = np.array([i for i, n in enumerate(names) if ' wing ' in n or ' feather ' in n])
    bad = ~wing_any & (np.isin(idx[:, 0], wingb) | np.isin(idx[:, 1], wingb))
    idx[bad, 0] = chest_b; idx[bad, 1] = chest_b; w0[bad] = 1.0
    print('unpainted points moved to the chest', int(bad.sum()))
for s in ([] if PAINTED else 'nf'):
    sel = np.nonzero(np.isin(lab, ROOTP[s]))[0]; dpv = np.linalg.norm(P[sel] - np.array(PIVOT[s]), axis=1)
    idx[sel, 0] = WING[s]['arm']; idx[sel, 1] = chest_b; w0[sel] = ss(0.01, 0.05, dpv)
    print(s, 'root pieces', len(sel), 'points; mean weight', round(float(w0[sel].mean()), 2))
names = np.array(names); parent = np.array(parent); head = np.stack(head); tail = np.stack(tail)
# key poses from the current animation: each bone's world affine (3x4), x -> A[:, :3] x + A[:, 3]
def from_frame(fr):
    W, T, mw = fr; A = np.zeros((len(names), 3, 4)); A[:, :, :3] = np.eye(3)
    for k, nm in enumerate(ORDER):
        Wk, Tk = W[nm], T[nm]
        if nm in old2new: b = old2new[nm]; A[b, :, :3] = Wk; A[b, :, 3] = Tk - Wk @ J[nm]
    for s in 'nf':
        Wk, Tk = W[s + 'wh'], T[s + 'wh']; Aw = np.concatenate([Wk, (Tk - Wk @ J[s + 'wh'])[:, None]], 1)
        for b in [WING[s]['arm'], WING[s]['hand']] + WING[s]['fb']: A[b] = Aw
    return A
F = anim_g.frames()
KEY = {'stand': from_frame(F[48]), 'top': from_frame(F[0]), 'bottom': from_frame(F[11]), 'glide': from_frame(F[24])}
# the stand pose: fit each wing bone to the current fold (a best-fit turn, scale and shift of its points)
MI, MD = fold_morph(P); P2 = P.copy(); P2[MI] += MD
def simfit(X, Y):
    mx, my = X.mean(0), Y.mean(0); Xc, Yc = X - mx, Y - my; U, Sg, Vt = np.linalg.svd(Yc.T @ Xc)
    Dg = np.eye(3); Dg[2, 2] = np.sign(np.linalg.det(U @ Vt)); R = U @ Dg @ Vt
    sc = (Sg * np.diag(Dg)).sum() / (Xc ** 2).sum(); M = sc * R; return np.concatenate([M, (my - M @ mx)[:, None]], 1)
for s in 'nf':
    m = WING[s]['m']
    for b in [WING[s]['arm'], WING[s]['hand']] + WING[s]['fb']:
        sel = m[(idx[m, 0] == b) & (w0[m] > 0.6)] if b in WING[s]['fb'] else m[(idx[m, 1] == b) & (w0[m] < 0.3)]
        if len(sel) > 30: KEY['stand'][b] = simfit(P[sel], P2[sel])
np.savez_compressed('frig.npz', names=names, parent=parent, head=head, tail=tail, idx=idx.astype(np.uint8), w0=w0.astype(np.float32), hard=HARD.astype(np.int16),
                    **{'key_' + k: v for k, v in KEY.items()})
print(len(names), 'bones:', ', '.join(names))
