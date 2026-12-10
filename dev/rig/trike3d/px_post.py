# Turns the Blender sprite renders into game frames in the sprite's own look:
# hard alpha edge, the sprite's own colour palette (no dithering) and a 1px dark outline.
import sys, numpy as np
from PIL import Image
SRC = '/mnt/user-data/uploads/CrownAndCoin-Godot/art3d/triceratops/renders/px/raw_%s.png'
SPRITE = '../editor/trike_full.png'
OUT = sys.argv[1] if len(sys.argv) > 1 else 'out/px'
FW, FH = 324, 190          # game frame size; the raw renders are twice this and are averaged down 2x2
SS = 2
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
def down(tile):   # 2x2 average with premultiplied alpha: steadier edges and outlines from frame to frame
    a = np.array(tile).astype(np.float32) / 255
    a[..., :3] *= a[..., 3:4]
    h, w = a.shape[0] // SS, a.shape[1] // SS
    a = a[:h * SS, :w * SS].reshape(h, SS, w, SS, 4).mean((1, 3))
    rgb = np.where(a[..., 3:4] > 1e-3, a[..., :3] / np.maximum(a[..., 3:4], 1e-3), 0)
    return Image.fromarray((np.concatenate([rgb, a[..., 3:4]], 2) * 255).clip(0, 255).astype(np.uint8), 'RGBA')
def post(tile):
    t = np.array(grade(down(tile))).astype(np.int32)
    al = t[..., 3] > 127
    # fill pinholes: a clear pixel with 3+ solid neighbours becomes solid (uses the neighbours' colour)
    nb = sum(np.roll(np.roll(al, dy, 0), dx, 1) for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)))
    hole = ~al & (nb >= 3)
    if hole.any():
        acc = sum(np.roll(np.roll(t[..., :3] * al[..., None], dy, 0), dx, 1) for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)))
        t[hole, :3] = acc[hole] // nb[hole][:, None]; al = al | hole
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
    n = im.width // (FW * SS)
    frames = [post(im.crop((i * FW * SS, 0, (i + 1) * FW * SS, FH * SS))) for i in range(n)]
    sheet = np.concatenate(frames, 1)
    Image.fromarray(sheet).save(f'{OUT}/trike3d_{name}.png', optimize=True)
    meta[name] = n
print(meta, 'outline', outline)
# where the unit stands in its frame: the middle of the body and the ground line (from the first idle frame),
# so the game can centre it on its tile and put its feet on the ground
import json
idle0 = np.array(Image.open(f'{OUT}/trike3d_idle.png'))[:, :FW, 3] > 0
ys, xs = np.nonzero(idle0)
anchor = {'frame': [FW, FH], 'centerX': int((xs.min() + xs.max()) // 2), 'feetY': int(ys.max()), 'height': int(ys.max() - ys.min()),
          'stridePx': round(1.9 * FW / 11.2, 2), 'frames': meta}   # 1.9 m per step cycle (0.95 m half-stride, all legs); ortho 11.2 m across the frame
json.dump(anchor, open(f'{OUT}/trike3d_meta.json', 'w')); print(anchor)

# red team copies: the frill's blue trim becomes red, like the arena's red sheets
for name in meta:
    a = np.array(Image.open(f'{OUT}/trike3d_{name}.png')).astype(np.int32)
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    blue = (b > r + 25) & (b > g + 10) & (a[..., 3] > 0)
    a[blue, 0], a[blue, 2] = b[blue], (r[blue] * 0.6).astype(np.int32)
    a[blue, 1] = (g[blue] * 0.55).astype(np.int32)
    Image.fromarray(a.astype(np.uint8)).save(f'{OUT}/trike3d_{name}_red.png', optimize=True)
