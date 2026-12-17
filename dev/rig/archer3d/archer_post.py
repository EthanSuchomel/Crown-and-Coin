# Robot Archer: Blender renders -> game sheets (same smooth look as the other 3D units). 12 frames, the game's layout:
# 0 standing | 1-8 run | 9-17 attack (v3): 9 both arms bent | 10-13 near arm straightens, fires (11), flash fades (12),
# bends back | 14-17 the far arm the same (fires on 15).
# Body colours matched to the drawn Archer (brightness spread quantile by quantile, tint toward the drawing's), the
# model's blue joint lights left alone. Red: the blue lights swapped to red. Also the muzzles and the run stride.
import sys, os, json, numpy as np, cv2
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__))
V = os.environ.get('V', 'v5_'); N = 18; RUN_N = 8
R = '/mnt/user-data/uploads/CrownAndCoin-Godot/art3d/archer3d/renders/' + V + 'f_%02d.png'
OUT = sys.argv[1] if len(sys.argv) > 1 else 'out'; os.makedirs(OUT, exist_ok=True)
K = 2; OUTLINE = (10, 10, 6)
exec(open(os.path.join(HERE, '..', 'tank3d', 'tank_post_lib.py')).read())
PROBES = json.load(open(os.path.join(HERE, 'probes.json')))      # Blender's result: per frame [near muzzle, far muzzle, ground 0, ground + one stride]
RAW = [np.array(Image.open(R % i).convert('RGBA')) for i in range(N)]
H, W = RAW[0].shape[:2]; al = np.zeros((H, W), bool)
for a in RAW: al |= a[..., 3] > 0
ys, xs = np.nonzero(al); m = 8 * K
x0, x1, y0, y1 = max(0, xs.min() - m), min(W, xs.max() + 1 + m), max(0, ys.min() - m), min(H, ys.max() + 1 + m)
x0 = max(0, x0 - (x1 - x0) % K); y0 = max(0, y0 - (y1 - y0) % K); size = ((x1 - x0) // K, (y1 - y0) // K)
def smooth(a):   # the model's texture is speckled; the drawn Archer is smooth gloss black: an edge-keeping blur first
    o = a.copy(); o[..., :3] = cv2.bilateralFilter(np.ascontiguousarray(a[..., :3]), 9, 28, 6); return o
F = [post(a[y0:y1, x0:x1], size) for a in RAW]   # v2: no blur (the render is smooth; the speckle came from the colour match)
fx = lambda p: ((p[0] * W - x0) / K, (p[1] * H - y0) / K)          # probe (render fraction) -> sheet pixels
def lights(a):   # the model's glowing blue lights
    f = a[..., :3].astype(np.int32); return (a[..., 3] > 0) & (f[..., 2] > 120) & (f[..., 2] - f[..., 0] > 45) & (f[..., 2] > f[..., 1])
def lab_of(a): return cv2.cvtColor(np.ascontiguousarray(a[..., :3]).reshape(-1, 1, 3), cv2.COLOR_RGB2LAB).reshape(a.shape[:2] + (3,)).astype(np.float32)
REF = np.array(Image.open(os.path.join(HERE, 'old', 'archer_blue.png')).convert('RGBA'))[:, :144]
rl = lab_of(REF)[(REF[..., 3] > 200) & ~lights(REF)]
nl = lab_of(F[0])[(F[0][..., 3] > 200) & ~lights(F[0])]
q = np.linspace(0, 100, 257); LUT = np.interp(np.arange(256), np.percentile(nl[:, 0], q), np.percentile(rl[:, 0], q))
bins = np.linspace(0, 255, 17); AB = []
for lo, hi in zip(bins[:-1], bins[1:]):
    s_ = (rl[:, 0] >= lo) & (rl[:, 0] < hi); AB.append(rl[s_, 1:].mean(0) if s_.sum() > 30 else np.array([128.0, 126.0]))
AB = np.array(AB); bc = (bins[:-1] + bins[1:]) / 2
def match_old(a):
    lab = lab_of(a); m = (a[..., 3] > 0) & ~lights(a); L2 = LUT[np.clip(lab[..., 0], 0, 255).astype(np.uint8)]
    out = np.stack([L2, 0.35 * lab[..., 1] + 0.65 * np.interp(L2, bc, AB[:, 0]), 0.35 * lab[..., 2] + 0.65 * np.interp(L2, bc, AB[:, 1])], 2)
    rgb = cv2.cvtColor(np.clip(out, 0, 255).astype(np.uint8).reshape(-1, 1, 3), cv2.COLOR_LAB2RGB).reshape(a.shape[:2] + (3,))
    o = a.copy(); o[m, :3] = rgb[m]; return o
# v2 (Ethan: "Why does the texture look like that?"): no colour match. The model is near-flat matte black, and stretching
# its faint shading to the drawn Archer's light-to-dark spread blew tiny texture differences up into blotches.
# the joint lights read paler than the drawn Archer's: richer and a touch brighter, like its glowing blue rings
def vivid(a):
    o = a.copy(); m = lights(a)
    if not m.any(): return o
    hsv = cv2.cvtColor(np.ascontiguousarray(a[..., :3]).reshape(-1, 1, 3), cv2.COLOR_RGB2HSV).reshape(a.shape[:2] + (3,)).astype(np.float32)
    hsv[..., 1] = np.clip(hsv[..., 1] * 1.6 + 20, 0, 255); hsv[..., 2] = np.clip(hsv[..., 2] * 1.12, 0, 255)
    rgb = cv2.cvtColor(hsv.astype(np.uint8).reshape(-1, 1, 3), cv2.COLOR_HSV2RGB).reshape(a.shape[:2] + (3,)); o[m, :3] = rgb[m]; return o
F = [vivid(f) for f in F]
def gloss(a):   # deeper, slightly cool blacks like the drawn Archer's, keeping the lit edges
    o = a.copy(); m = (a[..., 3] > 0) & ~lights(a); f = a[..., :3].astype(np.float32) / 255
    g = f ** 1.3 * np.array([0.96, 0.99, 1.08]); o[m, :3] = np.clip(g[m] * 255 + 0.5, 0, 255).astype(np.uint8); return o
if V < 'v4_': F = [gloss(f) for f in F]   # v4 has the Longbow's finish from the render itself
def to_red(a):
    o = a.copy(); f = a[..., :3].astype(np.int32); m = lights(a)
    o[m, 0] = f[m, 2]; o[m, 2] = f[m, 0]; o[m, 1] = np.clip(f[m, 1] * 0.15, 0, 255).astype(np.uint8); return o
# muzzle flashes (as the drawn Longbow's: a white-hot core in a soft team-coloured halo), big on 8, fading on 9
SC = (y1 - y0) / K / 154 * 0.95                                    # this sheet's size against the drawn 154-px frame
SHOTS = {11: (0, 1.15, 1.0), 12: (0, 0.75, 0.7), 15: (1, 1.15, 1.0), 16: (1, 0.75, 0.7)}   # frame: (muzzle, size, strength)
def flash(a, i, team):
    if i not in SHOTS: return a
    mi, s, k = SHOTS[i]; o = a.astype(np.float32) / 255; h_, w_ = o.shape[:2]; yy, xx = np.mgrid[0:h_, 0:w_]
    halo = np.array([90, 200, 255]) / 255 if team == 'blue' else np.array([255, 110, 80]) / 255
    for p in [PROBES[i][mi]]:
        cx, cy = fx(p); r2 = (xx - cx) ** 2 + (yy - cy) ** 2
        g = np.exp(-r2 / (2 * (6.0 * SC * s) ** 2)) * 0.95 * k; c = np.exp(-r2 / (2 * (2.1 * SC * s) ** 2)) * k
        col = o[..., :3] * o[..., 3:4]; al_ = o[..., 3:4]
        col = col * (1 - g[..., None]) + halo * g[..., None]; al_ = al_ + g[..., None] * (1 - al_)
        col = col * (1 - c[..., None]) + np.array([0.93, 0.98, 1.0]) * c[..., None]; al_ = al_ + c[..., None] * (1 - al_)
        o = np.concatenate([col / np.maximum(al_, 1e-4), al_], 2)
    return (np.clip(o, 0, 1) * 255 + 0.5).astype(np.uint8)
for team in ('blue', 'red'):
    fr = [flash(f if team == 'blue' else to_red(f), i, team) for i, f in enumerate(F)]
    Image.fromarray(np.concatenate(fr, 1)).save(f'{OUT}/archer3d_{team}.png')
stride_px = abs(fx(PROBES[0][3])[0] - fx(PROBES[0][2])[0])
mz = [[round(fx(p)[0] / size[0], 4), round(fx(p)[1] / size[1], 4)] for p in (PROBES[11][0], PROBES[15][1])]   # where each shot leaves
a0 = F[0][..., 3] > 0; yy, xx = np.nonzero(a0)
meta = {'frames': N, 'runFrames': RUN_N, 'frame': [int(size[0]), int(size[1])], 'stridePx': round(stride_px, 2), 'strideFrac': round(stride_px / size[0], 4),
        'atkFrames': 9, 'shotFrames': [11, 15], 'muzzles': mz, 'standBox': [int(xx.min()), int(yy.min()), int(xx.max()), int(yy.max())], 'crop': [int(x0), int(y0), int(x1), int(y1)]}
json.dump(meta, open(f'{OUT}/archer3d_meta.json', 'w')); print(meta)
