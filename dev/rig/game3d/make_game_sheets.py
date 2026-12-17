"""Builds the arena sheets for the 3D-rendered dinosaurs (like trike3d/game/make_game_sheet.py).
Layout per unit (what arena.html's walkSheet code expects): frame 0 standing (idle frame 0), frames 1-12 the walk
(every other of the 24 rendered walk frames), then the attack frames picked below. Frames are cropped top and
bottom (feet at the bottom, room for the tallest pose on top). Prints each unit's arena numbers:
  artW   - the element width that keeps the animal as wide on the field as its old picture
  ratio  - h/w with h the standing animal's height (feet to top)
  stride - field units walked per 12-frame walk cycle so the planted feet don't slide:
           one cycle moves the body 2A/STANCE metres (A half-stride, STANCE the planted share of the cycle),
           and ORTHO metres span the frame, shown artW*1.06 wide
  atkSteps - when each attack frame starts (share of lungeDur): the impact frame starts just before strikeAt"""
import json, numpy as np
from PIL import Image
R = '../'; OUT = '../../../dino/'
U = {   # key: sheets dir, prefix, old picture (sheet, frames) or old artW, old artW, walk metres per cycle, ortho, attack picks, impact, (lungeDur, strikeAt)
 'galli': dict(d='pachy3d', p='pachy3d', name='pachy', old=('pachy_sheet_blue.png', 13), artW=7.538, D=1.7/0.58, ortho=11.2,
               atk=[3, 5, 7, 8, 9, 11, 13, 16], hit=9, lunge=(.32, .14)),
 'dilo': dict(d='dilo3d', p='dilo3d', name='dilo', old=('dilo_sheet_blue.png', 12), artW=7.31, D=1.6/0.58, ortho=11.2,
               atk=[3, 5, 7, 8, 9, 11, 13, 16], hit=9, lunge=(.3, .12)),
 'mega': dict(d='raptor3d', p='raptor3d', name='mega', old=('mega_sheet_blue.png', 13), artW=10.821, D=1.7/0.58, ortho=11.2,
               atk=[3, 5, 7, 9, 10, 12, 14, 17], hit=10, lunge=(.4, .18)),
 'quetz': dict(d='stego3d', p='stego3d', name='stego', old=('stego_sheet_blue.png', 13), artW=15.375, D=1.0/0.62, ortho=11.2,
               atk=[3, 6, 8, 10, 12, 13, 15, 19, 23, 27], hit=13, lunge=(.9, .4)),
 'alamo': dict(d='alamo3d_v2', p='alamo3d', name='alamo', old=None, artW=21, D=0.56/0.62, ortho=11.5,
               atk=[3, 6, 9, 11, 13, 15, 18, 21], hit=13, lunge=(.6, .3)),
}
def oldwidth(u):
    if u['old'] is None:   # the Alamosaurus' old picture: the full sprite with its legs, shown 106% of the element
        a = np.array(Image.open(R + 'alamo3d/old/alamosaurus_full_blue.png').convert('RGBA'))[..., 3] > 0
        xs = np.nonzero(a.any(0))[0]; return u['artW'] * 1.06 * (xs.max() - xs.min() + 1) / a.shape[1]
    im = np.array(Image.open(OUT + u['old'][0]).convert('RGBA')); fw = im.shape[1] // u['old'][1]
    a = im[:, :fw, 3] > 0; xs = np.nonzero(a.any(0))[0]
    return u['artW'] * 1.06 * (xs.max() - xs.min() + 1) / fw
res = {}
for key, u in U.items():
    sh = R + u['d'] + '/sheets/'; meta = json.load(open(sh + u['p'] + '_meta.json')); FW, FH = meta['frame']
    def frames(name, team):
        im = Image.open(sh + f'{u["p"]}_{name}{"" if team == "blue" else "_red"}.webp').convert('RGBA')
        return [im.crop((i * FW, 0, (i + 1) * FW, FH)) for i in range(im.width // FW)]
    out = {}
    for team in ('blue', 'red'):
        idle, walk, atk = frames('idle', team), frames('walk', team), frames('attack', team)
        out[team] = [idle[0]] + [walk[i] for i in range(0, 24, 2)] + [atk[i] for i in u['atk']]
    ys = [np.nonzero(np.array(f)[..., 3].any(1))[0] for f in out['blue']]
    top = int(max(0, min(y.min() for y in ys) - 2)); bot = int(max(min(FH, meta['feetY'] + 4), max(y.max() for y in ys) + 1))
    for team, fr in out.items():
        s = Image.new('RGBA', (FW * len(fr), bot - top))
        for i, f in enumerate(fr): s.paste(f.crop((0, top, FW, bot)), (i * FW, 0))
        s.save(f'{OUT}{u["name"]}_sheet3d_{team}.webp', 'WEBP', quality=90, alpha_quality=100, method=6)
    a0 = np.array(out['blue'][0])[..., 3] > 0; xs = np.nonzero(a0.any(0))[0]; yy = np.nonzero(a0.any(1))[0]
    artW = oldwidth(u) / (1.06 * (xs.max() - xs.min() + 1) / FW)
    hstand = artW * 1.06 * (meta['feetY'] - yy.min()) / FW
    stride = u['D'] * artW * 1.06 / u['ortho']
    # attack timing: rendered frame r plays at share q(r) of the lunge (impact frame at strikeAt)
    N = meta['frames']['attack']; I = u['hit']; s_ = u['lunge'][1] / u['lunge'][0]
    q = lambda r: s_ * r / I if r <= I else s_ + (1 - s_) * (r - I) / (N - 1 - I)
    pk = u['atk']; steps = []
    for k in range(len(pk) - 1):
        steps.append(round(s_ - 0.02, 3) if pk[k + 1] == I else round((q(pk[k]) + q(pk[k + 1])) / 2, 3))
    res[key] = dict(file=u['name'], frames=len(out['blue']), frame=[FW, bot - top], artW=round(artW, 3), hstand=round(hstand, 3),
                    stride=round(stride, 3), atkFrames=13, atkSteps=steps, lunge=u['lunge'], top=top, bot=bot)
    if key == 'dilo':   # where the spit leaves: the snout tip in the spit frame, as a share of the element (x) and of h (y)
        f = np.array(out['blue'][13 + pk.index(I)])[..., 3] > 0
        rows = np.nonzero(f.any(1))[0]; band = f[rows.min():rows.min() + int(0.35 * (meta['feetY'] - rows.min()))]
        cx = np.nonzero(band.any(0))[0].max(); cy = rows.min() + np.nonzero(band[:, cx])[0].mean()
        res[key]['snout_px'] = [int(cx), float(cy)]
json.dump(res, open('game_sheets.json', 'w'), indent=1); print(json.dumps(res, indent=1))
