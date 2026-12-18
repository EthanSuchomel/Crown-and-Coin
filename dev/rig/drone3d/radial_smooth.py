# Robot Drone body smoothing (Ethan: "smooth out the rounded parts"). The ball is star-shaped about its centre: every
# ray from the centre leaves it through one outer surface. So the solid is taken as "closer to the centre than the
# outermost surface along the same ray" (a fine map of that outer radius over all directions, from points sampled
# densely on every triangle), which ignores the model's hollow inner shell and its gaps. That solid is voxelised at
# pitch H, blurred (Gaussian SIGMA) and its 0.5 level taken (marching cubes): the voxel stair-steps melt; the panel
# lines (dips in the outer radius) stay as soft grooves. Only the ball and its top cap (y < SPLIT) are rebuilt.
import numpy as np, sys, cv2
from scipy import ndimage
from skimage import measure
H = float(sys.argv[1]) if len(sys.argv) > 1 else 0.003
SIGMA = float(sys.argv[2]) if len(sys.argv) > 2 else 0.006
NLON = 1440; NLAT = 720; SPLIT = 0.172; C0 = np.array([-0.0025, -0.1681, 0.002])
def samples(P, I, step):
    A, B, C = P[I[:, 0]], P[I[:, 1]], P[I[:, 2]]
    L = np.maximum.reduce([np.linalg.norm(B - A, axis=1), np.linalg.norm(C - B, axis=1), np.linalg.norm(A - C, axis=1)])
    K = np.maximum(1, np.ceil(L / step).astype(int)); S = [A, B, C]
    for k in np.unique(K[K > 1]):
        sel = np.nonzero(K == k)[0]
        u, w = np.meshgrid(np.arange(k + 1), np.arange(k + 1)); m = (u + w) <= k; u, w = u[m] / k, w[m] / k
        S.append((A[sel][:, None] + (B[sel] - A[sel])[:, None] * u[None, :, None] + (C[sel] - A[sel])[:, None] * w[None, :, None]).reshape(-1, 3))
    return np.vstack(S)
def sph(q):
    r = np.linalg.norm(q, axis=-1); lat = np.arcsin(np.clip(q[..., 1] / np.maximum(r, 1e-12), -1, 1)); lon = np.arctan2(q[..., 2], q[..., 0])
    iy = np.clip(((np.pi / 2 - lat) / np.pi * NLAT).astype(int), 0, NLAT - 1); ix = np.clip(((lon + np.pi) / (2 * np.pi) * NLON).astype(int), 0, NLON - 1)
    return r, iy, ix
def outer_map(P, I):
    F = I[(P[I][:, :, 1] < SPLIT + 0.004).all(1)]                       # the ball + cap (+ the mast's foot)
    S = samples(P, F, 0.0012); r, iy, ix = sph(S - C0)
    R = np.zeros((NLAT, NLON), np.float32); np.maximum.at(R, (iy, ix), r)
    empty = R == 0                                                          # fill empty bins from their neighbours
    if empty.any():
        d, (yy, xx) = ndimage.distance_transform_edt(empty, return_indices=True); R = R[yy, xx]
    return R
if __name__ == '__main__':
    P = np.load('P.npy').astype(np.float64); I = np.load('I.npy'); R = outer_map(P, I); np.save('outer_r.npy', R)
    lo = C0 - 0.34; hi = C0 + 0.34; hi[1] = SPLIT + 0.03
    g = [np.arange(lo[k], hi[k] + H, H) for k in range(3)]
    X, Y, Z = np.meshgrid(*g, indexing='ij'); q = np.stack([X, Y, Z], -1) - C0
    r, iy, ix = sph(q); solid = (r <= R[iy, ix]) & (Y < SPLIT)
    f = ndimage.gaussian_filter(solid.astype(np.float32), SIGMA / H)
    v, fc, _, _ = measure.marching_cubes(f, 0.5, spacing=(H, H, H)); v += lo
    keep = v[fc].mean(1)[:, 1] < SPLIT - 0.002; fc = fc[keep]
    u = np.unique(fc); remap = -np.ones(len(v), np.int64); remap[u] = np.arange(len(u)); v = v[u]; fc = remap[fc]
    tag = f'{H}_{SIGMA}'
    print('solid', solid.sum(), 'verts', len(v), 'faces', len(fc), 'bbox', v.min(0).round(3), v.max(0).round(3))
    np.save(f'body_v_{tag}.npy', v.astype(np.float32)); np.save(f'body_f_{tag}.npy', fc.astype(np.int32))
