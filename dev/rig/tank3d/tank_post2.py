# Laser Tank v2 (glass cannon + electricity, Ethan 2026-12-17). Body: the v1 renders, 7 frames as before.
# Cannon: 14 frames = 8 idle (glass, core and a few arcs crackling) + 6 firing (many thick arcs, blazing orb).
# The glass keeps its see-through alpha (the other layers are hard-edged); the arcs and core get a team-coloured glow
# from the glow-mask renders. Red as modelled; Blue's glow lines, ring edges and core are recoloured blue.
import sys, os, json, numpy as np
from PIL import Image, ImageFilter
R = '/mnt/user-data/uploads/CrownAndCoin-Godot/art3d/lasertank3d/renders/'
OUT = sys.argv[1] if len(sys.argv) > 1 else 'out'; os.makedirs(OUT, exist_ok=True)
PIVOT, MUZZLE = [0.2717, 0.3022], [0.8599, 0.381]   # muzzle = the orb centre (sphere fit)
OUTLINE = (10, 10, 6); K = 2; IDLE_N, FIRE_N = 8, 6
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'tank_post_lib.py')).read())
ld = lambda f: np.array(Image.open(R + f).convert('RGBA'))
body = [ld('v1_body_%d.png' % i) for i in range(7)]
names = [('idle', i) for i in range(IDLE_N)] + [('fire', i) for i in range(FIRE_N)]
V = os.environ.get('V', 'v3_')
cann = [ld(f'{V}cannon_{k}_{i}.png') for k, i in names]; glow = [ld(f'{V}glow_{k}_{i}.png') for k, i in names]
H, W = body[0].shape[:2]; al = np.zeros((H, W), bool)
for a in body + cann + glow: al |= a[..., 3] > 8
ys, xs = np.nonzero(al); m = 10 * K
x0, x1, y0, y1 = max(0, xs.min() - m), min(W, xs.max() + 1 + m), max(0, ys.min() - m), min(H, ys.max() + 1 + m)
x0 = max(0, x0 - (x1 - x0) % K); y0 = max(0, y0 - (y1 - y0) % K); cw, chh = x1 - x0, y1 - y0; size = (cw // K, chh // K)
crop = lambda a: a[y0:y1, x0:x1]
fx = lambda p: [round((p[0] * W - x0) / cw, 4), round((p[1] * H - y0) / chh, 4)]
pivot, muzzle = fx(PIVOT), fx(MUZZLE)
BF = [post(crop(a), size) for a in body]
# Ethan 2026-12-17: "make the texture and color of the 3d tank the same as the original": the body's brightness is remapped so
# its spread of light and dark matches the drawn tank's (much darker, near-black panels, crisp light edges), and its tint follows
# the drawn tank's at each brightness (cool blue-grey highlights). The glow lines are left alone.
import cv2
def lab_of(a): return cv2.cvtColor(a[..., :3].reshape(-1, 1, 3), cv2.COLOR_RGB2LAB).reshape(a.shape[:2] + (3,)).astype(np.float32)
REF = np.array(Image.open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'old', 'laser_tank_body_blue.png')).convert('RGBA'))[:, :330]
rl = lab_of(REF)[REF[..., 3] > 200]
def is_glow(a):
    f = a[..., :3].astype(np.float32); return (f[..., 0] > 60) & (f[..., 0] > 1.5 * f[..., 1]) & (f[..., 0] > 1.25 * f[..., 2])
nl0 = lab_of(BF[0]); m0 = (BF[0][..., 3] > 200) & ~is_glow(BF[0]); nl = nl0[m0]
q = np.linspace(0, 100, 257); LUT = np.interp(np.arange(256), np.percentile(nl[:, 0], q), np.percentile(rl[:, 0], q))
bins = np.linspace(0, 255, 17); AB = []
for lo, hi in zip(bins[:-1], bins[1:]):
    s_ = (rl[:, 0] >= lo) & (rl[:, 0] < hi); AB.append(rl[s_, 1:].mean(0) if s_.sum() > 30 else np.array([128.0, 126.0]))
AB = np.array(AB); bc = (bins[:-1] + bins[1:]) / 2
def match_old(a):
    lab = lab_of(a); m = (a[..., 3] > 0) & ~is_glow(a)
    L2 = LUT[np.clip(lab[..., 0], 0, 255).astype(np.uint8)]
    ta = np.interp(L2, bc, AB[:, 0]); tb = np.interp(L2, bc, AB[:, 1])
    out = np.stack([L2, 0.35 * lab[..., 1] + 0.65 * ta, 0.35 * lab[..., 2] + 0.65 * tb], 2)
    rgb = cv2.cvtColor(np.clip(out, 0, 255).astype(np.uint8).reshape(-1, 1, 3), cv2.COLOR_LAB2RGB).reshape(a.shape[:2] + (3,))
    o = a.copy(); o[m, :3] = rgb[m]; return o
