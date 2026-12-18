# Palaeoloxodon: Blender renders (both teams rendered, the cloth recoloured in the material) -> game sheets, 29 frames:
# 0 stand | 1-16 walk | 17-22 stomp (impact 20) | 23-28 tusk toss (impact 26) | 29-33 War Trumpet (31 = the trumpet).
# (v1/v2: 25 frames, 12 walk; v3-v5: 29 frames, no trumpet.) Outline on the 2x render, scaled down,
# sharpened (tank3d/tank_post_lib.py). Also the walk stride on the sheet and the ground line.
import sys, os, json, numpy as np
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__))
V = os.environ.get('V', 'v3_'); RUN_N = int(os.environ.get('RUN_N', 16)); TR_N = int(os.environ.get('TR_N', 5)); N = 1 + RUN_N + 12 + TR_N; ATK, ATK2, TRUMP = 1 + RUN_N, 7 + RUN_N, 13 + RUN_N
R = '/mnt/user-data/uploads/CrownAndCoin-Godot/art3d/eleph3d/renders/' + V + '{t}_%02d.png'
OUT = sys.argv[1] if len(sys.argv) > 1 else 'out'; os.makedirs(OUT, exist_ok=True)
K = 2; OUTLINE = (10, 10, 6)
exec(open(os.path.join(HERE, '..', 'tank3d', 'tank_post_lib.py')).read())
PROBE = json.load(open(os.path.join(HERE, 'probes.json')))            # [ground at 0, ground one stride ahead] (render fractions)
RAW = {t: [np.array(Image.open(R.format(t=t) % i).convert('RGBA')) for i in range(N)] for t in ('blue', 'red')}
H, W = RAW['blue'][0].shape[:2]; al = np.zeros((H, W), bool)
for t in RAW:
    for a in RAW[t]: al |= a[..., 3] > 0
ys, xs = np.nonzero(al); m = 6 * K
x0, x1, y0, y1 = max(0, xs.min() - m), min(W, xs.max() + 1 + m), max(0, ys.min() - m), min(H, ys.max() + 1 + m)
x0 = max(0, x0 - (x1 - x0) % K); y0 = max(0, y0 - (y1 - y0) % K); size = ((x1 - x0) // K, (y1 - y0) // K)
fx = lambda p: ((p[0] * W - x0) / K, (p[1] * H - y0) / K)
for t in RAW:
    fr = [post(a[y0:y1, x0:x1], size) for a in RAW[t]]
    Image.fromarray(np.concatenate(fr, 1)).save(f'{OUT}/eleph3d_{t}.png')
    if t == 'blue': F0 = fr[0]
g0, g1 = fx(PROBE[0]), fx(PROBE[1]); stride_px = abs(g1[0] - g0[0])
a0 = F0[..., 3] > 0; yy, xx = np.nonzero(a0)
meta = {'frames': N, 'runFrames': RUN_N, 'frame': [int(size[0]), int(size[1])], 'stridePx': round(stride_px, 2), 'strideFrac': round(stride_px / size[0], 4),
        'ground': round(g0[1] / size[1], 4), 'atkFrames': ATK, 'atk2Frames': ATK2, 'trumpetFrames': TRUMP if TR_N else None, 'trumpetN': TR_N, 'standBox': [int(xx.min()), int(yy.min()), int(xx.max()), int(yy.max())], 'crop': [int(x0), int(y0), int(x1), int(y1)]}
json.dump(meta, open(f'{OUT}/eleph3d_meta.json', 'w')); print(meta)
