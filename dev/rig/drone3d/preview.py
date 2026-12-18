# quick look: drawn frame vs the new render's frame 0 (and a strike frame), through the same post, side by side
import sys, numpy as np, cv2
from PIL import Image
K = 3; OUTLINE = (10, 10, 6)
exec(open('../tank3d/tank_post_lib.py').read())
R = '/mnt/user-data/uploads/CrownAndCoin-Godot/art3d/drone3d/renders/'
pfx = sys.argv[1]; crop = (16, 0, 623, 611); x0, y0, x1, y1 = crop; size = ((x1 - x0) // K, (y1 - y0) // K)
def comp(x, s):
    x = cv2.resize(x, None, fx=s, fy=s, interpolation=cv2.INTER_NEAREST); al = x[..., 3:] / 255.
    bg = np.full(x.shape[:2] + (3,), (55, 99, 42), np.uint8); return (x[..., :3] * al + bg * (1 - al)).astype(np.uint8)
o = np.array(Image.open('old/drone_blue.png').convert('RGBA'))
ims = [comp(o[:, 0:101], 4)]
for f in sys.argv[2:]:
    a = np.array(Image.open(R + f'{pfx}f_{int(f):02d}.png').convert('RGBA'))[y0:y1, x0:x1]; ims.append(comp(post(a, size), 2))
h = max(i.shape[0] for i in ims); row = np.hstack([np.pad(i, ((0, h - i.shape[0]), (0, 10), (0, 0))) for i in ims])
cv2.imwrite('/tmp/prev.png', cv2.cvtColor(row, cv2.COLOR_RGB2BGR))
b = post(np.array(Image.open(R + f'{pfx}f_00.png').convert('RGBA'))[y0:y1, x0:x1], size)
f_ = b[..., :3].astype(int); m = b[..., 3] > 200; lt = (f_[..., 2] > 120) & (f_[..., 2] - f_[..., 0] > 45); q = f_[m & ~lt]; L = q.mean(1)
print('new pcts', [tuple(np.round(q[np.abs(L - np.percentile(L, p)) < 3].mean(0)).astype(int)) for p in (5, 25, 50, 75, 90, 97)])
