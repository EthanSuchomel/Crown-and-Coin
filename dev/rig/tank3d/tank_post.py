# Laser Tank: Blender renders -> game sheets (same smooth look as the other 3D units: outline drawn on the 2x render,
# scaled down, sharpened inside). Body: 7 frames (stand + 6 tread-roll). Cannon: 4 frames (idle + 3 blazing).
# The model's glow is red: that is Red's tank; Blue's swaps the glow to blue. Writes ../../../dino/... no: robot sheets to OUT.
import sys, os, json, numpy as np
from PIL import Image, ImageFilter
RAW = os.environ.get('RAW', '/mnt/user-data/uploads/CrownAndCoin-Godot/art3d/lasertank3d/renders/') + os.environ.get('PFX', 'v1_')
OUT = sys.argv[1] if len(sys.argv) > 1 else 'out'; os.makedirs(OUT, exist_ok=True)
PIVOT, MUZZLE = json.loads(os.environ['PIVOT']), json.loads(os.environ['MUZZLE'])   # frame fractions in the raw render
OUTLINE = (10, 10, 6); OW = 1; SHARP = 1.0; K = 2
def sh(a, dy, dx):
    o = np.zeros_like(a); H, W = a.shape[:2]
    o[max(dy, 0):H + min(dy, 0), max(dx, 0):W + min(dx, 0)] = a[max(-dy, 0):H + min(-dy, 0), max(-dx, 0):W + min(-dx, 0)]; return o
def core(a, ow):
    al = a[..., 3] > 0.5; rgb = (a[..., :3] * 255).round().astype(np.int32)
    nb = sum(sh(al, dy, dx) for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1))); hole = ~al & (nb >= 3)
    if hole.any():
        acc = sum(sh(rgb * al[..., None], dy, dx) for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1))); rgb[hole] = acc[hole] // nb[hole][:, None]; al = al | hole
    o = np.zeros(a.shape[:2] + (4,), np.uint8); o[al, :3] = rgb[al]; o[al, 3] = 255; ring = al.copy()
    for _ in range(ow):
        g = ring.copy()
        for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)): g |= sh(ring, dy, dx)
        ring = g
    ring &= ~al; o[ring, :3] = OUTLINE; o[ring, 3] = 255; return o
def down_(arr, size):
    a = arr.astype(np.float32) / 255; a[..., :3] *= a[..., 3:4]
    ch = [np.array(Image.fromarray(a[..., c]).resize(size, Image.LANCZOS)) for c in range(4)]; a = np.clip(np.stack(ch, 2), 0, 1)
    rgb = np.where(a[..., 3:4] > 1e-3, a[..., :3] / np.maximum(a[..., 3:4], 1e-3), 0); return np.concatenate([np.clip(rgb, 0, 1), a[..., 3:4]], 2)
def sharpen(a):
    rgb = Image.fromarray((np.clip(a[..., :3], 0, 1) * 255).round().astype(np.uint8))
    s_ = np.array(rgb.filter(ImageFilter.UnsharpMask(radius=1.0, percent=int(SHARP * 100), threshold=1))).astype(np.float32) / 255
    inner = a[..., 3] > 0.99
    for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)): inner &= sh(a[..., 3] > 0.99, dy, dx)
    out = a.copy(); out[inner, :3] = s_[inner]; return out
def post(arr, size):
    big = core(arr.astype(np.float32) / 255, OW * K); a = sharpen(down_(big, size))
    o = (np.clip(a, 0, 1) * 255).round().astype(np.uint8); o[o[..., 3] < 8] = 0; return o
