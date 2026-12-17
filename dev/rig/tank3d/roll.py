import numpy as np
# Tread belt rolling for the Laser Tank (GLB coords: x side, y up, z forward). The belt is a stadium loop around the
# two wheels (centres z1,z2 at height yc); each belt point keeps its distance d from the loop's spine and slides along the loop.
Z1, Z2, YC = -0.37, 0.358, -0.2105
R_IN, R_CAP, X_IN, RM = 0.062, 0.117, 0.065, 0.088
PITCH = 0.108
def belt_mask(P, can):
    z = np.clip(P[:, 2], Z1, Z2); d = np.hypot(P[:, 2] - z, P[:, 1] - YC)
    return (~can) & (np.abs(P[:, 0]) > X_IN) & (d > R_IN) & (d < R_CAP)
def roll(P, m, shift):
    Q = P[m].astype(np.float64); z, y = Q[:, 2], Q[:, 1]; Ls = Z2 - Z1; La = np.pi * RM; Lt = 2 * Ls + 2 * La
    s = np.zeros(len(Q)); d = np.zeros(len(Q))
    st = (z >= Z1) & (z <= Z2); top = st & (y >= YC); bot = st & (y < YC); fr = z > Z2; bk = z < Z1
    s[top] = z[top] - Z1; d[top] = y[top] - YC
    s[bot] = Ls + La + (Z2 - z[bot]); d[bot] = YC - y[bot]
    a = np.arctan2(z[fr] - Z2, y[fr] - YC); s[fr] = Ls + RM * a; d[fr] = np.hypot(z[fr] - Z2, y[fr] - YC)   # angle 0 at top, pi at bottom
    a = np.arctan2(Z1 - z[bk], YC - y[bk]); s[bk] = 2 * Ls + La + RM * a; d[bk] = np.hypot(z[bk] - Z1, y[bk] - YC)
    s = (s + shift) % Lt
    zn = np.empty_like(s); yn = np.empty_like(s)
    t = s < Ls; zn[t] = Z1 + s[t]; yn[t] = YC + d[t]
    f = (s >= Ls) & (s < Ls + La); a = (s[f] - Ls) / RM; zn[f] = Z2 + d[f] * np.sin(a); yn[f] = YC + d[f] * np.cos(a)
    b = (s >= Ls + La) & (s < 2 * Ls + La); zn[b] = Z2 - (s[b] - Ls - La); yn[b] = YC - d[b]
    k = s >= 2 * Ls + La; a = (s[k] - 2 * Ls - La) / RM; zn[k] = Z1 - d[k] * np.sin(a); yn[k] = YC - d[k] * np.cos(a)
    out = P.copy(); out[np.where(m)[0], 1] = yn; out[np.where(m)[0], 2] = zn; return out
