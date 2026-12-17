# Robot Longbow: Blender renders -> game sheets (same smooth look as the other 3D units). 10 frames, the game's layout:
# 0 stand | 1-6 treads roll one link | 7 aimed | 8 firing (barrels kicked back, big muzzle flashes) | 9 flashes fading.
# Body colours matched to the drawn Longbow (as the Laser Tank: brightness spread quantile by quantile, tint toward the
# drawing's), the model's blue lights left alone. Red: the blue lights swapped to red. Also the muzzles and the tread stride.
import sys, os, json, numpy as np, cv2
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__))
V = os.environ.get('V', 'v2_'); N = 10; RUN_N = 6
R = '/mnt/user-data/uploads/CrownAndCoin-Godot/art3d/longbow3d/renders/' + V + 'f_%02d.png'
OUT = sys.argv[1] if len(sys.argv) > 1 else 'out'; os.makedirs(OUT, exist_ok=True)
K = 2; OUTLINE = (10, 10, 6)
exec(open(os.path.join(HERE, '..', 'tank3d', 'tank_post_lib.py')).read())
PROBES = json.load(open(os.path.join(HERE, 'probes.json')))      # Blender's result: per frame [near muzzle, far muzzle, link 0, link 1]
RAW = [np.array(Image.open(R % i).convert('RGBA')) for i in range(N)]
H, W = RAW[0].shape[:2]; al = np.zeros((H, W), bool)
for a in RAW: al |= a[..., 3] > 0
ys, xs = np.nonzero(al); m = 8 * K
x0, x1, y0, y1 = max(0, xs.min() - m), min(W, xs.max() + 1 + m), max(0, ys.min() - m), min(H, ys.max() + 1 + m)
x0 = max(0, x0 - (x1 - x0) % K); y0 = max(0, y0 - (y1 - y0) % K); size = ((x1 - x0) // K, (y1 - y0) // K)
F = [post(a[y0:y1, x0:x1], size) for a in RAW]
fx = lambda p: ((p[0] * W - x0) / K, (p[1] * H - y0) / K)          # probe (render fraction) -> sheet pixels
def lights(a):   # the model's glowing blue lights
    f = a[..., :3].astype(np.int32); return (a[..., 3] > 0) & (f[..., 2] > 140) & (f[..., 2] - f[..., 0] > 70) & (f[..., 2] > f[..., 1])
def lab_of(a): return cv2.cvtColor(np.ascontiguousarray(a[..., :3]).reshape(-1, 1, 3), cv2.COLOR_RGB2LAB).reshape(a.shape[:2] + (3,)).astype(np.float32)
REF = np.array(Image.open(os.path.join(HERE, 'old', 'longbow_blue.png')).convert('RGBA'))[:, :216]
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
F = [match_old(f) for f in F]
def to_red(a):
    o = a.copy(); f = a[..., :3].astype(np.int32); m = lights(a)
    o[m, 0] = f[m, 2]; o[m, 2] = f[m, 0]; o[m, 1] = np.clip(f[m, 1] * 0.15, 0, 255).astype(np.uint8); return o
# muzzle flashes (as the drawn Longbow's: a white-hot core in a soft team-coloured halo), big on 8, fading on 9
SC = (y1 - y0) / K / 187 * 0.95                                    # this sheet's size against the drawn 187-px frame
FLASH = {8: (1.25, 1.0), 9: (0.8, 0.75)}
def flash(a, i, team):
    if i not in FLASH: return a
    s, k = FLASH[i]; o = a.astype(np.float32) / 255; h_, w_ = o.shape[:2]; yy, xx = np.mgrid[0:h_, 0:w_]
    halo = np.array([90, 200, 255]) / 255 if team == 'blue' else np.array([255, 110, 80]) / 255
    for p in PROBES[i][:2]:
        cx, cy = fx(p); r2 = (xx - cx) ** 2 + (yy - cy) ** 2
        g = np.exp(-r2 / (2 * (6.0 * SC * s) ** 2)) * 0.95 * k; c = np.exp(-r2 / (2 * (2.1 * SC * s) ** 2)) * k
        col = o[..., :3] * o[..., 3:4]; al_ = o[..., 3:4]
        col = col * (1 - g[..., None]) + halo * g[..., None]; al_ = al_ + g[..., None] * (1 - al_)
        col = col * (1 - c[..., None]) + np.array([0.93, 0.98, 1.0]) * c[..., None]; al_ = al_ + c[..., None] * (1 - al_)
        o = np.concatenate([col / np.maximum(al_, 1e-4), al_], 2)
    return (np.clip(o, 0, 1) * 255 + 0.5).astype(np.uint8)
for team in ('blue', 'red'):
    fr = [flash(f if team == 'blue' else to_red(f), i, team) for i, f in enumerate(F)]
    Image.fromarray(np.concatenate(fr, 1)).save(f'{OUT}/longbow3d_{team}.png')
link_px = abs(fx(PROBES[0][3])[0] - fx(PROBES[0][2])[0])
mz = [[round(fx(p)[0] / size[0], 4), round(fx(p)[1] / size[1], 4)] for p in PROBES[7][:2]]
# where it touches the ground: the treads' flat bottom runs (y < -0.37), projected with the camera's (orthographic, so
# affine) map, fitted from the probe points -> the ground centre and the shadow's half-widths, as frame fractions
MZ = np.array([[-0.2319, 0.1188, 0.5001], [0.2262, 0.1268, 0.4747]]); LINK = 0.05770014; X_, Y_ = [], []
for i, rec in ((0, 0.0), (8, 0.026), (9, 0.011)):
    for p_, s_ in zip([MZ[0] - [0, 0, rec], MZ[1] - [0, 0, rec], [-0.22, -0.38, 0.0], [-0.22, -0.38, LINK]], PROBES[i]): X_.append(list(p_) + [1]); Y_.append(s_)
A_ = np.linalg.lstsq(np.array(X_), np.array(Y_), rcond=None)[0]
G_ = np.load('/home/claude/longbow/P.npy'); G_ = G_[(G_[:, 1] < -0.37) & (np.abs(G_[:, 2] + 0.12) < 0.2)]
pg = np.c_[G_, np.ones(len(G_))] @ A_; gx = (pg[:, 0] * W - x0) / K / size[0]; gy = (pg[:, 1] * H - y0) / K / size[1]
ground = [round(float((gx.min() + gx.max()) / 2), 4), round(float((gy.min() + gy.max()) / 2), 4), round(float((gx.max() - gx.min()) / 2), 4), round(float((gy.max() - gy.min()) / 2), 4)]
meta = {'ground': ground, 'frames': N, 'runFrames': RUN_N, 'frame': [int(size[0]), int(size[1])], 'linkPx': round(link_px, 2), 'strideFrac': round(link_px / size[0], 5),
        'muzzles': [mz[1], mz[0]], 'crop': [int(x0), int(y0), int(x1), int(y1)]}
json.dump(meta, open(f'{OUT}/longbow3d_meta.json', 'w')); print(meta)
