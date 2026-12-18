"""Robot Drone 3D test page: the arena's Drone next to the one rendered from Ethan's model. python3 make3d_page.py out drone3d_test.html"""
import sys, json, base64, io, numpy as np
from PIL import Image
PX, OUT = sys.argv[1], sys.argv[2]
def url(path, webp=True):
    im = Image.open(path); b = io.BytesIO()
    if webp: im.save(b, 'WEBP', quality=92, alpha_quality=100, method=6); kind = 'webp'
    else: im.save(b, 'PNG', optimize=True); kind = 'png'
    return f'data:image/{kind};base64,' + base64.b64encode(b.getvalue()).decode()
def ball(path, fw):   # the ball: its height share of the frame, its bottom, its middle (rows below the rotor's hub)
    a = np.array(Image.open(path).convert('RGBA'))[:, :fw, 3] > 0; h = a.shape[0]
    wid = a.sum(1); rows = np.nonzero(wid > 0.45 * wid.max())[0]          # the ball's rows (the widest band is the ball)
    rows = rows[rows > h * 0.3]; b0, b1 = rows.min(), rows.max()
    ys = np.nonzero(a.any(1))[0]; bot = ys.max() + 1
    xs = np.nonzero(a[b0:b1].any(0))[0]
    return (bot - b0) / h, bot / h, (xs.min() + xs.max()) / 2 / fw
M = json.load(open(f'{PX}/drone3d_meta.json')); fw, fh = M['frame']
ob, obot, oc = ball('old/drone_blue.png', 101); nb, nbot, nc = ball(f'{PX}/drone3d_blue.png', fw)
OLD = {t: url(f'old/drone_{t}.png', False) for t in ('blue', 'red')}
OLD.update({'fw': 101, 'fh': 96, 'ratio': 96 / 101, 'ballH': ob, 'ballBot': obot, 'cx': oc})
NEW = {t: url(f'{PX}/drone3d_{t}.png') for t in ('blue', 'red')}
NEW.update({'fw': fw, 'fh': fh, 'ratio': fh / fw, 'ballH': nb, 'ballBot': nbot, 'cx': nc, 'lens': M['lens']})
page = open('page3d.html').read().replace('__OLD__', json.dumps(OLD)).replace('__NEW__', json.dumps(NEW))
open(OUT, 'w').write(page); print(OUT, len(page) // 1024, 'KB', 'old ball', round(ob, 3), 'new ball', round(nb, 3))
