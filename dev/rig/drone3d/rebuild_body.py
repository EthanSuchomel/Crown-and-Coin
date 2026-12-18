# Robot Drone body, smoothed (Ethan: "smooth out the rounded parts"). Built from the model's own measurements:
# - the ball: a superellipsoid fitted (robust least squares) to the model's outer radius in every direction
#   (half-widths x 0.282, z 0.270, up 0.274, down 0.309, exponent 2.27, centre (-0.0025, -0.168, 0.002));
# - its details: the model's outer radius minus its own 6-degree blur (the lens ring, the vents, the panel seams), with
#   anything smaller than one voxel step (0.006, the stair-steps) dropped;
# - the top cap: the model's rounded-square cap (x -0.088..0.077, z -0.104..0.084, up to y 0.172), edges rounded.
# The solid is voxelised at H, lightly blurred (SIGMA) and meshed (marching cubes).
import numpy as np, sys, cv2
from scipy import ndimage
from skimage import measure
from radial_smooth import NLAT, NLON, C0, sph, SPLIT
from rmap_smooth import sph_blur
H = float(sys.argv[1]) if len(sys.argv) > 1 else 0.0025; SIGMA = float(sys.argv[2]) if len(sys.argv) > 2 else 0.004
GROOVE = 0.007
HP_DEG = float(sys.argv[3]) if len(sys.argv) > 3 else 6.0; T = float(sys.argv[4]) if len(sys.argv) > 4 else 0.006
R = np.load('outer_r.npy').astype(np.float32); F = np.load('Rfit.npy').astype(np.float32)
Rm = cv2.medianBlur(R, 5); HP = Rm - sph_blur(Rm, HP_DEG)
lat = (np.pi / 2 - (np.arange(NLAT) + 0.5) / NLAT * np.pi)[:, None]
lon = ((np.arange(NLON) + 0.5) / NLON * 2 * np.pi - np.pi)[None, :]
# grooves only (seams and vents: dips deeper than T, shrunk by T); bulges are dropped (they are the flat panels' edges),
# except on the lens (its raised octagonal ring), centred lon 75, lat 2 in the model
seam = HP < -T
lab, n = ndimage.label(seam); sz = ndimage.sum(np.ones_like(HP), lab, range(1, n + 1))
seam = np.isin(lab, np.nonzero(sz >= 150)[0] + 1)                     # drop specks
seam = cv2.morphologyEx(seam.astype(np.uint8), cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8)).astype(bool)
seam = cv2.morphologyEx(seam.astype(np.uint8), cv2.MORPH_OPEN, np.ones((2, 2), np.uint8)).astype(bool)
Dk = -GROOVE * cv2.GaussianBlur(seam.astype(np.float32), (7, 7), 1.6)   # even grooves along the model's seams
lens = np.clip(1.6 - np.hypot((np.degrees(lon) - 75) / 24, (np.degrees(lat) - 2) / 24), 0, 1) ** 1
Dk = Dk * (1 - lens) + HP * lens
Dk = cv2.GaussianBlur(Dk.astype(np.float32), (5, 5), 1.0)
fade = np.clip((np.radians(62) - lat) / np.radians(8), 0, 1) * np.clip((lat - np.radians(-74)) / np.radians(8), 0, 1)
Rn = F + Dk * fade
np.save('R_new.npy', Rn); np.save('seam_map.npy', cv2.GaussianBlur(seam.astype(np.float32), (5, 5), 1.0)); np.save('lens_hp.npy', (HP * lens).astype(np.float32))
lo = C0 - 0.35; hi = C0 + 0.35; hi[1] = SPLIT + 0.02
g = [np.arange(lo[k], hi[k] + H, H) for k in range(3)]
X, Y, Z = np.meshgrid(*g, indexing='ij'); q = np.stack([X, Y, Z], -1) - C0
r, iy, ix = sph(q); ball = r <= Rn[iy, ix]
# cap: rounded square in plan (superellipse, exponent 4), from the ball up to y 0.165 with a 0.02 rounded top edge
cx, cz, ax, az = -0.0055, -0.010, 0.0825, 0.094
se = (np.abs((X - cx) / ax) ** 4 + np.abs((Z - cz) / az) ** 4) ** 0.25
top = 0.165; rr = 0.022
d_side = (se - 1) * min(ax, az); d_top = Y - top
inside_cap = np.where((d_side > -rr) & (d_top > -rr), np.hypot(np.maximum(d_side + rr, 0), np.maximum(d_top + rr, 0)) <= rr, (d_side <= 0) & (d_top <= 0))
cap = inside_cap & (Y > 0.0)
solid = (ball | cap) & (Y < SPLIT)
f = ndimage.gaussian_filter(solid.astype(np.float32), SIGMA / H)
v, fc, _, _ = measure.marching_cubes(f, 0.5, spacing=(H, H, H)); v += lo
keep = v[fc].mean(1)[:, 1] < SPLIT - 0.002; fc = fc[keep]
u = np.unique(fc); remap = -np.ones(len(v), np.int64); remap[u] = np.arange(len(u)); v = v[u]; fc = remap[fc]
tag = 'rb'
print('verts', len(v), 'faces', len(fc), 'bbox', v.min(0).round(3), v.max(0).round(3))
np.save(f'body_v_{tag}.npy', v.astype(np.float32)); np.save(f'body_f_{tag}.npy', fc.astype(np.int32))
