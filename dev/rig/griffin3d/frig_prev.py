import numpy as np, sys, cv2
from cam import camview
from rig_g import rot
P = np.load('grif_P.npy').astype(np.float64); I3 = np.load('grif_I.npy').reshape(-1, 3); R = np.load('frig.npz')
idx = R['idx'].astype(int); w0 = R['w0'].astype(float); names = list(R['names'])
def skin(A):
    out = np.zeros_like(P)
    for slot, w in ((0, w0), (1, 1 - w0)):
        b = idx[:, slot]
        for k in np.unique(b):
            mm = b == k; out[mm] += w[mm, None] * (P[mm] @ A[k][:, :3].T + A[k][:, 3])
    return out
def local_turn(A, bname, axis, deg):
    """turn a bone and its children about the bone's head (in its posed place)"""
    A = A.copy(); b = names.index(bname); par = R['parent']; h = A[b][:, :3] @ R['head'][b] + A[b][:, 3]
    Rm = rot(axis, deg); kids = [b]; ch = True
    while ch:
        ch = False
        for k in range(len(names)):
            if par[k] in kids and k not in kids: kids.append(k); ch = True
    for k in kids: M = A[k][:, :3]; t = A[k][:, 3]; A[k] = np.concatenate([Rm @ M, (Rm @ (t - h) + h)[:, None]], 1)
    return A
if __name__ == '__main__':
    ims = []
    for nm in sys.argv[1].split(','):
        if ':' in nm:
            key, bone, deg = nm.split(':'); A = local_turn(R['key_' + key], bone.replace('_', ' '), (0, 0, 1), float(deg))
        else: A = R['key_' + nm]
        Q = skin(A); L0 = np.linalg.norm(P[I3[:, 0]] - P[I3[:, 1]], axis=1); L = np.linalg.norm(Q[I3[:, 0]] - Q[I3[:, 1]], axis=1)
        tn = (L > 2 * L0) & (L - L0 > 0.02)
        im = camview(Q, I3[~tn], '/tmp/pv.png', 30, 10, S=380, step=0.25); cv2.putText(im, nm[:28], (8, 24), 0, 0.6, (0, 0, 255), 2); ims.append(im)
    h = max(i.shape[0] for i in ims); w = sum(i.shape[1] for i in ims); o = np.full((h, w, 3), 255, np.uint8); x = 0
    for im in ims: o[:im.shape[0], x:x + im.shape[1]] = im; x += im.shape[1]
    cv2.imwrite('/tmp/frig.png', o)
