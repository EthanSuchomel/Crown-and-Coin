"""Crown & Coin title background (Ethan, 2026-12-20): "redo the background image so it actually has the in-game units".
The empty battlefield was painted in OpenArt (GPT Image 2.6 Sunburst, an edit of the old title picture with every creature
taken out: bg.png). The armies are the actual in-game units, cut from the frames the game's sheets are made from, placed
at the game's relative sizes with a simple ground perspective, graded into the sunset (warm light, haze with distance, a
rim of sunlight), with ground shadows, dust, lasers, lightning and fire.  python3 compose.py bg.png out.jpg"""
import sys, json, math, numpy as np, cv2
from PIL import Image, ImageFilter, ImageDraw
R = '/home/claude/crown-and-coin/dev/rig/'; ROOT = '/home/claude/crown-and-coin/'
BG = np.asarray(Image.open(sys.argv[1]).convert('RGB')).astype(np.float32)
H, W = BG.shape[:2]                                         # 2304 x 1296
U3 = json.load(open(R + 'game3d/units3d.json')); RB = json.load(open(R + 'game3d/robot_sheets.json'))
SUN = (1150, 640)
Y0, C = 600, 0.074                                          # ground perspective: pixels per field unit = C*(y - Y0)
def ppu(y): return C * (y - Y0)

