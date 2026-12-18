# Minotaur: Blender renders (both teams rendered, the cloth recoloured in the material) -> game sheets, 23 frames:
# 0 stand | 1-16 walk | 17-22 hammer slam (the hammer hits the ground on 20). Outline on the 2x render, scaled down, sharpened
# (tank3d/tank_post_lib.py). Also the walk stride on the sheet, the ground line and where the fists land.
import sys, os, json, numpy as np
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__))
V = os.environ.get('V', 'v1_'); RUN_N, SHOT_N = 16, 6; N = 1 + RUN_N + SHOT_N; ATK = 1 + RUN_N; HIT = ATK + 3
RD = os.environ.get('RD', '/mnt/user-data/uploads/CrownAndCoin-Godot/art3d/minotaur3d/renders/'); R = RD + V + '{t}_%02d.png'
OUT = sys.argv[1] if len(sys.argv) > 1 else 'out'; os.makedirs(OUT, exist_ok=True)
K = 2; OUTLINE = (10, 10, 6)
exec(open(os.environ.get('POSTLIB', '/home/claude/crown-and-coin/dev/rig/tank3d/tank_post_lib.py')).read())
PROBE = json.load(open(RD + V + 'probes.json'))       # per frame: [ground 0, ground +walk stride, (same), the bottom of the hammer head]
import cv2
def fill_holes(a):
    """see-through gaps inside the body (where the model's fused hands pulled away and nothing was modelled behind
    them) are filled from the colours around them; the real background, joined to the image edge, is left alone"""
    op = (a[..., 3] > 0).astype(np.uint8); ff = 1 - op; h, w = op.shape; mask = np.zeros((h + 2, w + 2), np.uint8)
    out = ff.copy(); cv2.floodFill(out, mask, (0, 0), 2); holes = (out == 1)
    n, lab, st, _ = cv2.connectedComponentsWithStats(holes.astype(np.uint8)); keep = np.zeros_like(holes)
    for k in range(1, n):
        if st[k, cv2.CC_STAT_AREA] <= 4000: keep |= lab == k
    if not keep.any(): return a
    rgb = cv2.inpaint(np.ascontiguousarray(a[..., :3]), keep.astype(np.uint8), 4, cv2.INPAINT_TELEA)
    a = a.copy(); a[keep, :3] = rgb[keep]; a[keep, 3] = 255; return a
RAW = {t: [fill_holes(np.array(Image.open(R.format(t=t) % i).convert('RGBA'))) for i in range(N)] for t in ('blue', 'red')}
H, W = RAW['blue'][0].shape[:2]; al = np.zeros((H, W), bool)
for t in RAW:
    for a in RAW[t]: al |= a[..., 3] > 0
ys, xs = np.nonzero(al); m = 6 * K
x0, x1, y0, y1 = max(0, xs.min() - m), min(W, xs.max() + 1 + m), max(0, ys.min() - m), min(H, ys.max() + 1 + m)
x0 = max(0, x0 - (x1 - x0) % K); y0 = max(0, y0 - (y1 - y0) % K); size = ((x1 - x0) // K, (y1 - y0) // K)
fx = lambda p: ((p[0] * W - x0) / K, (p[1] * H - y0) / K)
for t in RAW:
    fr = [post(a[y0:y1, x0:x1], size) for a in RAW[t]]
    Image.fromarray(np.concatenate(fr, 1)).save(f'{OUT}/minotaur3d_{t}.png')
    if t == 'blue': F0 = fr[0]
g0, gw = fx(PROBE[0][0]), fx(PROBE[0][1]); fist = fx(PROBE[HIT][3])   # where the near fist hits the ground
a0 = F0[..., 3] > 0; yy, xx = np.nonzero(a0)
meta = {'frames': N, 'runFrames': RUN_N, 'frame': [int(size[0]), int(size[1])],
        'strideFrac': round(abs(gw[0] - g0[0]) / size[0] * float(os.environ.get('STRIDE_SCALE', 1)), 4),   # renders probed a 0.22 stride
        'ground': round(g0[1] / size[1], 4), 'atkFrames': ATK, 'atkN': SHOT_N, 'hitFrame': HIT,
        'hitAt': [round(fist[0] / size[0], 4), round(fist[1] / size[1], 4)],
        'standBox': [int(xx.min()), int(yy.min()), int(xx.max()), int(yy.max())], 'crop': [int(x0), int(y0), int(x1), int(y1)]}
json.dump(meta, open(f'{OUT}/minotaur3d_meta.json', 'w')); print(meta)
