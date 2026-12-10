"""Builds the arena's Triceratops sheet from the 3D-rendered frames.
Layout (what arena.html's walkSheet code expects): frame 0 standing, frames 1-12 the walk (every other of the
24 rendered walk frames), frames 13-20 the horn attack (8 of the 20 rendered attack frames).
Frames are cropped top and bottom so the feet sit at the bottom like the old sheet."""
import json, numpy as np
from PIL import Image
SH = '../sheets/'
meta = json.load(open(SH + 'trike3d_meta.json')); FW, FH = meta['frame']
WALK = list(range(0, 24, 2))
ATK = [2, 5, 7, 9, 10, 11, 13, 16]          # the horns hit on rendered frame 10
def frames(name, team):
    im = Image.open(SH + f'trike3d_{name}{"" if team == "blue" else "_red"}.webp').convert('RGBA')
    return [im.crop((i * FW, 0, (i + 1) * FW, FH)) for i in range(im.width // FW)]
out = {}
for team in ('blue', 'red'):
    idle, walk, atk = frames('idle', team), frames('walk', team), frames('attack', team)
    out[team] = [idle[0]] + [walk[i] for i in WALK] + [atk[i] for i in ATK]
# common crop: everything any frame draws, with the feet line at the bottom
ys = [np.nonzero(np.array(f)[..., 3].any(1))[0] for f in out['blue']]
top = int(max(0, min(y.min() for y in ys) - 2)); bot = min(FH, meta['feetY'] + 4)
bot = int(max(bot, max(y.max() for y in ys) + 1))
for team, fr in out.items():
    sheet = Image.new('RGBA', (FW * len(fr), bot - top))
    for i, f in enumerate(fr): sheet.paste(f.crop((0, top, FW, bot)), (i * FW, 0))
    sheet.save(f'../../../../dino/trike_sheet3d_{team}.webp', 'WEBP', quality=90, alpha_quality=100, method=6)
a = np.array(out['blue'][0])[..., 3] > 0; yy, xx = np.nonzero(a)
info = {'frames': len(out['blue']), 'frame': [FW, bot - top], 'idle_bbox_x': [int(xx.min()), int(xx.max())], 'top': top, 'bot': bot}
print(json.dumps(info))