_cache = {}
def sheet(path, fw):
    if path not in _cache:
        a = np.asarray(Image.open(path).convert('RGBA')); _cache[path] = [a[:, i * fw:(i + 1) * fw] for i in range(a.shape[1] // fw)]
    return _cache[path]
DINO = {'pachy': (8.433, 'pachy3d'), 'dilo': (8.099, 'dilo3d'), 'mega': (11.009, 'raptor3d'), 'trike': (13.12, 'trike3d'),
        'stego': (17.365, 'stego3d'), 'alamo': (25.321, 'alamo3d_v2'), 'ptero': (4.917, 'ptero3d')}
ROB = {'brawler': ('robot', 'brawler3d/out/brawler3d_{t}.png'), 'archer': ('rarch', 'archer3d/out/archer3d_{t}.png'),
       'knight': ('rknight', 'knight3d/out/knight3d_{t}.png'), 'longbow': ('rlong', 'longbow3d/out/longbow3d_{t}.png'),
       'tank': ('rtank', 'tank3d/out3/ltank_body_{t}.png')}
OUT3 = {'ape': 'ape3d/out/ape3d_{t}.png', 'porc': 'porc3d/out/porc3d_{t}.png', 'rhino': 'rhino3d/out/rhino3d_{t}.png',
        'eleph': 'eleph3d/out/eleph3d_{t}.png', 'bat': 'bat3d/out/bat3d_{t}.png', 'gbat': 'bat3d/out/gbat3d_{t}.png',
        'minion': 'minion3d/out/minion3d_{t}.png', 'mage': 'mage3d/out/mage3d_{t}.png', 'minotaur': 'minotaur3d/minotaur3d_{t}.png',
        'griffin': 'griffin3d/out/griffin3d_{s}_{t}.png', 'dragon': 'dragon3d/out/dragon3d_{s}_{t}.png'}
def frame(unit, i, team, s=None):
    """-> (RGBA frame, field units per source pixel)"""
    if unit in DINO:
        artW, d = DINO[unit]; pf = d.split('_')[0]; m = json.load(open(R + f'{d}/sheets/{pf}_meta.json')); fw = m['frame'][0]
        f = sheet(R + f'{d}/sheets/{pf}_{s or "walk"}{"" if team == "blue" else "_red"}.webp', fw)[i]
        return f, artW * 1.06 / fw
    if unit in ROB:
        k, p = ROB[unit]; g = RB[k]; a = Image.open(R + p.format(t=team)); fw = a.width // g['frames']
        f = sheet(R + p.format(t=team), fw)[i]
        if unit == 'tank':   # the cannon on top (same frame); s = cannon frame
            c = sheet(R + 'tank3d/out3/ltank_cannon_{t}.png'.format(t=team), fw)[s or 0]
            f = np.asarray(Image.alpha_composite(Image.fromarray(f), Image.fromarray(c)))
        return f, g['artW'] / g['frame'][0]
    g = U3[unit]; m = json.load(open(R + {'griffin': 'griffin3d/out/griffin3d_meta.json', 'dragon': 'dragon3d/out/dragon3d_meta.json'}.get(unit, OUT3[unit].replace('_{t}.png', '_meta.json'))))
    fw = m['frame'][0]
    f = sheet(R + OUT3[unit].format(t=team, s=s), fw)[i]
    return f, g['artW'] / (g['frame'][0] / g['scale'])

CANVAS = BG.copy()
SHADOW = np.zeros((H, W), np.float32); DUST = np.zeros((H, W), np.float32); GLOW = np.zeros((H, W, 3), np.float32)
layers = []   # (sort y, kind, data)

def grade(rgba, y, x):
    """sunset light: warm, darker with distance into haze, a rim of sun on the side facing it"""
    a = rgba[..., 3:4].astype(np.float32) / 255; c = rgba[..., :3].astype(np.float32)
    far = np.clip((1180 - y) / 560, 0, 1)
    c = c * np.array([1.04, 0.95, 0.86]) * (0.92 - 0.10 * far)
    haze = np.array([214, 150, 112], np.float32); c = c * (1 - 0.24 * far) + haze * 0.24 * far
    # rim: alpha edge on the sun's side
    A = rgba[..., 3]; dx = np.sign(SUN[0] - x); k = max(2, int(rgba.shape[1] / 90))
    sh = np.zeros_like(A);
    if dx > 0: sh[:, :-k] = A[:, k:]
    else: sh[:, k:] = A[:, :-k]
    shu = np.zeros_like(A); shu[k:, :] = A[:-k, :]   # and the top (the sky behind is bright)
    rim = np.clip(A.astype(np.float32) - np.minimum(sh, shu).astype(np.float32), 0, 255)[..., None] / 255
    rim = cv2.GaussianBlur(rim, (0, 0), max(1, k / 2))[..., None] if rim.ndim == 3 else rim
    rim = rim.reshape(c.shape[0], c.shape[1], 1)
    c = c + rim * np.array([255, 160, 80]) * (0.55 - 0.25 * far)
    return np.concatenate([np.clip(c, 0, 255), a * 255], -1)

def place(unit, i, team, x, y, s=None, flip=None, depth=None, scale=1.0, shadow=True, dust=0.0, lift=0, bright=None):
    """x: body middle, y: feet line on the ground (flyers: the ground under them, depth gives their size)"""
    f, fu = frame(unit, i, team, s)
    m = f[..., 3] > 8; ys, xs = np.nonzero(m); f = f[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
    k = ppu(depth or y) * fu * scale
    w, h = max(1, int(f.shape[1] * k)), max(1, int(f.shape[0] * k))
    im = Image.fromarray(f).resize((w, h), Image.LANCZOS)
    if flip if flip is not None else team == 'red': im = im.transpose(Image.FLIP_LEFT_RIGHT)
    im = im.filter(ImageFilter.GaussianBlur(0.6)); a = np.asarray(im).astype(np.float32)
    x0 = int(x - w / 2); y0 = int(y - lift - h)
    g = grade(a, depth or y, x)
    bb = bright if bright is not None else (1.25 if unit in ROB else 1.0)
    g[..., :3] = np.clip(g[..., :3] * bb, 0, 255)
    layers.append((depth or y, 'unit', (g, x0, y0)))
    if shadow:
        sw = w * 0.42; shh = max(4, sw * 0.16); yy = y
        cv2.ellipse(SHADOW, (int(x), int(yy)), (int(sw), int(shh)), 0, 0, 360, 0.55 if not lift else 0.25, -1)
    if dust:
        rng = np.random.default_rng(int(x * 7 + y))
        for _ in range(int(6 + 10 * dust)):
            cx = x - (1 if team == 'blue' else -1) * rng.uniform(0.1, 0.7) * w; cy = y - rng.uniform(0, 0.25) * h
            cv2.circle(DUST, (int(cx), int(cy)), int(rng.uniform(0.08, 0.22) * w), dust * rng.uniform(0.2, 0.45), -1)
    return dict(x0=x0, y0=y0, w=w, h=h, flip=(team == 'red') if flip is None else flip, k=k, crop=(xs.min(), ys.min()), fw=f.shape[1])

def pt(P, fx, fy, fw_src, fh_src):
    """a point of the source frame (fractions, as rendered facing right) -> canvas"""
    return P

def beam(p0, p1, col, width, glow):
    for wdt, amt in ((width * 6, glow * 0.25), (width * 3, glow * 0.5), (width, glow)):
        m = np.zeros((H, W), np.float32); cv2.line(m, tuple(map(int, p0)), tuple(map(int, p1)), 1.0, int(max(1, wdt)), cv2.LINE_AA)
        m = cv2.GaussianBlur(m, (0, 0), max(1, wdt / 2)); GLOW[...] += m[..., None] * np.array(col, np.float32) * amt
    m = np.zeros((H, W), np.float32); cv2.line(m, tuple(map(int, p0)), tuple(map(int, p1)), 1.0, max(1, int(width / 2)), cv2.LINE_AA)
    GLOW[...] += m[..., None] * 255 * glow * 0.9
def bolt(p0, p1, col, seed, width=3):
    rng = np.random.default_rng(seed); n = 9; pts = [p0]
    for j in range(1, n):
        t = j / n; px = p0[0] + (p1[0] - p0[0]) * t; py = p0[1] + (p1[1] - p0[1]) * t
        L = math.hypot(p1[0] - p0[0], p1[1] - p0[1]); nx, ny = -(p1[1] - p0[1]) / L, (p1[0] - p0[0]) / L; o = rng.uniform(-1, 1) * L * 0.06
        pts.append((px + nx * o, py + ny * o))
    pts.append(p1)
    for a, b in zip(pts, pts[1:]): beam(a, b, col, width, 1.0)

# ================== the armies ==================
B, Rd = 'blue', 'red'
# --- Dinosaurs (blue): the middle band on the left, charging right ---
place('alamo', 6, B, 250, 770, dust=0.6)
place('stego', 9, B, 520, 820, dust=0.5)
place('pachy', 14, B, 900, 790, dust=0.3)
place('dilo', 15, B, 760, 780, dust=0.3)
place('trike', 4, B, 850, 900, dust=0.8)
mega = place('mega', 12, B, 1120, 900, dust=0.7)
place('pachy', 3, B, 640, 900, dust=0.4)
place('dilo', 7, B, 1000, 840, dust=0.4)
for x, y, i in ((520, 300, 2), (700, 420, 9), (380, 470, 13)):
    place('ptero', i, B, x, y, s='walk', depth=880, shadow=False)
# --- Mammals (blue): the left foreground ---
place('eleph', 6, B, 330, 1200, dust=0.9)
rh = place('rhino', 27, B, 780, 1185, dust=1.0)
place('ape', 4, B, 90, 1290, dust=0.4)
place('ape', 11, B, 600, 1050, dust=0.3)
place('ape', 19, B, 1050, 1270, dust=0.4)
place('porc', 6, B, 560, 1290, dust=0.3)
place('porc', 12, B, 900, 1060, dust=0.3)
place('bat', 3, B, 980, 560, depth=900, shadow=False)
place('bat', 10, B, 1080, 660, depth=880, shadow=False)
place('gbat', 2, B, 330, 560, depth=1000, shadow=False)
# --- Robots (red): the right side, facing left ---
tank = place('tank', 2, Rd, 1960, 760, s=9, dust=0.4)
place('longbow', 8, Rd, 1840, 810, dust=0.2)
place('longbow', 3, Rd, 2150, 840, dust=0.2)
place('knight', 3, Rd, 1700, 960, dust=0.4)
place('knight', 6, Rd, 1930, 990, dust=0.4)
place('knight', 1, Rd, 2120, 960, dust=0.4)
arch = [place('archer', 11, Rd, x, y, scale=1.7) for x, y in ((1560, 1110), (1820, 1150))]
place('archer', 15, Rd, 2160, 1130, scale=1.7)
place('brawler', 5, Rd, 1420, 1220, scale=1.7, dust=0.4)
place('brawler', 9, Rd, 1660, 1260, scale=1.7, dust=0.4)
place('brawler', 2, Rd, 1880, 1280, scale=1.7, dust=0.4)
place('knight', 13, Rd, 1990, 1290, dust=0.3)
# --- Mythical (red): Minotaurs, Mages and Minions in the middle right, the Dragon and Griffins in the sky ---
place('minotaur', 5, Rd, 1420, 940, dust=0.4)
place('minotaur', 12, Rd, 1560, 880, dust=0.3)
mages = [place('mage', 21, Rd, x, y) for x, y in ((1690, 860), (1440, 820))]
for j, (x, y) in enumerate(((1300, 880), (1340, 920), (1380, 860), (1260, 940), (1520, 980), (1300, 990), (1210, 900), (1600, 1010))):
    place('minion', 1 + (j * 5) % 16, Rd, x, y, scale=1.4)
drag = place('dragon', 6, Rd, 1760, 330, s='breath', depth=1000, shadow=False)
place('griffin', 3, Rd, 1960, 600, s='hover', depth=900, shadow=False)
place('griffin', 15, Rd, 2110, 420, s='hover', depth=780, shadow=False)

# ================== draw ==================
def soft(m, s): return cv2.GaussianBlur(m, (0, 0), s)
CANVAS *= (1 - 0.6 * soft(SHADOW, 6)[..., None])
d = soft(DUST, 14)[..., None]; CANVAS = CANVAS * (1 - 0.55 * np.clip(d, 0, 1)) + np.array([196, 160, 120]) * 0.55 * np.clip(d, 0, 1)
for _, kind, (a, x0, y0) in sorted(layers, key=lambda L: L[0]):
    h, w = a.shape[:2]; X0, Y0_ = max(0, x0), max(0, y0); X1, Y1 = min(W, x0 + w), min(H, y0 + h)
    if X1 <= X0 or Y1 <= Y0_: continue
    src = a[Y0_ - y0:Y1 - y0, X0 - x0:X1 - x0]; al = src[..., 3:4] / 255
    CANVAS[Y0_:Y1, X0:X1] = CANVAS[Y0_:Y1, X0:X1] * (1 - al) + src[..., :3] * al
    # dust in front of the feet of the near units
dd = np.clip(soft(DUST, 22), 0, 1)[..., None] * 0.30
CANVAS = CANVAS * (1 - dd) + np.array([200, 165, 125]) * dd
# effects: lasers from the Archers and the Laser Tank, lightning from the Mages, the Dragon's fire
def fpt(P, fx, fy):   # fraction of the trimmed picture -> canvas
    return (P['x0'] + P['w'] * ((1 - fx) if P['flip'] else fx), P['y0'] + P['h'] * fy)
p0 = fpt(arch[0], 0.97, 0.22); beam(p0, (rh['x0'] + rh['w'] * 0.55, rh['y0'] + rh['h'] * 0.35), (255, 60, 50), 3, 1.0)
p0 = fpt(tank, 0.99, 0.30); beam(p0, (mega['x0'] + mega['w'] * 0.6, mega['y0'] + mega['h'] * 0.45), (255, 50, 40), 5, 1.0)
p0 = fpt(mages[0], 0.95, 0.08); bolt(p0, (rh['x0'] + rh['w'] * 0.8, rh['y0'] + rh['h'] * 0.3), (170, 110, 255), 11, 3)
CANVAS = np.clip(CANVAS + GLOW * 0.9, 0, 255)
# the Dragon's fire: a jet of fire painted in OpenArt on black (fire.png), screened on from its mouth, down and to the left
mouth = fpt(drag, 0.985, 0.60)   # its mouth (on the left once flipped)
fi = Image.open('fire.jpg').convert('RGB'); fa = np.asarray(fi).astype(np.float32)
lum = fa.max(2); cols = np.nonzero((lum > 200).any(0))[0]; x0f = cols.min(); tipy = float(np.nonzero(lum[:, x0f:x0f + 6].max(1) > 200)[0].mean())
L = 700; sc = L / fi.width; fi = fi.resize((L, int(fi.height * sc)), Image.LANCZOS).transpose(Image.FLIP_LEFT_RIGHT)
tip = np.array([L - x0f * sc, tipy * sc])   # the narrow end, now on the right
ANG = 26   # degrees, turned down
big = Image.new('RGB', (W, H)); 
rot = fi.rotate(ANG, expand=True, resample=Image.BICUBIC)
c0 = np.array([fi.width / 2, fi.height / 2]); t = tip - c0; th = math.radians(-ANG)   # PIL turns counter-clockwise on screen
tr = np.array([t[0] * math.cos(th) - t[1] * math.sin(th), t[0] * math.sin(th) + t[1] * math.cos(th)]) + np.array([rot.width / 2, rot.height / 2])
big.paste(rot, (int(mouth[0] - tr[0]), int(mouth[1] - tr[1])))
F = np.asarray(big).astype(np.float32) / 255
CANVAS = 255 * (1 - (1 - CANVAS / 255) * (1 - F))
glow = cv2.GaussianBlur(F.max(2), (0, 0), 40)[..., None]; CANVAS = np.clip(CANVAS + glow * np.array([255, 120, 40]) * 0.45, 0, 255)
out = Image.fromarray(CANVAS.astype(np.uint8)).resize((1920, 1080), Image.LANCZOS)
out.save(sys.argv[2], quality=90); print('saved', sys.argv[2])
