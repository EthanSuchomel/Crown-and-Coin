"""Godot: the browser's 3D-rendered unit sheets (dino/, robot/, mammal/, myth/) for art/arena3d/, as s3_<name>_<team>.webp.
Sheets wider than 8192 px are put in rows (arena_view.gd works the columns out from the frame size, T.fsize).
Run from the repo root: python3 dev/godot-dec20/art3d.py OUT_FOLDER"""
from PIL import Image
import math, os, sys
OUT = sys.argv[1]
SRC = {'pachy': ('dino/pachy_sheet3d_{t}.webp', 21), 'dilo': ('dino/dilo_sheet3d_{t}.webp', 21), 'mega': ('dino/mega_sheet3d_{t}.webp', 21),
       'trike': ('dino/trike_sheet3d_{t}.webp', 21), 'stego': ('dino/stego_sheet3d_{t}.webp', 23), 'alamo': ('dino/alamo_sheet3d_{t}.webp', 21),
       'ptero': ('dino/ptero_sheet3d_{t}.webp', 24), 'brawler': ('robot/brawler_sheet3d_{t}.webp', 19), 'archer': ('robot/archer_sheet3d_{t}.webp', 18),
       'knight': ('robot/knight_sheet3d_{t}.webp', 18), 'longbow': ('robot/longbow_sheet3d_{t}.webp', 10), 'ltank': ('robot/ltank_sheet3d_{t}.webp', 7),
       'ltankc': ('robot/ltank_cannon3d_{t}.webp', 14), 'ape': ('mammal/ape_sheet3d_{t}.webp', 23), 'porc': ('mammal/porc_sheet3d_{t}.webp', 23),
       'rhino': ('mammal/rhino_sheet3d_{t}.webp', 35), 'eleph': ('mammal/eleph_sheet3d_{t}.webp', 34), 'bat': ('mammal/bat_sheet3d_{t}.webp', 24),
       'gbat': ('mammal/gbat_sheet3d_{t}.webp', 24), 'minion': ('myth/minion_sheet3d_{t}.webp', 23), 'mage': ('myth/mage_sheet3d_{t}.webp', 25),
       'minotaur': ('myth/minotaur_sheet3d_{t}.webp', 23)}
for m, n in [('hover', 24), ('soar', 24), ('walk', 17), ('bite', 16), ('claw', 16), ('airclaw', 16)]:
    SRC['griffin_' + m] = ('myth/griffin3d_%s_{t}.webp' % m, n)
for m, n in [('hover', 24), ('soar', 24), ('breath', 16), ('walk', 17), ('swipe', 16)]:
    SRC['dragon_' + m] = ('myth/dragon3d_%s_{t}.webp' % m, n)
os.makedirs(OUT, exist_ok=True)
for k, (pat, n) in SRC.items():
    for t in ('blue', 'red'):
        im = Image.open(pat.format(t=t)).convert('RGBA'); W, H = im.size
        assert W % n == 0, (k, W, n); fw = W // n
        rows = math.ceil(W / 8192); cols = math.ceil(n / rows)
        out = im
        if rows > 1:
            out = Image.new('RGBA', (cols * fw, rows * H), (0, 0, 0, 0))
            for i in range(n):
                out.paste(im.crop((i * fw, 0, (i + 1) * fw, H)), ((i % cols) * fw, (i // cols) * H))
        out.save(f'{OUT}/s3_{k}_{t}.webp', 'WEBP', quality=95, method=6)
print('ok')
