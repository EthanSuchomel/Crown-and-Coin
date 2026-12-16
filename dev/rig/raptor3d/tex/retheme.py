"""Re-themes the Megaraptor model's texture to match the game's Megaraptor sprite (dino/mega_blue.png).
Ethan (2026-12-15): the 3D Megaraptor looked off theme next to the game art: the stripes and pattern too faint, and
the look too soft. The texture is a UV map, so nothing moves: every pixel keeps its place and only its colour changes.
  1. lightness matched to the sprite's (in Lab): darker darks and brighter lights, like the sprite's strong stripes
  2. local contrast: the stripes, scales and muscle lines are pushed out from their surroundings
  3. the model's own colours, a little richer
Usage: python3 retheme.py <texture in> <sprite png> <texture out> [local-contrast amount] [chroma] [radius px]"""
import sys, numpy as np
from PIL import Image
from skimage import color
from scipy.ndimage import gaussian_filter
src, spr, out = sys.argv[1:4]; AMT = float(sys.argv[4]) if len(sys.argv) > 4 else 0.9
t = np.array(Image.open(src).convert('RGB')).astype(np.float32) / 255
s = np.array(Image.open(spr).convert('RGBA')).astype(np.float32) / 255
sp = s[s[..., 3] > 0.99][:, :3]
sp = sp[(sp.max(1) > 0.06)]                                   # leave out the sprite's black outline pixels
lt = color.rgb2lab(t); ls = color.rgb2lab(sp[None])[0]
# 1. lightness: match the sprite's distribution
def match(a, ref):   # map a's values onto ref's distribution (quantile mapping)
    q = np.linspace(0, 100, 1001); return np.interp(a, np.percentile(a, q), np.percentile(ref, q))
L = match(lt[..., 0], ls[:, 0])
# 2. local contrast (unsharp mask on lightness), radius about the width of a stripe in the texture
blur = gaussian_filter(L, float(sys.argv[6]) if len(sys.argv) > 6 else 20)
L = np.clip(L + AMT * (L - blur), 0, 100)
# 3. colour: the model's own hues, a little richer (like the sprite's greens)
CHROMA = float(sys.argv[5]) if len(sys.argv) > 5 else 1.15
ab = lt[..., 1:] * CHROMA
# keep the strong colours as they are (blue armbands, red mouth, orange eyes): only re-theme the muted greens/creams
chroma = np.hypot(lt[..., 1], lt[..., 2]); keep = np.clip((chroma - 30) / 15, 0, 1)[..., None]
ab = ab * (1 - keep) + lt[..., 1:] * keep
L = L * (1 - keep[..., 0]) + lt[..., 0] * keep[..., 0]
rgb = np.clip(color.lab2rgb(np.dstack([L, ab])), 0, 1)
Image.fromarray((rgb * 255).round().astype(np.uint8)).save(out, quality=95)
print('saved', out)