BF = [match_old(f) for f in BF]
def glass_post(arr):
    """keeps the glass see-through: outline round the whole cannon, colours and partial alpha kept inside"""
    a = arr.astype(np.float32) / 255; sil = a[..., 3] > 0.12; ring = sil.copy()
    for _ in range(K):
        g = ring.copy()
        for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)): g |= sh(ring, dy, dx)
        ring = g
    ring &= ~sil; o = a.copy(); o[ring, :3] = np.array(OUTLINE) / 255; o[ring, 3] = 0.9
    o[~sil & ~ring] = 0
    d = down_((o * 255).round().astype(np.uint8), size)   # no sharpening: it rings dark round the glowing parts
    return d   # float rgba 0..1
def glow_down(arr):
    g = arr[..., 3].astype(np.float32) / 255
    return np.array(Image.fromarray(g).resize(size, Image.LANCZOS)).clip(0, 1)
def blur(x, r): return np.array(Image.fromarray((np.clip(x, 0, 1) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(r))).astype(np.float32) / 255
TEAM = {'red': np.array((255, 64, 40)) / 255, 'blue': np.array((60, 165, 255)) / 255}
def recolour_blue(rgb, a):
    o = rgb.copy(); r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]; m = (a > 0.02) & (r > 0.22) & (r > 1.5 * g) & (r > 1.25 * b)
    o[m, 0], o[m, 2] = rgb[m, 2], rgb[m, 0]; o[m, 1] = np.clip(rgb[m, 1] + (rgb[m, 0] - rgb[m, 1]) / 3, 0, 1); return o
def frame(c, gl, team, fire, i):
    rgb, a = c[..., :3].copy(), c[..., 3].copy()
    if team == 'blue': rgb = recolour_blue(rgb, a)
    col = TEAM[team]; h, w = a.shape
    halo = np.maximum(blur(gl, 2.2) * (2.6 if fire else 1.9), blur(gl, 5.0) * (1.6 if fire else 0.9))
    halo = np.clip(halo, 0, 1)
    pm = rgb * a[..., None] + col * halo[..., None] * (1.0 if fire else 0.85) + gl[..., None] * 0.6   # arcs stay white-hot in the middle
    if fire:   # the orb blazes white with a team-coloured glow, flickering
        yy, xx = np.mgrid[0:h, 0:w]; d = np.hypot(xx - muzzle[0] * w, yy - muzzle[1] * h); r0 = (6, 5, 7, 5.5, 7.5, 5)[i % 6]   # smaller now: the glass orb has its own energy ball
        orb = np.clip(1.1 - d / (r0 * 2.4), 0, 1) ** 1.5; core = np.clip(1.25 - d / r0, 0, 1)
        pm = pm + col * orb[..., None] * 0.8 + core[..., None] * 0.45; halo = np.maximum(halo, np.maximum(orb * 0.75, core * 0.45))
    na = np.clip(np.maximum(a, np.maximum(halo * 0.92, gl)), 0, 1)
    rgb2 = np.where(na[..., None] > 1e-3, np.clip(pm, 0, None) / np.maximum(na[..., None], 1e-3), 0)
    o = (np.concatenate([np.clip(rgb2, 0, 1), na[..., None]], 2) * 255).round().astype(np.uint8); o[o[..., 3] < 5] = 0; return o
CF = [glass_post(crop(c)) for c in cann]; GL = [glow_down(crop(g)) for g in glow]
for team in ('red', 'blue'):
    bf = BF if team == 'red' else [to_blue(f) for f in BF]
    cf = [frame(c, g, team, k == 'fire', i) for c, g, (k, i) in zip(CF, GL, names)]
    Image.fromarray(np.concatenate(bf, 1)).save(f'{OUT}/ltank_body_{team}.png')
    Image.fromarray(np.concatenate(cf, 1)).save(f'{OUT}/ltank_cannon_{team}.png')
Image.fromarray(np.zeros((4, 4, 4), np.uint8)).save(f'{OUT}/ltank_none.png')
meta = {'frame': [int(v) for v in size], 'pivot': pivot, 'muzzle': muzzle, 'cannonFrames': {'idle': IDLE_N, 'fire': FIRE_N}, 'bodyFrames': 7,
        'crop': [int(x0), int(y0), int(x1), int(y1)]}
json.dump(meta, open(f'{OUT}/ltank_meta.json', 'w')); print(meta)
