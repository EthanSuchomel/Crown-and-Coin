"""Griffin 3D test page: the arena's drawn Griffin next to the one rendered from Ethan's model. python3 make_page.py out OLDDIR griffin3d_test.html"""
import sys, os, json, base64, io, numpy as np
from PIL import Image
PX, OLDD, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
HERE = os.path.dirname(os.path.abspath(__file__))
def url(path, scale=1.0):
    im = Image.open(path)
    if scale != 1.0: n = im.width // FW0; im = im.resize((round(FW0 * scale) * n, round(im.height * scale)), Image.LANCZOS)   # whole pixels per frame
    b = io.BytesIO(); im.save(b, 'WEBP', quality=90, alpha_quality=100, method=6)
    return 'data:image/webp;base64,' + base64.b64encode(b.getvalue()).decode()
def box(path, fw):   # standing frame: body height share, feet line, middle, body width share
    a = np.array(Image.open(path).convert('RGBA'))[:, :fw, 3] > 0; ys = np.nonzero(a.any(1))[0]; xs = np.nonzero(a.any(0))[0]
    return (ys.max() - ys.min() + 1) / a.shape[0], (ys.max() + 1) / a.shape[0], (xs.min() + xs.max()) / 2 / fw, (xs.max() - xs.min() + 1) / fw
M = json.load(open(f'{PX}/griffin3d_meta.json')); fw, fh = M['frame']; FW0 = fw
oh, of, oc, ow = box(f'{OLDD}/griffin_walk_blue.png', 196); nh, nf, nc, nw = box(f'{PX}/griffin3d_walk_blue.png', fw)
OLD = {s: {t: url(f'{OLDD}/griffin_{s}_{t}.png') for t in ('blue', 'red')} for s in ('hover', 'soar', 'walk')}
OLD.update({'fw': 196, 'fh': 192, 'ratio': 192 / 196, 'bodyH': oh, 'ground': of, 'cx': oc, 'bodyWfrac': ow, 'runN': 8})
SC = 0.6   # the page shows the new frames at about the game's size (the sheets themselves stay full size)
NEW = {s: {t: url(f'{PX}/griffin3d_{s}_{t}.png', SC) for t in ('blue', 'red')} for s in ('hover', 'soar', 'walk', 'bite', 'claw', 'airclaw')}
fw, fh = round(fw * SC), round(fh * SC)
NEW.update({'fw': fw, 'fh': fh, 'ratio': fh / fw, 'bodyH': nh, 'ground': nf, 'cx': nc, 'bodyWfrac': nw, 'strideFrac': M['strideFrac'], 'runN': M['walkN']})
page = open(os.path.join(HERE, 'page_gr.html')).read().replace('__OLD__', json.dumps(OLD)).replace('__NEW__', json.dumps(NEW))
open(OUT, 'w').write(page); print(OUT, len(page) // 1024, 'KB', 'old h', round(oh, 3), 'new h', round(nh, 3), 'old w', round(ow, 3), 'new w', round(nw, 3))
