"""Rhino 3D test page: the arena's drawn Rhino next to the one rendered from Ethan's model. python3 make_page.py out page/old rhino3d_test.html"""
import sys, os, json, base64, io, numpy as np
from PIL import Image
PX, OLDD, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
HERE = os.path.dirname(os.path.abspath(__file__))
def url(path):
    im = Image.open(path); b = io.BytesIO(); im.save(b, 'WEBP', quality=90, alpha_quality=100, method=6)
    return 'data:image/webp;base64,' + base64.b64encode(b.getvalue()).decode()
def box(path, fw):   # standing frame: body height share, feet line, middle, body width share
    a = np.array(Image.open(path).convert('RGBA'))[:, :fw, 3] > 0; ys = np.nonzero(a.any(1))[0]; xs = np.nonzero(a.any(0))[0]
    return (ys.max() - ys.min() + 1) / a.shape[0], (ys.max() + 1) / a.shape[0], (xs.min() + xs.max()) / 2 / fw, (xs.max() - xs.min() + 1) / fw
M = json.load(open(f'{PX}/rhino3d_meta.json')); fw, fh = M['frame']
oh, of, oc, ow = box(f'{OLDD}/old_rhino_blue.png', 328); nh, nf, nc, nw = box(f'{PX}/rhino3d_blue.png', fw)
OLD = {t: url(f'{OLDD}/old_rhino_{t}.png') for t in ('blue', 'red')}
OLD.update({'fw': 328, 'fh': 175, 'ratio': 175 / 328, 'bodyH': oh, 'foot': of, 'cx': oc, 'bodyWfrac': ow, 'strideFrac': 4.962 / 11.408, 'runN': 12, 'ground': of})
NEW = {t: url(f'{PX}/rhino3d_{t}.png') for t in ('blue', 'red')}
NEW.update({'fw': fw, 'fh': fh, 'ratio': fh / fw, 'bodyH': nh, 'foot': nf, 'cx': nc, 'bodyWfrac': nw, 'strideFrac': M['strideFrac'], 'runN': M['runFrames'],
            'chgStrideFrac': M['chargeStrideFrac'], 'chg': M['chgFrames'], 'chgN': M['chargeFrames'], 'atk': M['atkFrames'], 'ground': M['ground']})
page = open(os.path.join(HERE, 'page_r.html')).read().replace('__OLD__', json.dumps(OLD)).replace('__NEW__', json.dumps(NEW))
open(OUT, 'w').write(page); print(OUT, len(page) // 1024, 'KB', 'old h', round(oh, 3), 'new h', round(nh, 3), 'old w', round(ow, 3), 'new w', round(nw, 3))
