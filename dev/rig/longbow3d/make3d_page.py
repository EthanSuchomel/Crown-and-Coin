"""Robot Longbow 3D test page: the arena's Longbow next to the one rendered from Ethan's model. python3 make3d_page.py out longbow3d_test.html"""
import sys, json, base64, io, numpy as np
from PIL import Image
PX, OUT = sys.argv[1], sys.argv[2]
def url(path, webp=True):
    im = Image.open(path); b = io.BytesIO()
    if webp: im.save(b, 'WEBP', quality=92, alpha_quality=100, method=6); kind = 'webp'
    else: im.save(b, 'PNG', optimize=True); kind = 'png'
    return f'data:image/{kind};base64,' + base64.b64encode(b.getvalue()).decode()
def box(path, fw):   # standing frame: height share, feet line, middle
    a = np.array(Image.open(path).convert('RGBA'))[:, :fw, 3] > 0; ys = np.nonzero(a.any(1))[0]; xs = np.nonzero(a.any(0))[0]
    return (ys.max() - ys.min() + 1) / a.shape[0], (ys.max() + 1) / a.shape[0], (xs.min() + xs.max()) / 2 / fw
M = json.load(open(f'{PX}/longbow3d_meta.json')); fw, fh = M['frame']
oh, of, oc = box('old/longbow_blue.png', 216); nh, nf, nc = box(f'{PX}/longbow3d_blue.png', fw)
OLD = {t: url(f'old/longbow_{t}.png', False) for t in ('blue', 'red')}
OLD.update({'fw': 216, 'fh': 187, 'ratio': 187 / 216, 'bodyH': oh, 'foot': of, 'cx': oc, 'runN': 6, 'muzzles': [[0.9213, 0.3378], [0.4572, 0.3378]]})
# the shadow's spread: the treads' lower outline in the standing frame (its bottom 22%)
_a = np.array(Image.open(f'{PX}/longbow3d_blue.png'))[:, :fw, 3] > 0; _b = np.nonzero(_a[int(fh * 0.78):].any(0))[0]
SH = [round(float((_b.min() + _b.max()) / 2 / fw), 4), round(float((_b.max() - _b.min()) / 2 / fw), 4)]
NEW = {t: url(f'{PX}/longbow3d_{t}.png') for t in ('blue', 'red')}
NEW.update({'fw': fw, 'fh': fh, 'ratio': fh / fw, 'bodyH': nh, 'foot': nf, 'cx': nc, 'strideFrac': M['strideFrac'], 'runN': M['runFrames'], 'muzzles': M['muzzles'], 'ground': M['ground'], 'shadow': SH})
page = open('page3d.html').read().replace('__OLD__', json.dumps(OLD)).replace('__NEW__', json.dumps(NEW))
open(OUT, 'w').write(page); print(OUT, len(page) // 1024, 'KB', 'old h', round(oh, 3), 'new h', round(nh, 3))
