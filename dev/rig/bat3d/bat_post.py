# Bats: Blender renders (both teams, the armour recoloured in the material) -> game sheets, 24 frames:
# 0-15 wingbeat (starting wings up) | 16-23 attack (the bite on 19). Outline on the 2x render, scaled down, sharpened
# (tank3d/tank_post_lib.py). Also each frame's body centre and the mouth at the bite.
import sys, os, json, numpy as np
from PIL import Image
V, NAME = sys.argv[1], sys.argv[2]; OUT = sys.argv[3] if len(sys.argv) > 3 else 'out'; os.makedirs(OUT, exist_ok=True)
FLY_N, ATK_N = 16, 8; N = FLY_N + ATK_N; ATK = FLY_N; HIT = ATK + 3
RD = os.environ.get('RD', '/mnt/user-data/uploads/CrownAndCoin-Godot/art3d/bat3d/renders/'); R = RD + V + '{t}_%02d.png'
K = 2; OUTLINE = (10, 10, 6)
exec(open(os.environ.get('POSTLIB', '/home/claude/crown-and-coin/dev/rig/tank3d/tank_post_lib.py')).read())
PROBE = json.load(open(RD + V + 'probes.json'))       # per frame: [body centre, mouth]
RAW = {t: [np.array(Image.open(R.format(t=t) % i).convert('RGBA')) for i in range(N)] for t in ('blue', 'red')}
H, W = RAW['blue'][0].shape[:2]; al = np.zeros((H, W), bool)
for t in RAW:
    for a in RAW[t]: al |= a[..., 3] > 0
ys, xs = np.nonzero(al); m = 6 * K
x0, x1, y0, y1 = max(0, xs.min() - m), min(W, xs.max() + 1 + m), max(0, ys.min() - m), min(H, ys.max() + 1 + m)
x0 = max(0, x0 - (x1 - x0) % K); y0 = max(0, y0 - (y1 - y0) % K); size = ((x1 - x0) // K, (y1 - y0) // K)
fx = lambda p: ((p[0] * W - x0) / K / size[0], (p[1] * H - y0) / K / size[1])
for t in RAW:
    fr = [post(a[y0:y1, x0:x1], size) for a in RAW[t]]
    Image.fromarray(np.concatenate(fr, 1)).save(f'{OUT}/{NAME}_{t}.png')
body = [[round(v, 4) for v in fx(p[0])] for p in PROBE]; mouth = [round(v, 4) for v in fx(PROBE[HIT][1])]
meta = {'frames': N, 'flyFrames': FLY_N, 'atkFrames': ATK, 'atkN': ATK_N, 'hitFrame': HIT, 'frame': [int(size[0]), int(size[1])],
        'body': body, 'center': body[0], 'hitAt': mouth, 'crop': [int(x0), int(y0), int(x1), int(y1)]}
json.dump(meta, open(f'{OUT}/{NAME}_meta.json', 'w')); print(NAME, meta['frame'], 'center', meta['center'], 'hit', mouth)
