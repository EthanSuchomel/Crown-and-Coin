# fit the neutral castle's footprint into the board hex: hexfit.py DIR PNG JSON -> prints units per px and the hex centre in px
import sys, json, numpy as np, cv2
d, png, js = sys.argv[1:4]; j = json.load(open(js)); im = cv2.imread(png, cv2.IMREAD_UNCHANGED)
P = np.fromfile(d + '/P.f32', np.float32).reshape(-1, 3); gy = j['gy']
p = np.radians(j['pitch']); r = np.array([1, 0, 0]); u = np.array([0, np.cos(p), -np.sin(p)])
F = P[P[:, 1] < gy + 0.03]
fx = j['W'] / 2 + (F @ r - j['cx']) * j['scale'] - j['x0']; fy = j['H'] / 2 - (F @ u - j['cy']) * j['scale'] - j['y0']
foot = np.zeros(im.shape[:2], np.uint8)
for x, y in zip(fx.astype(int), fy.astype(int)):
    if 0 <= x < foot.shape[1] and 0 <= y < foot.shape[0]: foot[y, x] = 255
foot = cv2.morphologyEx(foot, cv2.MORPH_CLOSE, np.ones((9, 9), np.uint8))
ys, xs = np.where(foot > 0); pts = np.stack([xs, ys], 1).astype(np.float32)
def inside(cx, cy, R):   # pointy-top hex of circumradius R
    dx, dy = np.abs(pts[:, 0] - cx), np.abs(pts[:, 1] - cy)
    return (dx <= R * np.sqrt(3) / 2) & (dy <= R - dx / np.sqrt(3))
best = None
c0x, c0y = (xs.min() + xs.max()) / 2, (ys.min() + ys.max()) / 2
for R in np.arange(150, 400, 1.0):
    ok = None
    for ox in np.arange(-12, 13, 2):
        for oy in np.arange(-16, 17, 2):
            f = inside(c0x + ox, c0y + oy, R).mean()
            if f >= 0.995 and (ok is None or f > ok[0]): ok = (f, c0x + ox, c0y + oy)
    if ok: best = (R, ok[1], ok[2], ok[0]); break
print(json.dumps({'R_px': best[0], 'cx': best[1], 'cy': best[2], 'inside': best[3], 'foot_bbox': [int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())]}))
cv2.imwrite(png[:-4] + '_foot.png', foot)
