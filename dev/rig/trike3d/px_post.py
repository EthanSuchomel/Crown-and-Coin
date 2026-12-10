# Turns the Blender sprite renders into game frames in the sprite's own look:
# hard alpha edge, the sprite's own colour palette (no dithering) and a 1px dark outline.
import sys, numpy as np
from PIL import Image
SRC = '/mnt/user-data/uploads/CrownAndCoin-Godot/art3d/triceratops/renders/px/raw_%s.png'
SPRITE = '../editor/trike_full.png'
OUT = sys.argv[1] if len(sys.argv) > 1 else 'out/px'
FW, FH = 324, 190
import os; os.makedirs(OUT, exist_ok=True)
# palette from the real sprite (opaque pixels only)
sp = Image.open(SPRITE).convert('RGBA'); a = np.array(sp)
opq = a[a[..., 3] > 200][:, :3]
pal_img = Image.fromarray(opq.reshape(1, -1, 3).astype(np.uint8), 'RGB').quantize(colors=48, method=Image.Quantize.MEDIANCUT)
pal = np.array(pal_img.getpalette()[:48 * 3]).reshape(-1, 3)
outline = pal[np.argmin(pal.sum(1))]
from PIL import ImageEnhance
def grade(tile):   # the render is flatter than the hand-drawn sprite: lift contrast and colour a little
    rgb = tile.convert('RGB'); a = tile.getchannel('A')
    rgb = ImageEnhance.Contrast(rgb).enhance(1.18); rgb = ImageEnhance.Color(rgb).enhance(1.22)
    out = rgb.convert('RGBA'); out.putalpha(a); return out
def post(tile):
    t = np.array(grade(tile)).astype(np.int32)
    al = t[..., 3] > 110
    rgb = t[..., :3]
    # nearest palette colour
    flat = rgb[al]
    d = ((flat[:, None, :] - pal[None, :, :]) ** 2).sum(2)
    q = np.zeros_like(rgb); q[al] = pal[d.argmin(1)]
    o = np.zeros((*al.shape, 4), np.uint8); o[al, :3] = q[al]; o[al, 3] = 255
    # 1px outline outside the silhouette
    ring = np.zeros_like(al)
    for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        ring |= np.roll(np.roll(al, dy, 0), dx, 1)
    ring &= ~al
    o[ring, :3] = outline; o[ring, 3] = 255
    return o
meta = {}
for name in ('walk', 'idle', 'attack', 'hit'):
    im = Image.open(SRC % name).convert('RGBA')
    n = im.width // FW
    frames = [post(im.crop((i * FW, 0, (i + 1) * FW, FH))) for i in range(n)]
    sheet = np.concatenate(frames, 1)
    Image.fromarray(sheet).save(f'{OUT}/trike3d_{name}.png', optimize=True)
    meta[name] = n
print(meta, 'outline', outline)

# red team copies: the frill's blue trim becomes red, like the arena's red sheets
for name in meta:
    a = np.array(Image.open(f'{OUT}/trike3d_{name}.png')).astype(np.int32)
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    blue = (b > r + 25) & (b > g + 10) & (a[..., 3] > 0)
    a[blue, 0], a[blue, 2] = b[blue], (r[blue] * 0.6).astype(np.int32)
    a[blue, 1] = (g[blue] * 0.55).astype(np.int32)
    Image.fromarray(a.astype(np.uint8)).save(f'{OUT}/trike3d_{name}_red.png', optimize=True)
