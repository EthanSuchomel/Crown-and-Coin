# Robot Drone: Blender renders -> game sheets (12 frames, the drawn Drone's layout: 0-5 the rotor turning, 6-11 the same
# with the lens flaring for the strike). Outline/halve/sharpen as the other 3D units; the lens light made vivid; red =
# the blue light swapped to red; on 6-11 a pulsing flare on the lens (white-hot core in a team-coloured halo).
import sys, os, json, numpy as np, cv2
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__))
V = os.environ.get('V', 'v1_'); N = 12
R = '/mnt/user-data/uploads/CrownAndCoin-Godot/art3d/drone3d/renders/' + V + 'f_%02d.png'
OUT = sys.argv[1] if len(sys.argv) > 1 else 'out'; os.makedirs(OUT, exist_ok=True)
K = 3; OUTLINE = (10, 10, 6)
exec(open(os.path.join(HERE, '..', 'tank3d', 'tank_post_lib.py')).read())
LENS = json.load(open(os.path.join(HERE, 'probes.json')))[0]      # Blender: the lens centre (render fraction)
RAW = [np.array(Image.open(R % i).convert('RGBA')) for i in range(N)]
H, W = RAW[0].shape[:2]; al = np.zeros((H, W), bool)
for a in RAW: al |= a[..., 3] > 0
ys, xs = np.nonzero(al); m = 8 * K
x0, x1, y0, y1 = max(0, xs.min() - m), min(W, xs.max() + 1 + m), max(0, ys.min() - m), min(H, ys.max() + 1 + m)
x0 = max(0, x0 - (x1 - x0) % K); y0 = max(0, y0 - (y1 - y0) % K); size = ((x1 - x0) // K, (y1 - y0) // K)
F = [post(a[y0:y1, x0:x1], size) for a in RAW]
fx = lambda p: ((p[0] * W - x0) / K, (p[1] * H - y0) / K)
def lights(a):
    f = a[..., :3].astype(np.int32); return (a[..., 3] > 0) & (f[..., 2] > 120) & (f[..., 2] - f[..., 0] > 45) & (f[..., 2] > f[..., 1])
def vivid(a):
    o = a.copy(); m = lights(a)
    if not m.any(): return o
    hsv = cv2.cvtColor(np.ascontiguousarray(a[..., :3]).reshape(-1, 1, 3), cv2.COLOR_RGB2HSV).reshape(a.shape[:2] + (3,)).astype(np.float32)
    hsv[..., 1] = np.clip(hsv[..., 1] * 1.6 + 20, 0, 255); hsv[..., 2] = np.clip(hsv[..., 2] * 1.12, 0, 255)
    rgb = cv2.cvtColor(hsv.astype(np.uint8).reshape(-1, 1, 3), cv2.COLOR_HSV2RGB).reshape(a.shape[:2] + (3,)); o[m, :3] = rgb[m]; return o
def to_red(a):
    o = a.copy(); f = a[..., :3].astype(np.int32); m = lights(a)
    o[m, 0] = f[m, 2]; o[m, 2] = f[m, 0]; o[m, 1] = np.clip(f[m, 1] * 0.15, 0, 255).astype(np.uint8); return o
F = [vivid(f) for f in F]
SC = size[1] / 96 * 0.95                                           # against the drawn 96-px frame
FLARE = {6: 0.8, 7: 1.0, 8: 1.15, 9: 1.0, 10: 0.85, 11: 0.7}        # frame: size (the strike's flare pulses)
def flare(a, i, team):
    if i not in FLARE: return a
    s = FLARE[i]; o = a.astype(np.float32) / 255; h_, w_ = o.shape[:2]; yy, xx = np.mgrid[0:h_, 0:w_]
    halo = np.array([90, 200, 255]) / 255 if team == 'blue' else np.array([255, 110, 80]) / 255
    cx, cy = fx(LENS); r2 = (xx - cx) ** 2 + (yy - cy) ** 2
    g = np.exp(-r2 / (2 * (7.0 * SC * s) ** 2)) * 0.9; c = np.exp(-r2 / (2 * (2.4 * SC * s) ** 2))
    col = o[..., :3] * o[..., 3:4]; al_ = o[..., 3:4]
    col = col * (1 - g[..., None]) + halo * g[..., None]; al_ = al_ + g[..., None] * (1 - al_)
    col = col * (1 - c[..., None]) + np.array([0.93, 0.98, 1.0]) * c[..., None]; al_ = al_ + c[..., None] * (1 - al_)
    o = np.concatenate([col / np.maximum(al_, 1e-4), al_], 2)
    return (np.clip(o, 0, 1) * 255 + 0.5).astype(np.uint8)
for team in ('blue', 'red'):
    fr = [flare(f if team == 'blue' else to_red(f), i, team) for i, f in enumerate(F)]
    Image.fromarray(np.concatenate(fr, 1)).save(f'{OUT}/drone3d_{team}.png')
a0 = F[0][..., 3] > 0; yy, xx = np.nonzero(a0)
lx, ly = fx(LENS)
meta = {'frames': N, 'frame': [int(size[0]), int(size[1])], 'lens': [round(lx / size[0], 4), round(ly / size[1], 4)],
        'box': [int(xx.min()), int(yy.min()), int(xx.max()), int(yy.max())], 'crop': [int(x0), int(y0), int(x1), int(y1)]}
json.dump(meta, open(f'{OUT}/drone3d_meta.json', 'w')); print(meta)
