# Robot Longbow treads (GLB coords: x side, y up, z forward). Each tread's links ("pads") are found as the band of
# geometry within 22 mm of the tread's outer outline (side view, z-y), cut apart at the gaps between them along the
# outline. To roll the tread, every pad moves rigidly along the outline to the next pad's place (and takes on its
# length), so after one cycle each pad sits exactly where its neighbour was.
import numpy as np, cv2
from scipy.spatial import cKDTree
BAND = 0.022; XPLATE = 0.24; SKIN = 0.006
def outline(P, m, R=0.002):
    q = P[m]; z0, y0 = -0.36, -0.40; W, H = int(0.72 / R), int(0.32 / R)
    img = np.zeros((H, W), np.uint8); img[((q[:, 1] - y0) / R).astype(int), ((q[:, 2] - z0) / R).astype(int)] = 255
    img = cv2.morphologyEx(img, cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8))
    cs, _ = cv2.findContours(img, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE); c = max(cs, key=len)[:, 0, :].astype(float)
    c = np.stack([c[:, 0] * R + z0, c[:, 1] * R + y0], 1); k = 9
    c = np.stack([np.convolve(np.r_[c[-k:, i], c[:, i], c[:k, i]], np.ones(2 * k + 1) / (2 * k + 1), 'valid') for i in range(2)], 1)
    # orientation: s must run the way the links travel when driving forward (+z): along the top run toward +z
    seg = np.linalg.norm(np.diff(np.r_[c, c[:1]], axis=0), axis=1); s = np.r_[0, np.cumsum(seg)]; L = s[-1]
    ss = np.arange(0, L, 0.0005); cu = np.stack([np.interp(ss, s, np.r_[c[:, i], c[:1, i]]) for i in range(2)], 1)
    top = cu[:, 1] > np.percentile(cu[:, 1], 80); dz = np.gradient(cu[:, 0])
    if dz[top].mean() < 0: cu = cu[::-1].copy()
    t = np.gradient(cu, axis=0); t = t / np.linalg.norm(t, axis=1, keepdims=True)
    return cu, t, len(cu) * 0.0005
def pads(P, m):
    cu, t, L = outline(P, m); idx = np.nonzero(m)[0]; q = P[idx][:, [2, 1]]
    d, j = cKDTree(cu).query(q); ax = np.abs(P[idx, 0])
    # the links: the inboard part of the band (|x| < 0.24; outboard of that is the side armour plate, whose top edge runs
    # just under the top run) plus the outermost skin of the outboard part (the links wrap round the plate's edge)
    band = (d < BAND) & ((ax < XPLATE) | (d < SKIN)); idx, j, d = idx[band], j[band], d[band]
    n = len(cu); h = np.bincount(j, minlength=n).astype(float); hs = np.convolve(np.r_[h[-4:], h, h[:4]], np.ones(9) / 9, 'valid')
    low = hs < 0.08 * np.median(hs[hs > 0])
    # gap centres: middles of runs of low counts (circular)
    gaps = []; i = 0; st = None
    lw = np.r_[low, low]
    start = int(np.argmax(~low)) if low.any() else 0
    k = start; run = []
    for step in range(n + 1):
        ii = (start + step) % n
        if low[ii]: run.append(ii)
        elif run: gaps.append(run[len(run) // 2]); run = []
    gaps = np.array(sorted(set(gaps)))
    return cu, t, L, idx, j, d, gaps, hs
def segment(P, m, thr=-0.0035, minsep=0.040):
    cu, t, L, idx, j, d, _, _ = pads(P, m); n = len(cu)
    q = P[idx][:, [2, 1]]; nrm = np.stack([-t[:, 1], t[:, 0]], 1); so = ((q - cu[j]) * nrm[j]).sum(1)
    ext = np.full(n, -1.0); np.maximum.at(ext, j, so)
    k = 3; e = np.convolve(np.r_[ext[-k:], ext, ext[:k]], np.ones(2 * k + 1) / (2 * k + 1), 'valid')   # 3.5 mm window
    cand = [i for i in range(n) if e[i] < thr and e[i] <= e[i - 1] and e[i] <= e[(i + 1) % n]]
    cand.sort(key=lambda i: e[i]); gaps = []
    sep = int(minsep / 0.0005)
    for i in cand:
        if all(min(abs(i - g), n - abs(i - g)) >= sep for g in gaps): gaps.append(i)
    gaps = np.array(sorted(gaps))
    pid = np.searchsorted(gaps, j, side='right') % len(gaps)      # pad k spans [gaps[k-1], gaps[k]) ; wraps
    return dict(cu=cu, t=t, L=L, idx=idx, j=j, so=so, gaps=gaps, pid=pid, e=e)
def split_long(S, frac=1.4):
    """segments much longer than the usual link are cut into equal pieces (several links the gap finder ran together)"""
    g = list(S['gaps']); n = len(S['cu']); lens = np.diff(np.r_[g, g[0] + n]); med = np.median(lens); out = []
    for a, ln in zip(g, lens):
        k = max(1, int(round(ln / med))) if ln > frac * med else 1
        out += [(a + int(round(ln * i / k))) % n for i in range(k)]
    g = np.array(sorted(out)); S['gaps'] = g; S['pid'] = np.searchsorted(g, S['j'], side='right') % len(g); return S
def seg_poses(S):
    """per segment: centre index along the outline and length (in samples)"""
    g = S['gaps']; n = len(S['cu']); ln = np.diff(np.r_[g, g[0] + n])
    # segment k spans [g[k-1], g[k]) -> pid k ; start of pid k is g[k-1]
    st = np.roll(g, 1); ln = np.roll(ln, 1); ctr = (st + ln / 2) % n
    return ctr, ln
def seg_transform(S, k, f):
    """rigid (+ stretch along the outline) move of segment k a fraction f of the way to the next one's place.
    returns M (3x3 acting on x,y,z), piv, T  so that p' = (p - piv) @ M.T + T"""
    cu, t, n = S['cu'], S['t'], len(S['cu']); ctr, ln = S['ctr'], S['ln']; N = len(ctr); k2 = (k + 1) % N
    c0 = ctr[k]; d = (ctr[k2] - ctr[k]) % n; s1 = (c0 + f * d) % n
    def at(sf):
        i0 = int(np.floor(sf)) % n; i1 = (i0 + 1) % n; w = sf - np.floor(sf)
        p = cu[i0] * (1 - w) + cu[i1] * w; tt = t[i0] * (1 - w) + t[i1] * w; tt = tt / np.linalg.norm(tt); return p, tt
    p0, t0 = at(c0); p1, t1 = at(s1); kk = (ln[k] * (1 - f) + ln[k2] * f) / ln[k]
    def frame(tt): return np.array([[tt[0], -tt[1]], [tt[1], tt[0]]])   # columns: tangent, normal (in z,y)
    A = frame(t1) @ np.diag([kk, 1.0]) @ frame(t0).T                     # acts on (z, y)
    M = np.eye(3); M[2, 2], M[2, 1], M[1, 2], M[1, 1] = A[0, 0], A[0, 1], A[1, 0], A[1, 1]
    piv = np.array([0.0, p0[1], p0[0]]); T = np.array([0.0, p1[1], p1[0]]); return M, piv, T
