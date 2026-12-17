import numpy as np
from roll import Z1, Z2, YC, belt_mask
PITCH = 0.108; N = 19; RM = (N * PITCH - 2 * (Z2 - Z1)) / (2 * np.pi)
G0 = None
def stadium(s, d):
    Ls = Z2 - Z1; La = np.pi * RM; Lt = 2 * Ls + 2 * La; s = s % Lt
    zn = np.empty_like(s); yn = np.empty_like(s)
    t = s < Ls; zn[t] = Z1 + s[t]; yn[t] = YC + d[t]
    f = (s >= Ls) & (s < Ls + La); a = (s[f] - Ls) / RM; zn[f] = Z2 + d[f] * np.sin(a); yn[f] = YC + d[f] * np.cos(a)
    b = (s >= Ls + La) & (s < 2 * Ls + La); zn[b] = Z2 - (s[b] - Ls - La); yn[b] = YC - d[b]
    k = s >= 2 * Ls + La; a = (s[k] - 2 * Ls - La) / RM; zn[k] = Z1 - d[k] * np.sin(a); yn[k] = YC - d[k] * np.cos(a)
    return zn, yn
def template(P, I, m, g0):
    # one link: the belt's top-straight triangles whose centre lies in [g0, g0+PITCH)
    cz = P[I, 2].mean(1); cy = P[I, 1].mean(1)
    ti = m[I].all(1) & (cz >= g0) & (cz < g0 + PITCH) & (cy > YC)
    T = I[ti]; vs = np.unique(T); remap = -np.ones(len(P), np.int64); remap[vs] = np.arange(len(vs))
    return vs, remap[T]
def build(P, vs, Tl, shift):
    Q = P[vs]; sl = Q[:, 2] - G0; d = Q[:, 1] - YC; X = []; Ts = []
    for k in range(N):
        zn, yn = stadium(sl + k * PITCH + shift, d)
        X.append(np.stack([Q[:, 0], yn, zn], 1)); Ts.append(Tl + k * len(vs))
    return np.concatenate(X), np.concatenate(Ts)
