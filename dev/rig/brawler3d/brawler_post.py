# Robot Brawler: Blender renders (v1_f_00..16, 480x480, ortho 0.95) -> game sheets, same smooth look as the other 3D units.
# v2 (19 frames): 0 stand | 1-12 run | 13-15 near-arm cross | 16-18 far-arm jab (v1 had 17: 10 run frames). The model's glow is blue: Blue's as modelled,
# Red's with the blue swapped to red. Also works out the run's stride on the sheet (the planted foot moves back STRIDE
# model units per run cycle), so the game can move it exactly as fast as its feet push.
import sys, os, json, numpy as np
from PIL import Image
V = os.environ.get('V', 'v4_'); N = int(os.environ.get('N', '19')); RUN_N = int(os.environ.get('RUN_N', '12'))
R = '/mnt/user-data/uploads/CrownAndCoin-Godot/art3d/brawler3d/renders/' + V + 'f_%02d.png'
OUT = sys.argv[1] if len(sys.argv) > 1 else 'out'; os.makedirs(OUT, exist_ok=True)
K = 2; OUTLINE = (10, 10, 6)
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'tank3d', 'tank_post_lib.py')).read())
RAW = [np.array(Image.open(R % i).convert('RGBA')) for i in range(N)]
H, W = RAW[0].shape[:2]; al = np.zeros((H, W), bool)
for a in RAW: al |= a[..., 3] > 0
ys, xs = np.nonzero(al); m = 4 * K
x0, x1, y0, y1 = max(0, xs.min() - m), min(W, xs.max() + 1 + m), max(0, ys.min() - m), min(H, ys.max() + 1 + m)
x0 = max(0, x0 - (x1 - x0) % K); y0 = max(0, y0 - (y1 - y0) % K); size = ((x1 - x0) // K, (y1 - y0) // K)
F = [post(a[y0:y1, x0:x1], size) for a in RAW]
def to_red(a):
    o = a.copy(); f = a[..., :3].astype(np.int32); r, g, b = f[..., 0], f[..., 1], f[..., 2]
    m = (a[..., 3] > 0) & (b > 50) & (b > 1.3 * r) & (b > 1.05 * g)
    o[m, 0] = b[m]; o[m, 2] = r[m]; o[m, 1] = np.clip(g[m] * 0.15, 0, 255).astype(np.uint8); return o
for team, fr in (('blue', F), ('red', [to_red(f) for f in F])):
    Image.fromarray(np.concatenate(fr, 1)).save(f'{OUT}/brawler3d_{team}.png')
STRIDE = float(os.environ.get('STRIDE', '0.66')); RES, ORTHO = float(os.environ.get('RES', '500')), float(os.environ.get('ORTHO', '1.0'))
px_per_unit = RES / ORTHO * np.cos(np.radians(12)) / K
a0 = F[0][..., 3] > 0; yy, xx = np.nonzero(a0)
meta = {'frames': N, 'runFrames': RUN_N, 'frame': [int(size[0]), int(size[1])], 'stridePx': round(STRIDE * px_per_unit, 2), 'strideFrac': round(STRIDE * px_per_unit / size[0], 4),
        'standBox': [int(xx.min()), int(yy.min()), int(xx.max()), int(yy.max())], 'crop': [int(x0), int(y0), int(x1), int(y1)]}
json.dump(meta, open(f'{OUT}/brawler3d_meta.json', 'w')); print(meta)
