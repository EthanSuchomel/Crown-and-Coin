# Runs inside Blender after blender_alamo_setup.py. Straightens the hooked tip of the Alamosaurus's tail in the mesh
# itself (Ethan 2026-12-16: "straighten the tail"). The tail's centre line in the side plane (x, z) was traced 1:1
# from the 200 px/m gridded render: straight back to x ~0.6, then it curls down and round to the tip at (0.45, 1.56).
# Every vertex beyond x START is mapped by its distance along that curve (s) and its offset across it (d) onto a
# straight line that carries on from the curve's start along its own direction, so the tail keeps its length and
# thickness and the join is seamless (at s = 0 the mapping is the identity). y (depth) is kept.
import bpy, numpy as np
sc = bpy.data.scenes['Alamo3D']; ob = sc.objects['AlamoMesh']; me = ob.data
C = np.array(globals().get('TAIL_CURVE', [(1.2, 2.15), (0.9, 2.19), (0.6, 2.2), (0.4, 2.19), (0.25, 2.14), (0.13, 2.04),
                                          (0.08, 1.92), (0.09, 1.78), (0.16, 1.66), (0.27, 1.59), (0.4, 1.56), (0.46, 1.57), (0.49, 1.61), (0.5, 1.66)]), float)
# (the last points follow the tip's own little up-turn, so it straightens too)
START = C[0, 0]
seg = C[1:] - C[:-1]; L = np.linalg.norm(seg, axis=1); T = seg / L[:, None]; S0 = np.concatenate([[0], np.cumsum(L)])
n = len(me.vertices); co = np.zeros(n * 3); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3)
sel = np.nonzero(co[:, 0] < START)[0]
P = co[sel][:, [0, 2]]
best_d2 = np.full(len(P), np.inf); best_s = np.zeros(len(P)); best_off = np.zeros(len(P))
for i in range(len(seg)):
    v = P - C[i]; t = np.clip(v @ T[i], 0, L[i]); q = C[i] + t[:, None] * T[i]; w = P - q
    d2 = (w ** 2).sum(1); off = w @ np.array([-T[i, 1], T[i, 0]])
    k = d2 < best_d2; best_d2[k] = d2[k]; best_s[k] = S0[i] + t[k]; best_off[k] = off[k]
# the straight tail sets off along the curve's own direction at the join and eases to level over the first RAMP m
# (carrying straight on, it kept climbing to the tip)
a0 = np.arctan2(T[0, 1], T[0, 0]); a1 = np.radians(globals().get('TAIL_ANGLE', 180.0))   # 180 = level, pointing back
RAMP = globals().get('RAMP', 0.8)
ss = np.linspace(0, S0[-1] + 0.5, 4001); ang = a0 + (a1 - a0) * np.clip(ss / RAMP, 0, 1)
ds = np.diff(ss, prepend=0); px = C[0, 0] + np.cumsum(np.cos(ang) * ds); pz = C[0, 1] + np.cumsum(np.sin(ang) * ds)
aa = np.interp(best_s, ss, ang); bx = np.interp(best_s, ss, px); bz = np.interp(best_s, ss, pz)
new = np.stack([bx - np.sin(aa) * best_off, bz + np.cos(aa) * best_off], 1)
co[sel, 0] = new[:, 0]; co[sel, 2] = new[:, 1]
me.vertices.foreach_set('co', co.ravel()); me.update()
result = {'moved': int(len(sel)), 'arc_m': round(float(S0[-1]), 3), 'tail_tip_x': round(float(co[:, 0].min()), 3), 'max_err_m': round(float(np.sqrt(best_d2.max())), 3)}

# seen from above the tail also drifted to the far side (its middle 0.49 m off centre at the tip, 0 at the hips, x 4):
# each slice of the tail moves back onto the centre line by its own drift (measured from the mesh, x step 0.2)
if globals().get('CENTRE_TAIL', True):
    X, Y, Z = co[:, 0], co[:, 1], co[:, 2]
    xs = np.arange(co[:, 0].min(), 4.41, 0.2); mids = []
    for x in xs:
        m = (X > x - 0.1) & (X < x + 0.1) & (Z > 1.2)
        mids.append((Y[m].min() + Y[m].max()) / 2 if m.sum() > 20 else np.nan)
    mids = np.array(mids); ok = ~np.isnan(mids)
    mids = np.convolve(np.interp(xs, xs[ok], mids[ok]), np.ones(3) / 3, mode='same'); mids[0] = mids[1]; mids[-1] = mids[-2]
    shift = np.interp(X, xs, mids) * (1 - np.clip((X - 3.9) / 0.4, 0, 1))   # fades out between the hips' x 3.9 and 4.3
    co[:, 1] -= shift
    me.vertices.foreach_set('co', co.ravel()); me.update()
    result['centred_tip_m'] = round(float(mids[0]), 3)

# Ethan (2026-12-16): "the tail is crooked instead of a nice straight tail". Seen from the side it dipped behind the
# hips and rose again to an up-turned tip: each thin slice of the tail (x step 0.05) now moves up or down so its middle
# lies on one straight line from the hips (x LEVEL_FROM) back to the tip, at the height of the tail's base
if globals().get('LEVEL_TAIL', False):
    X, Y, Z = co[:, 0], co[:, 1], co[:, 2]
    X0 = globals().get('LEVEL_FROM', 3.3); FADE = 0.4
    xs = np.arange(co[:, 0].min(), X0 + 0.01, 0.05); mids = []
    for x in xs:
        m = (X > x - 0.04) & (X < x + 0.04) & (np.abs(Y) < 0.35) & (Z > 1.0)
        mids.append((Z[m].min() + Z[m].max()) / 2 if m.sum() > 10 else np.nan)
    mids = np.array(mids); ok = ~np.isnan(mids)
    mids = np.interp(xs, xs[ok], mids[ok]); mids = np.convolve(np.pad(mids, 2, mode='edge'), np.ones(5) / 5, 'valid')
    base = mids[-1]; tip_z = globals().get('TIP_Z', base)
    line = base + (tip_z - base) * (X0 - xs) / (X0 - xs[0])
    dz = np.interp(X, xs, line - mids) * (1 - np.clip((X - (X0 - FADE)) / FADE, 0, 1))
    dz[X > X0] = 0
    co[:, 2] += dz
    me.vertices.foreach_set('co', co.ravel()); me.update()
    result['levelled_max_m'] = round(float(np.abs(line - mids).max()), 3)
