"""Palaeoloxodon 3D test page: the arena's drawn one next to the one rendered from Ethan's model. python3 make3d_page.py out eleph3d_test.html"""
import sys, os, json, base64, io, numpy as np
from PIL import Image
PX, OUT = sys.argv[1], sys.argv[2]
# the drawn War Trumpet pose (the game's ESHOUT pictures), shown the way the game does: in place of the sprite,
# left 11.303%, width 81.333% of the unit, standing on its bottom
_a = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', 'arena.html')).read()
_i = _a.find('const ESHOUT='); OLD_SHOUT = json.loads(_a[_i + len('const ESHOUT='):_a.find('};', _i) + 1])
def url(path, webp=True):
    im = Image.open(path); b = io.BytesIO()
    if webp: im.save(b, 'WEBP', quality=90, alpha_quality=100, method=6); kind = 'webp'
    else: im.save(b, 'PNG', optimize=True); kind = 'png'
    return f'data:image/{kind};base64,' + base64.b64encode(b.getvalue()).decode()
def box(path, fw):   # standing frame: body height share, feet line, middle, body width share
    a = np.array(Image.open(path).convert('RGBA'))[:, :fw, 3] > 0; ys = np.nonzero(a.any(1))[0]; xs = np.nonzero(a.any(0))[0]
    return (ys.max() - ys.min() + 1) / a.shape[0], (ys.max() + 1) / a.shape[0], (xs.min() + xs.max()) / 2 / fw, (xs.max() - xs.min() + 1) / fw
M = json.load(open(f'{PX}/eleph3d_meta.json')); fw, fh = M['frame']
oh, of, oc, ow = box('old/eleph_blue.png', 478); nh, nf, nc, nw = box(f'{PX}/eleph3d_blue.png', fw)
OLD = {t: url(f'old/eleph_{t}.png', True) for t in ('blue', 'red')}
OLD.update({'fw': 478, 'fh': 304, 'ratio': 304 / 478, 'bodyH': oh, 'foot': of, 'cx': oc, 'bodyWfrac': ow, 'strideFrac': 4.14 / 19.432, 'runN': 12, 'atk': 13, 'atk2': 19, 'shout': OLD_SHOUT})
NEW = {t: url(f'{PX}/eleph3d_{t}.png') for t in ('blue', 'red')}
NEW.update({'fw': fw, 'fh': fh, 'ratio': fh / fw, 'bodyH': nh, 'foot': nf, 'cx': nc, 'bodyWfrac': nw, 'strideFrac': M['strideFrac'], 'runN': M['runFrames'], 'atk': M['atkFrames'], 'atk2': M['atk2Frames'], 'tr': M['trumpetFrames'], 'trN': M['trumpetN']})
# where the sound rings start on the new one: the raised trunk in the trumpet frame (highest point past the horn)
_t = np.array(Image.open(f'{PX}/eleph3d_blue.png').convert('RGBA'))[:, (M['trumpetFrames'] + 2) * fw:(M['trumpetFrames'] + 3) * fw, 3] > 0
_x0 = int(fw * 0.66); _ys, _xs = np.nonzero(_t[:, _x0:]); _k = _ys.argmin(); NEW['mouth'] = [round((_xs[_k] + _x0) / fw, 4), round(_ys[_k] / fh + 0.06, 4)]
page = open('page3d.html').read().replace('__OLD__', json.dumps(OLD)).replace('__NEW__', json.dumps(NEW))
open(OUT, 'w').write(page); print(OUT, len(page) // 1024, 'KB', 'old h', round(oh, 3), 'new h', round(nh, 3))
