# the folded wing's place, taken 1:1 from the drawn Griffin's standing frame: its outline (traced on the drawn frame laid
# over the 3D model in the game camera, ov2.png pixels) is laid onto the near side of the 3D body. Writes fold_grid.npz:
# for a grid of (u = along the wing, shoulder 0 -> tip 1; t = across it, top 0 -> bottom 1) the rest-pose model point on
# the body's near side, plus the outward direction.
import numpy as np, cv2
from cam import camrot
from rig_g import wing_w
hmin, vmax, S, PAD = np.load('/tmp/ov_map.npy')[:4]
def to_cam(cx, cy): rx, ry = cx + 100 - PAD, cy + 150 - PAD; return (rx - 20) / S + hmin, vmax - (ry - 20) / S
TOP = [(492, 108), (440, 110), (400, 117), (360, 127), (330, 140), (290, 160), (245, 188)]
BOT = [(488, 205), (440, 212), (400, 215), (360, 215), (330, 212), (290, 203), (245, 188)]
top = np.array([to_cam(*p) for p in TOP]); bot = np.array([to_cam(*p) for p in BOT])
h0, h1 = top[0, 0], top[-1, 0]
P = np.load('grif_P.npy').astype(np.float64); R = camrot(30, 10); A = P @ R.T
m = (wing_w(P, 'n') < 0.02) & (wing_w(P, 'f') < 0.02) & (P[:, 2] < 0.23) & (P[:, 1] > -0.26) & (P[:, 0] < 0.02)
B = 0.004; hh = np.arange(h1 - 0.05, h0 + 0.05, B); vv = np.arange(-0.3, 0.05, B)
D = np.full((len(vv), len(hh)), np.nan)
ih = np.floor((A[m, 2] - hh[0]) / B).astype(int); iv = np.floor((A[m, 1] - vv[0]) / B).astype(int); dep = A[m, 0]
ok = (ih >= 0) & (ih < len(hh)) & (iv >= 0) & (iv < len(vv))
for a, b, d in zip(iv[ok], ih[ok], dep[ok]):
    if not d >= D[a, b]: D[a, b] = d
# fill the holes from the nearest filled bin, then smooth: the wing lies on the body's general surface, not every feather
known = ~np.isnan(D); from scipy import ndimage
_, (ia, ib) = ndimage.distance_transform_edt(~known, return_indices=True); D = D[ia, ib]
D = ndimage.median_filter(D, 7); D = ndimage.gaussian_filter(D, 3)
NU, NT = 64, 24; us = np.linspace(0, 1, NU); ts = np.linspace(0, 1, NT)
G = np.zeros((NU, NT, 3)); OUT = R.T @ np.array([-1.0, 0, 0])
for i, u in enumerate(us):
    h = h0 + (h1 - h0) * u; vt = np.interp(-h, -top[:, 0], top[:, 1]); vb = np.interp(-h, -bot[:, 0], bot[:, 1])
    for j, t in enumerate(ts):
        v = vt + (vb - vt) * t
        d = ndimage.map_coordinates(D, [[(v - vv[0]) / B], [(h - hh[0]) / B]], order=1, mode='nearest')[0]
        G[i, j] = R.T @ np.array([d, v, h])
np.savez('fold_grid.npz', G=G, out=OUT)
print('front top', G[0, 0].round(3), 'front bottom', G[0, -1].round(3), 'tip', G[-1, 0].round(3))
