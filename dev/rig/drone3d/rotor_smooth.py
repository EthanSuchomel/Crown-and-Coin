# Robot Drone rotor (mast, hub, two blades): the model's voxel steps on the blade ends and hub softened. Its surface is
# voxelised at H (dense samples on every triangle), the outside flood-filled, the solid blurred (SIGMA) and meshed.
import numpy as np, sys
from scipy import ndimage
from skimage import measure
from radial_smooth import samples
H = float(sys.argv[1]) if len(sys.argv) > 1 else 0.002; SIGMA = float(sys.argv[2]) if len(sys.argv) > 2 else 0.004
P = np.load('P.npy').astype(np.float64); I = np.load('I_orig.npy')
F = I[(P[I][:, :, 1] >= 0.172).all(1)]
S = samples(P, F, H * 0.5)
gx, gz = np.meshgrid(np.arange(-0.10, 0.10, H * 0.5), np.arange(-0.12, 0.10, H * 0.5))
S = np.vstack([S, np.stack([gx.ravel(), np.full(gx.size, 0.1725), gz.ravel()], 1)])   # a lid under the mast's cut end
lo = S.min(0) - 8 * H - 4 * SIGMA; hi = S.max(0) + 8 * H + 4 * SIGMA; dims = np.ceil((hi - lo) / H).astype(int) + 1
idx = np.floor((S - lo) / H).astype(int); surf = np.zeros(dims, bool); surf[idx[:, 0], idx[:, 1], idx[:, 2]] = True
surf = ndimage.binary_closing(surf, iterations=1) | surf
lab, n = ndimage.label(~surf); solid = lab != lab[0, 0, 0]
print('solid', solid.sum(), 'surf', surf.sum())
f = ndimage.gaussian_filter(solid.astype(np.float32), SIGMA / H)
v, fc, _, _ = measure.marching_cubes(f, 0.5, spacing=(H, H, H)); v += lo
keep = v[fc].mean(1)[:, 1] > 0.150; fc = fc[keep]
u = np.unique(fc); remap = -np.ones(len(v), np.int64); remap[u] = np.arange(len(u)); v = v[u]; fc = remap[fc]
print('verts', len(v), 'faces', len(fc), v.min(0).round(3), v.max(0).round(3))
np.save('rotor_v.npy', v.astype(np.float32)); np.save('rotor_f.npy', fc.astype(np.int32))
