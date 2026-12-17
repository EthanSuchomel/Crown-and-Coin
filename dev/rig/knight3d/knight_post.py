# Robot Knight: Blender renders -> game sheets (same smooth look as the other 3D units). 12 frames: 0 stand | 1-8 march |
# 9 wind-up | 10 swing (the hit) | 11 follow-through. Blue as modelled; Red with the blue swapped to red. Also the march stride.




import sys, os, json, numpy as np
from PIL import Image
V = os.environ.get('V', 'v6_'); N = int(os.environ.get('N', '12')); RUN_N = int(os.environ.get('RUN_N', '8'))
R = '/mnt/user-data/uploads/CrownAndCoin-Godot/art3d/knight3d/renders/' + V + 'f_%02d.png'
OUT = sys.argv[1] if len(sys.argv) > 1 else 'out'; os.makedirs(OUT, exist_ok=True)
K = 2; OUTLINE = (10, 10, 6)
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'tank3d', 'tank_post_lib.py')).read())
MIRROR = os.environ.get('MIRROR', '0') == '1'   # v5 is filmed from the sword side again (front to the right): no mirror (v3/v4 used MIRROR=1)
RAW = [np.array(Image.open(R % i).convert('RGBA'))[:, ::-1] if MIRROR else np.array(Image.open(R % i).convert('RGBA')) for i in range(N)]
H, W = RAW[0].shape[:2]; al = np.zeros((H, W), bool)
for a in RAW: al |= a[..., 3] > 0
ys, xs = np.nonzero(al); m = 4 * K
x0, x1, y0, y1 = max(0, xs.min() - m), min(W, xs.max() + 1 + m), max(0, ys.min() - m), min(H, ys.max() + 1 + m)
x0 = max(0, x0 - (x1 - x0) % K); y0 = max(0, y0 - (y1 - y0) % K); size = ((x1 - x0) // K, (y1 - y0) // K)
F = [post(a[y0:y1, x0:x1], size) for a in RAW]
def to_red(a):
    o = a.copy(); f = a[..., :3].astype(np.int32); r, g, b = f[..., 0], f[..., 1], f[..., 2]
    m = (a[..., 3] > 0) & (b > 140) & (b - r > 70) & (b > g)   # only the bright glowing blue (the armour is navy)
    o[m, 0] = b[m]; o[m, 2] = r[m]; o[m, 1] = np.clip(g[m] * 0.15, 0, 255).astype(np.uint8); return o
for team, fr in (('blue', F), ('red', [to_red(f) for f in F])):
    Image.fromarray(np.concatenate(fr, 1)).save(f'{OUT}/knight3d_{team}.png')
STRIDE = float(os.environ.get('STRIDE', '0.40')); RES, ORTHO = float(os.environ.get('RES', '640')), float(os.environ.get('ORTHO', '1.24'))
px_per_unit = RES / ORTHO * np.cos(np.radians(12)) / K
a0 = F[0][..., 3] > 0; yy, xx = np.nonzero(a0)
meta = {'frames': N, 'runFrames': RUN_N, 'frame': [int(size[0]), int(size[1])], 'stridePx': round(STRIDE * px_per_unit, 2), 'strideFrac': round(STRIDE * px_per_unit / size[0], 4),
        'standBox': [int(xx.min()), int(yy.min()), int(xx.max()), int(yy.max())], 'crop': [int(x0), int(y0), int(x1), int(y1)]}
json.dump(meta, open(f'{OUT}/knight3d_meta.json', 'w')); print(meta)
