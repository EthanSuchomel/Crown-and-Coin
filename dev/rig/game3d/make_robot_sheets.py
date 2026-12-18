# The five 3D Robot units -> game sheets (robot/<name>_sheet3d_<team>.webp) + robot_sheets.json for patch_arena_robots.py.
# Each test page's sheets are padded left/right so the standing body sits in the middle of the frame (the ground patch
# and stun stars then sit under/over it whichever way the unit faces). The numbers place the new picture so the unit
# stands where, and as big as, the drawn one did: the same standing height (the Laser Tank: the same length), the body's
# middle at the same spot, the feet on the same line.
import json, numpy as np
from PIL import Image
R = '../'
OUT = '../../../robot/'
UNITS = {   # key: (name, new sheet dir, sheet stem, meta, old sheet, old frame width, w (field), match)
    'robot':   dict(name='brawler', new=R + 'brawler3d/out/brawler3d_{t}.png', meta=R + 'brawler3d/out/brawler3d_meta.json', old=R + 'brawler3d/old/brawler_blue.png', ofw=166, w=2.854, match='height'),
    'rarch':   dict(name='archer', new=R + 'archer3d/out/archer3d_{t}.png', meta=R + 'archer3d/out/archer3d_meta.json', old=R + 'archer3d/old/archer_blue.png', ofw=144, w=2.632, match='height'),
    'rknight': dict(name='knight', new=R + 'knight3d/out/knight3d_{t}.png', meta=R + 'knight3d/out/knight3d_meta.json', old=R + 'knight3d/old/knight_blue.png', ofw=258, w=7.058, match='height'),
    'rlong':   dict(name='longbow', new=R + 'longbow3d/out/longbow3d_{t}.png', meta=R + 'longbow3d/out/longbow3d_meta.json', old=R + 'longbow3d/old/longbow_blue.png', ofw=216, w=5.371, match='height'),
    'rtank':   dict(name='ltank', new=R + 'tank3d/out3/ltank_body_{t}.png', cannon=R + 'tank3d/out3/ltank_cannon_{t}.png', meta=R + 'tank3d/out3/ltank_meta.json', old=R + 'tank3d/old/laser_tank_body_blue.png', ofw=330, w=19.845, match='length'),
}
def box(a):   # alpha box of one frame
    m = a[..., 3] > 0; ys = np.nonzero(m.any(1))[0]; xs = np.nonzero(m.any(0))[0]; return xs.min(), ys.min(), xs.max(), ys.max()
OUTJ = {}
import os; os.makedirs(OUT, exist_ok=True)
for key, u in UNITS.items():
    M = json.load(open(u['meta']))
    blue = np.array(Image.open(u['new'].format(t='blue')).convert('RGBA')); fh = blue.shape[0]
    n = M.get('frames') or M.get('bodyFrames'); fw = blue.shape[1] // n; assert fw * n == blue.shape[1], (key, fw, n)
    if 'frame' in M: assert M['frame'] == [fw, fh], (key, M['frame'], fw, fh)
    old = np.array(Image.open(u['old']).convert('RGBA')); ofh = old.shape[0]; ofw = u['ofw']
    ox0, oy0, ox1, oy1 = box(old[:, :ofw]); nx0, ny0, nx1, ny1 = box(blue[:, :fw])
    ocx = (ox0 + ox1 + 1) / 2 / ofw; ofoot = (oy1 + 1) / ofh
    nfoot = M['ground'][1] if 'ground' in M else (ny1 + 1) / fh
    c = (nx0 + nx1 + 1) / 2; W2 = int(np.ceil(2 * max(c, fw - c))); W2 += W2 % 2; pl = int(round(W2 / 2 - c)); pr = W2 - fw - pl
    if u['match'] == 'height': artW = u['w'] * ((oy1 - oy0 + 1) / ofw) * (W2 / (ny1 - ny0 + 1))
    else: artW = u['w'] * ((ox1 - ox0 + 1) / ofw) * (W2 / (nx1 - nx0 + 1))
    Hold = u['w'] * ofh / ofw; Hnew = artW * fh / W2
    drop = ((1 - nfoot) * Hnew - (1 - ofoot) * Hold) / Hnew          # move the picture down this share of its height
    X = lambda fx: (fx * fw + pl) / W2                                 # old-frame fraction -> padded-frame fraction
    d = dict(file=u['name'], frames=n, frame=[W2, fh], artW=round(artW, 3), dx=round(u['w'] * (ocx - 0.5), 4), drop=round(drop, 4),
             hold=round(Hold, 4), hnew=round(Hnew, 4), bodyHold=round(u['w'] * (oy1 - oy0 + 1) / ofw, 4), ocx=round(ocx, 4))
    if 'strideFrac' in M: d['stride'] = round(M['strideFrac'] * fw / W2 * artW, 3)
    if key == 'rtank': d['stride'] = round(0.08769 * fw / W2 * artW, 3)
    if 'muzzles' in M: d['muzzles'] = [[round(X(mx), 4), my] for mx, my in M['muzzles']]
    if key == 'rknight': d['glowX'] = round(X((M['cardAt'][0][0] + 0.8 * 258 - 159) / fw), 4)
    if key == 'rtank': d.update(pivot=[round(X(M['pivot'][0]), 4), M['pivot'][1]], muzzle=[round(X(M['muzzle'][0]), 4), M['muzzle'][1]], cannon=M['cannonFrames'])
    for t in ('blue', 'red'):
        for src, nm in ((u['new'], 'sheet3d'),) + (((u['cannon'], 'cannon3d'),) if 'cannon' in u else ()):
            a = np.array(Image.open(src.format(t=t)).convert('RGBA')); k = a.shape[1] // fw
            fr = [np.pad(a[:, i * fw:(i + 1) * fw], ((0, 0), (pl, pr), (0, 0))) for i in range(k)]
            Image.fromarray(np.concatenate(fr, 1)).save(f'{OUT}{u["name"]}_{nm}_{t}.webp', 'WEBP', quality=90, alpha_quality=100, method=6)
            if t == 'blue': d[nm + 'N'] = k
    OUTJ[key] = d; print(key, d)
json.dump(OUTJ, open('robot_sheets.json', 'w'), indent=1)
