# Turns the Blender renders into game frames that look exactly like the 3D render: the render's own colours
# (no palette or colour changes), scaled down smoothly, with a hard alpha edge and a 1px dark outline like the
# hand-drawn sprites.
import sys, os, json, numpy as np
def sh(a, dy, dx):   # shift with empty edges (no wrap-around)
    o = np.zeros_like(a); H, W = a.shape[:2]
    o[max(dy, 0):H + min(dy, 0), max(dx, 0):W + min(dx, 0)] = a[max(-dy, 0):H + min(-dy, 0), max(-dx, 0):W + min(-dx, 0)]
    return o
from PIL import Image
SRC = '/mnt/user-data/uploads/CrownAndCoin-Godot/art3d/' + __import__('os').environ.get('UNIT', 'alamosaurus3d') + '/renders/px/' + __import__('os').environ.get('RAWPFX', 'v2_') + '%s.png'
OUT = sys.argv[1] if len(sys.argv) > 1 else 'out/px'
RW, RH = int(os.environ.get('RAW_W', '429')), int(os.environ.get('RAW_H', '270'))   # raw render frame (45% of 953x600, rendered at game size)
FW, FH = (RW, RH) if os.environ.get('NATIVE', '1') == '1' else (432, round(RH * 2 / 3))
if os.environ.get('OUT_W'): FW, FH = int(os.environ['OUT_W']), int(os.environ['OUT_H'])   # render bigger (e.g. 2x) and scale down to this game frame   # game frame: the raw frame itself (NATIVE=0: 2/3 of a bigger render)
ORTHO = float(os.environ.get('ORTHO', '12.6'))   # metres across the camera frame
OUTLINE = tuple(int(v) for v in os.environ.get('OUTLINE', '10,10,6').split(','))   # near-black, like the sprite's outline
OUT_W = int(os.environ.get('OUTLINE_W', '2'))       # the sprite's outline is about 2 px
os.makedirs(OUT, exist_ok=True)

def down(tile):
    if tile.size == (FW, FH):   # rendered at game size already: no scaling
        a = np.array(tile).astype(np.float32) / 255; return a
    return down_(tile)
def down_(tile):   # premultiplied-alpha resize, so edges don't pick up dark or green fringes
    a = np.array(tile).astype(np.float32) / 255
    a[..., :3] *= a[..., 3:4]
    chans = [np.array(Image.fromarray(a[..., c]).resize((FW, FH), Image.LANCZOS)) for c in range(4)]
    a = np.clip(np.stack(chans, 2), 0, 1)
    rgb = np.where(a[..., 3:4] > 1e-3, a[..., :3] / np.maximum(a[..., 3:4], 1e-3), 0)
    return np.concatenate([np.clip(rgb, 0, 1), a[..., 3:4]], 2)

SHARP = float(os.environ.get('SHARP', '0'))   # unsharp-mask amount on the colours (texture lines more defined)
def sharpen(a):
    if SHARP <= 0: return a
    from PIL import ImageFilter
    rgb = Image.fromarray((np.clip(a[..., :3], 0, 1) * 255).round().astype(np.uint8))
    s_ = np.array(rgb.filter(ImageFilter.UnsharpMask(radius=float(os.environ.get('SHARP_R', '1.0')), percent=int(SHARP * 100), threshold=1))).astype(np.float32) / 255
    # only well inside the body: the edge pixels next to transparency keep their colour (no bright halo before the outline)
    inner = a[..., 3] > 0.99
    for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        inner &= sh(a[..., 3] > 0.99, dy, dx)
    out = a.copy(); out[inner, :3] = s_[inner]; return out
def core(a, ow):
    """hard alpha, pinholes filled, ow-px dark outline ring, at the size of a"""
    H, W = a.shape[:2]
    al = a[..., 3] > 0.5
    rgb = (a[..., :3] * 255).round().astype(np.int32)
    # fill pinholes: a clear pixel with 3+ solid neighbours becomes solid (uses the neighbours' colour)
    nb = sum(sh(al, dy, dx) for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)))
    hole = ~al & (nb >= 3)
    if hole.any():
        acc = sum(sh(rgb * al[..., None], dy, dx) for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)))
        rgb[hole] = acc[hole] // nb[hole][:, None]; al = al | hole
    o = np.zeros((H, W, 4), np.uint8); o[al, :3] = rgb[al]; o[al, 3] = 255
    ring = al.copy()
    for _ in range(ow):
        g = ring.copy()
        for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            g |= sh(ring, dy, dx)
        ring = g
    ring &= ~al
    o[ring, :3] = OUTLINE; o[ring, 3] = 255
    return o

AA = os.environ.get('AA', '0') == '1'
def post(tile):
    if not AA:
        return core(sharpen(down(tile)), OUT_W)
    # v2 (Ethan 2026-12-17: "not as pixelated"): the outline is drawn on the big render (OUT_W x the scale) and the
    # whole sprite, outline included, is then scaled down smoothly, so its edges are anti-aliased instead of stair-
    # stepped; the colours are then sharpened inside the body so the scale lines read clearly
    k = tile.size[0] / FW
    big = core(np.array(tile).astype(np.float32) / 255, max(1, int(round(OUT_W * k))))
    a = down_(Image.fromarray(big))
    a = sharpen(a)
    o = (np.clip(a, 0, 1) * 255).round().astype(np.uint8)
    o[o[..., 3] < 8] = 0
    return o

meta = {}
for name in ('walk', 'idle', 'attack', 'hit'):
    im = Image.open(SRC % name).convert('RGBA')
    n = im.width // RW
    frames = [post(im.crop((i * RW, 0, (i + 1) * RW, RH))) for i in range(n)]
    Image.fromarray(np.concatenate(frames, 1)).save(f'{OUT}/alamo3d_{name}.png', optimize=True)
    meta[name] = n

# where the unit stands in its frame: the middle of the body and the ground line (from the first idle frame),
# so the game can centre it on its tile and put its feet on the ground
idle0 = np.array(Image.open(f'{OUT}/alamo3d_idle.png'))[:, :FW, 3] > 0
ys, xs = np.nonzero(idle0)
anchor = {'frame': [FW, FH], 'centerX': int((xs.min() + xs.max()) // 2), 'feetY': int(ys.max()), 'height': int(ys.max() - ys.min()),
          'stridePx': round(float(os.environ.get('STEP_M', '1.0')) * FW / ORTHO, 2), 'frames': meta}   # metres per step cycle (2 x half-stride, all legs)
json.dump(anchor, open(f'{OUT}/alamo3d_meta.json', 'w')); print(anchor)

# red team copies: the blue dome becomes red, like the arena's red sheets
for name in meta:
    a = np.array(Image.open(f'{OUT}/alamo3d_{name}.png')).astype(np.int32)
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    blue = (b > r + 25) & (b > g + 10) & (a[..., 3] > 0)
    a[blue, 0], a[blue, 2] = b[blue], (r[blue] * 0.6).astype(np.int32)
    a[blue, 1] = (g[blue] * 0.55).astype(np.int32)
    Image.fromarray(a.astype(np.uint8)).save(f'{OUT}/alamo3d_{name}_red.png', optimize=True)
