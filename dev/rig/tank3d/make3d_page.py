"""Builds the Laser Tank 3D test page: the arena's current tank next to the one rendered from Ethan's model.
Usage: python3 make3d_page.py out tank3d_test.html"""
import sys, json, base64, io, numpy as np
from PIL import Image
PX, OUT = sys.argv[1], sys.argv[2]
def url(path, webp=True):
    im = Image.open(path); b = io.BytesIO()
    if webp: im.save(b, 'WEBP', quality=92, alpha_quality=100, method=6); kind = 'webp'
    else: im.save(b, 'PNG', optimize=True); kind = 'png'
    return f'data:image/{kind};base64,' + base64.b64encode(b.getvalue()).decode()
M = json.load(open(f'{PX}/ltank_meta.json')); fw, fh = M['frame']
def box_w(path, fwid):
    a = np.array(Image.open(path).convert('RGBA'))[:, :fwid, 3] > 0; xs = np.nonzero(a.any(0))[0]; ys = np.nonzero(a.any(1))[0]; return xs.max() - xs.min() + 1, ys.max() + 1
ow, ofoot = box_w('old/laser_tank_body_blue.png', 330); nw, nfoot = box_w(f'{PX}/ltank_body_blue.png', fw)
OLD = {t: {'body': url(f'old/laser_tank_body_{t}.png', False), 'cannon': url(f'old/laser_tank_cannon_{t}.png', False), 'treads': url(f'old/laser_tank_treads_{t}.png', False)} for t in ('blue', 'red')}
OLD.update({'fw': 330, 'fh': 204, 'ratio': 204 / 330, 'pivot': [0.2042, 0.2623], 'muzzle': [0.8865, 0.3088], 'cycle': 0.9, 'k': 1.0, 'foot': ofoot / 204})
NEW = {t: {'body': url(f'{PX}/ltank_body_{t}.png'), 'cannon': url(f'{PX}/ltank_cannon_{t}.png')} for t in ('blue', 'red')}
k = (ow / 330) / (nw / fw)   # same tank length on screen as the old one
NEW.update({'link': round(1.08 * np.cos(np.radians(20)) * 75 / 2 / fw, 5), 'idleN': M['cannonFrames']['idle'], 'fireN': M['cannonFrames']['fire'], 'fw': fw, 'fh': fh, 'ratio': fh / fw, 'pivot': M['pivot'], 'muzzle': M['muzzle'], 'cycle': 0.9, 'k': round(k, 4), 'foot': nfoot / fh})
page = open('page3d.html').read().replace('__OLD__', json.dumps(OLD)).replace('__NEW__', json.dumps(NEW))
open(OUT, 'w').write(page); print(OUT, len(page) // 1024, 'KB', 'k', round(k, 3), 'foot', NEW['foot'], OLD['foot'])
