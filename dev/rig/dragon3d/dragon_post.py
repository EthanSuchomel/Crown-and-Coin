# Griffin: Blender renders (both teams rendered, the purple feathers recoloured in the material) -> the game's three
# sheets, 24 slots each: hover (one wing beat, 24 frames), soar (the glide, 24 frames) and walk (0 standing with the wings
# folded, 1-16 the walk; 17-23 empty). Outline on the 2x render, scaled down, sharpened (tank3d/tank_post_lib.py). One crop
# for all three, so the Griffin keeps its size and place when it switches sheet. Also the walk stride, the ground line
# (standing) and the beak tip (standing) for the screech.
import sys, os, json, numpy as np
from PIL import Image
V = os.environ.get('V', 'g1_'); N = 97; SHEETS = {'hover': range(0, 24), 'soar': range(24, 48), 'breath': range(48, 64), 'walk': range(64, 81), 'swipe': range(81, 97)}; STAND = 64
RD = os.environ.get('RD', '/mnt/user-data/uploads/CrownAndCoin-Godot/art3d/dragon3d/renders/'); R = RD + V + '{t}_%02d.png'
OUT = sys.argv[1] if len(sys.argv) > 1 else 'out'; os.makedirs(OUT, exist_ok=True)
K = 2; OUTLINE = (10, 10, 6)
exec(open(os.environ.get('POSTLIB', '/home/claude/crown-and-coin/dev/rig/tank3d/tank_post_lib.py')).read())
PROBE = json.load(open(RD + V + 'probes.json'))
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
    for nm, rg in SHEETS.items():
        row = [fr[i] for i in rg] + [np.zeros_like(fr[0])] * (24 - len(rg))
        Image.fromarray(np.concatenate(row, 1)).save(f'{OUT}/dragon3d_{nm}_{t}.png')
g0, gw = fx(PROBE[STAND][0]), fx(PROBE[STAND][1]); beak = fx(PROBE[STAND][3])
meta = {'frame': [int(size[0]), int(size[1])], 'slots': 24, 'walkN': 16,
        'strideFrac': round(abs(gw[0] - g0[0]) / size[0], 4), 'ground': round(g0[1] / size[1], 4),
        'beak': [round(beak[0] / size[0], 4), round(beak[1] / size[1], 4)], 'crop': [int(x0), int(y0), int(x1), int(y1)],
        # where the mouth is in each fire-breath frame (fractions of the frame), for the flames
        'mouth': [[round(fx(PROBE[i][3])[0] / size[0], 4), round(fx(PROBE[i][3])[1] / size[1], 4)] for i in SHEETS['breath']]}
json.dump(meta, open(f'{OUT}/dragon3d_meta.json', 'w')); print(meta)
