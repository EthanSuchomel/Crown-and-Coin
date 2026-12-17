import numpy as np
# Laser Tank treads, GLB coords (x side, y up, z forward). The belt's top and bottom runs are rebuilt from one link each
# (the model's own link, 0.108 long), slid along by `shift` and clipped at the wheel centres; the pads round the two
# wheels stay as modelled. Top run moves forward (+z), bottom run backward, as on a tank driving forward.
Z1, Z2, YC = -0.37, 0.358, -0.2105
R_IN, X_IN, PITCH = 0.062, 0.065, 0.108
def belt_mask(P, can):
    z = np.clip(P[:, 2], Z1, Z2); d = np.hypot(P[:, 2] - z, P[:, 1] - YC)
    return (~can) & (np.abs(P[:, 0]) > X_IN) & (d > R_IN) & ((d < 0.117) | (P[:, 1] < YC))
def link(P, I, m, g0, top):
    cz = P[I, 2].mean(1); cy = P[I, 1].mean(1)
    ti = m[I].all(1) & (cz >= g0) & (cz < g0 + PITCH) & ((cy > YC) if top else (cy < YC))
    T = I[ti]; vs = np.unique(T); remap = -np.ones(len(P), np.int64); remap[vs] = np.arange(len(vs)); return vs, remap[T]
def straight_tris(P, I, m):
    cz = P[I, 2].mean(1); return m[I].all(1) & (cz >= Z1) & (cz <= Z2)
def runs(P, links, shift):
    """links: [(vs, T, g0, dir)] -> list of (vertex index array into P, z offset per copy, triangles) kept inside [Z1,Z2]"""
    out = []
    for vs, T, g0, sgn in links:
        z = P[vs, 2]; kmin = int(np.floor((Z1 - g0) / PITCH)) - 1; kmax = int(np.ceil((Z2 - g0) / PITCH)) + 1
        for k in range(kmin, kmax + 1):
            off = k * PITCH + sgn * (shift % PITCH)
            cz = (z[T].mean(1)) + off; keep = (cz >= Z1) & (cz <= Z2)
            if keep.any(): out.append((vs, off, T[keep]))
    return out
