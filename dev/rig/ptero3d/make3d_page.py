"""Builds the Pterodactyl 3D test page: the arena's current wings-up/wings-down pictures next to the frames rendered
from Ethan's 3D model in Blender. Usage: python3 make3d_page.py out/px out/ptero3d_test.html"""
import sys, json, base64, io, numpy as np
from PIL import Image
PX, OUT = sys.argv[1], sys.argv[2]
def url(path, webp=True):
    im = Image.open(path); b = io.BytesIO()
    if webp: im.save(b, 'WEBP', quality=92, alpha_quality=100, method=6); kind = 'webp'
    else: im.save(b, 'PNG', optimize=True); kind = 'png'
    return f'data:image/{kind};base64,' + base64.b64encode(b.getvalue()).decode()
old = {c: {k: url(f'old/ptero_{k}_{c}.png', False) for k in ('up', 'down')} for c in ('blue', 'red')}
meta = json.load(open(f'{PX}/ptero3d_meta.json')); FW = meta['frame'][0]
new = {mv: {'blue': url(f'{PX}/ptero3d_{mv}.png'), 'red': url(f'{PX}/ptero3d_{mv}_red.png'), 'n': Image.open(f'{PX}/ptero3d_{mv}.png').width // FW}
       for mv in ('idle', 'walk', 'attack', 'hit')}
# same wingspan on screen as the old picture: width of the old wings-up picture vs the new first fly frame
wo = np.nonzero((np.array(Image.open('old/ptero_up_blue.png'))[..., 3] > 0).any(0))[0]
wn = np.nonzero((np.array(Image.open(f'{PX}/ptero3d_walk.png'))[:, :FW, 3] > 0).any(0))[0]
newk = (wo.max() - wo.min() + 1) / (wn.max() - wn.min() + 1)
page = open('page3d.html').read().replace('__META__', json.dumps(meta)).replace('__OLD__', json.dumps(old)).replace('__NEW__', json.dumps(new)).replace('__NEWK__', f'{newk:.4f}')
open(OUT, 'w').write(page); print(OUT, len(page) // 1024, 'KB', 'newk', round(newk, 3))
