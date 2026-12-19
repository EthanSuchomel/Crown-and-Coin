# find the wing's feathers from its outline: each feather tip is a lobe of the outline (seen flat, in the wing's plane);
# the feather's base is where it meets the arm (shoulder -> wrist) or, for the primaries, the wrist
import numpy as np, cv2
from scipy.signal import find_peaks
from scipy import ndimage
from rig_g import *
P = np.load('grif_P.npy').astype(float); lab = np.load('grif_comp.npy'); cnt = np.bincount(lab)
def wing_q(s):
    S = SH[s]; w = wing_w(P, s); piece = (np.bincount(lab, weights=w, minlength=len(cnt)) / np.maximum(cnt, 1)) >= 0.5; m = np.nonzero(piece[lab])[0]
    fl = 1 if s == 'n' else -1   # the far wing's plane runs the other way across; flip so both read the same
    d = P[m] - S; q = np.stack([-(d @ WU[s]), fl * (d @ WV[s])], 1)
    f1 = np.array([-(np.array(FOLD1[s]) - S) @ WU[s], fl * ((np.array(FOLD1[s]) - S) @ WV[s])])
    wr = np.array([-(np.array(WRIST[s]) - S) @ WU[s], fl * ((np.array(WRIST[s]) - S) @ WV[s])])
    return m, q, f1, wr, fl
def segdist(p, a, b):
    ab = b - a; t = np.clip(((p - a) @ ab) / (ab @ ab), 0, 1); return np.linalg.norm(p - (a + t[:, None] * ab), axis=1), t
def tips(s, B=0.002, prom=0.006):
    m, q, f1, wr, fl = wing_q(s)
    lo = q.min(0) - 0.01; ij = ((q - lo) / B).astype(int); H, W = ij.max(0) + 3
    img = np.zeros((W, H), np.uint8); img[ij[:, 1], ij[:, 0]] = 255
    img = cv2.morphologyEx(img, cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8))
    cs, _ = cv2.findContours(img, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE); c = max(cs, key=len)[:, 0, :].astype(float)
    cp = c * B + lo   # contour in q coords
    D, _ = segdist(cp, f1, wr); Ds = ndimage.uniform_filter1d(D, 7, mode='wrap')
    Dw = np.concatenate([Ds, Ds]); pk, _ = find_peaks(Dw, prominence=prom, distance=6)
    pk = sorted(set(p % len(Ds) for p in pk))
    return m, q, f1, wr, fl, cp[pk], Ds[pk], img, lo, B
if __name__ == '__main__':
    for s in 'nf':
        m, q, f1, wr, fl, tp, dv, img, lo, B = tips(s)
        print(s, len(tp), 'tips')
        o = cv2.cvtColor(img, cv2.COLOR_GRAY2BGR)
        for p in tp: cv2.circle(o, tuple(((p - lo) / B).astype(int)), 5, (0, 0, 255), -1)
        for p, col in ((f1, (255, 0, 255)), (wr, (255, 255, 0))): cv2.circle(o, tuple(((p - lo) / B).astype(int)), 7, col, 2)
        cv2.imwrite(f'/tmp/tips_{s}.png', cv2.flip(o, 0))
