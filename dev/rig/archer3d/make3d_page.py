"""Robot Archer 3D test page: the arena's Archer next to the one rendered from Ethan's model. python3 make3d_page.py out archer3d_test.html"""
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
M = json.load(open(f'{PX}/archer3d_meta.json')); fw, fh = M['frame']
oh, of, oc = box('old/archer_blue.png', 144); nh, nf, nc = box(f'{PX}/archer3d_blue.png', fw)
OLD = {t: url(f'old/archer_{t}.png', False) for t in ('blue', 'red')}
OLD.update({'fw': 144, 'fh': 154, 'ratio': 154 / 144, 'bodyH': oh, 'foot': of, 'cx': oc, 'runN': 8, 'muzzles': [[0.8758, 0.4172], [0.6359, 0.3917]]})
NEW = {t: url(f'{PX}/archer3d_{t}.png') for t in ('blue', 'red')}
NEW.update({'fw': fw, 'fh': fh, 'ratio': fh / fw, 'bodyH': nh, 'foot': nf, 'cx': nc, 'strideFrac': M['strideFrac'], 'runN': M['runFrames'], 'muzzles': M['muzzles'], 'atkN': M['atkFrames'], 'shots': M['shotFrames']})
page = open('page3d.html').read().replace('__OLD__', json.dumps(OLD)).replace('__NEW__', json.dumps(NEW))
open(OUT, 'w').write(page); print(OUT, len(page) // 1024, 'KB', 'old h', round(oh, 3), 'new h', round(nh, 3))