body = [np.array(Image.open(RAW + 'body_%d.png' % i).convert('RGBA')) for i in range(7)]
cann = np.array(Image.open(RAW + 'cannon.png').convert('RGBA'))
H, W = cann.shape[:2]
al = np.zeros((H, W), bool)
for a in body + [cann]: al |= a[..., 3] > 0
ys, xs = np.nonzero(al); m = 6 * K
x0, x1, y0, y1 = max(0, xs.min() - m), min(W, xs.max() + 1 + m), max(0, ys.min() - m), min(H, ys.max() + 1 + m)
x0 -= (x1 - x0) % K; y0 -= (y1 - y0) % K; x0, y0 = max(0, x0), max(0, y0)
cw, chh = x1 - x0, y1 - y0; size = (cw // K, chh // K)
crop = lambda a: a[y0:y1, x0:x1]
BF = [post(crop(a), size) for a in body]; C0 = post(crop(cann), size)
fx = lambda p: [round((p[0] * W - x0) / cw, 4), round((p[1] * H - y0) / chh, 4)]
pivot, muzzle = fx(PIVOT), fx(MUZZLE)
def glow_mask(a):   # the model's red glow (lines on the cannon, ring edges, deck cracks)
    f = a[..., :3].astype(np.float32); r, g, b = f[..., 0], f[..., 1], f[..., 2]
    return (a[..., 3] > 0) & (r > 60) & (r > 1.5 * g) & (r > 1.25 * b)
def to_blue(a):
    o = a.copy(); m = glow_mask(a); o[m, 0], o[m, 2] = a[m, 2], a[m, 0]
    # push the swapped colour a little toward cyan, like the Robots' blue trim
    o[m, 1] = np.clip(a[m, 1].astype(np.int32) + (a[m, 0].astype(np.int32) - a[m, 1]) // 3, 0, 255); return o
TEAM = {'red': (255, 70, 50), 'blue': (60, 160, 255)}
def blaze(a, team, amt, orb_r):
    """cannon firing: the glow lines burn bright, a halo spreads round them, and the orb blazes white with a team-coloured glow"""
    f = a.astype(np.float32)
    gm = glow_mask(a) if team == 'red' else glow_mask(swap_back(a))
    col = np.array(TEAM[team], np.float32); h, w = a.shape[:2]
    rgb = f[..., :3]; rgb[gm] = np.clip(rgb[gm] * (1 + 0.9 * amt) + 255 * 0.35 * amt, 0, 255)
    # halo: blurred glow lines plus the orb
    halo = Image.fromarray((gm * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(4.0)); halo = np.array(halo).astype(np.float32) / 255 * 2.4 * amt
    # the whole cannon crackles with a team-coloured rim glow (like the drawn tank's blazing frames)
    sil = (f[..., 3] > 128).astype(np.uint8) * 255
    rim = np.array(Image.fromarray(sil).filter(ImageFilter.GaussianBlur(3.5))).astype(np.float32) / 255
    halo = np.maximum(halo, np.clip(rim * (1 - f[..., 3] / 255) * 2.2, 0, 1) * 0.9 * amt)
    yy, xx = np.mgrid[0:h, 0:w]; mx, my = muzzle[0] * w, muzzle[1] * h; d = np.hypot(xx - mx, yy - my)
    orb = np.clip(1.15 - d / (orb_r * 2.6), 0, 1) ** 1.6 * amt; core_ = np.clip(1.3 - d / orb_r, 0, 1) * amt
    g = np.clip(np.maximum(halo, orb), 0, 1)
    out_a = f[..., 3] / 255; out_rgb = rgb / 255
    # glow drawn over (additive on the body, a soft coloured fringe outside it)
    add = col / 255 * g[..., None]
    out_rgb = np.clip(out_rgb * out_a[..., None] + add + core_[..., None], 0, 1)
    na = np.clip(np.maximum(out_a, np.maximum(g * 0.85, core_)), 0, 1)
    out_rgb = np.where(na[..., None] > 1e-3, out_rgb / np.maximum(na[..., None], 1e-3), 0)
    o = np.concatenate([np.clip(out_rgb, 0, 1), na[..., None]], 2); o = (o * 255).round().astype(np.uint8); o[o[..., 3] < 6] = 0; return o
def swap_back(a): o = a.copy(); o[..., 0], o[..., 2] = a[..., 2], a[..., 0]; return o
sheets = {}
for team in ('red', 'blue'):
    bf = BF if team == 'red' else [to_blue(f) for f in BF]
    c0 = C0 if team == 'red' else to_blue(C0)
    cf = [c0] + [blaze(c0, team, amt, r) for amt, r in ((1.0, 8.0), (0.75, 6.5), (0.9, 9.0))]
    Image.fromarray(np.concatenate(bf, 1)).save(f'{OUT}/ltank_body_{team}.png')
    Image.fromarray(np.concatenate(cf, 1)).save(f'{OUT}/ltank_cannon_{team}.png')
Image.fromarray(np.zeros((4, 4, 4), np.uint8)).save(f'{OUT}/ltank_none.png')
# the tank's own box in the frame (for its width on the field)
a0 = BF[0][..., 3] > 0; ys, xs = np.nonzero(a0); ac = C0[..., 3] > 0; ys2, xs2 = np.nonzero(ac)
meta = {'frame': [int(v) for v in size], 'pivot': pivot, 'muzzle': muzzle, 'bodyBox': [int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())],
        'cannonBox': [int(xs2.min()), int(ys2.min()), int(xs2.max()), int(ys2.max())], 'crop': [int(x0), int(y0), int(x1), int(y1)]}
json.dump(meta, open(f'{OUT}/ltank_meta.json', 'w')); print(meta)
