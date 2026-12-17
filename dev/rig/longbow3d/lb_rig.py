# Robot Longbow rig: parts = 0 body (still), 1 junk (a loose flat scrap behind the model, hidden), 2 near barrel, 3 far
# barrel, then the tread segments (left tread, then right). Frames (the game's 10): 0 stand | 1-6 treads roll one link |
# 7 aimed | 8 firing (barrels kick back) | 9 barrels running out again.
import numpy as np
from pads import segment, split_long, seg_poses, seg_transform
P = np.load('P.npy').astype(np.float64); comp = np.load('comp.npy'); junk = np.load('junk.npy')
lab = np.zeros(len(P), np.int32); lab[junk] = 1; lab[comp == 21] = 2; lab[comp == 82] = 3
TREADS = []
for side, m in (('L', P[:, 0] < -0.15), ('R', P[:, 0] > 0.15)):
    m = m & (P[:, 1] < -0.1) & ~junk & (lab == 0); S = split_long(segment(P, m)); S['ctr'], S['ln'] = seg_poses(S)
    base = lab.max() + 1; lab[S['idx']] = base + S['pid']; S['base'] = base; TREADS.append(S)
NP = lab.max() + 1; RUN_N = 6; RECOIL = {8: 0.026, 9: 0.011}
def frame(i):
    W = np.tile(np.eye(3), (NP, 1, 1)); T = np.zeros((NP, 3)); piv = np.zeros((NP, 3))
    W[1] = 0; T[1] = [0, 0, 0]                                  # junk: collapsed inside the body
    for b in (2, 3): T[b] = [0, 0, -RECOIL.get(i, 0.0)]          # barrels slide back along their axis (+z forward)
    f = (i - 1) / RUN_N if 1 <= i <= RUN_N else 0.0
    for S in TREADS:
        for k in range(len(S['ctr'])):
            M, pv, t = seg_transform(S, k, f); W[S['base'] + k] = M; piv[S['base'] + k] = pv; T[S['base'] + k] = t
    return W, T, piv
def pose(i):
    W, T, piv = frame(i); out = np.empty_like(P)
    for k in range(NP):
        mm = lab == k
        if mm.any(): out[mm] = (P[mm] - piv[k]) @ W[k].T + T[k]
    return out
if __name__ == '__main__':
    import sys
    print('parts', NP, 'segments', [len(S['ctr']) for S in TREADS], 'link mm', [float(np.median(S['ln']) * 0.5) for S in TREADS])
