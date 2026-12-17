# helpers shared by tank_post.py and tank_post2.py
import numpy as np
from PIL import Image, ImageFilter
OW, SHARP = 1, 1.0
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
def glow_mask(a):   # the model's red glow (lines on the cannon, ring edges, deck cracks)
    f = a[..., :3].astype(np.float32); r, g, b = f[..., 0], f[..., 1], f[..., 2]
    return (a[..., 3] > 0) & (r > 60) & (r > 1.5 * g) & (r > 1.25 * b)
def to_blue(a):
    o = a.copy(); m = glow_mask(a); o[m, 0], o[m, 2] = a[m, 2], a[m, 0]
    # push the swapped colour a little toward cyan, like the Robots' blue trim
    o[m, 1] = np.clip(a[m, 1].astype(np.int32) + (a[m, 0].astype(np.int32) - a[m, 1]) // 3, 0, 255); return o
