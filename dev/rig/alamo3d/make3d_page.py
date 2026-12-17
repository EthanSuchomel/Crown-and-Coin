"""Builds the Alamosaurus 3D test page: the arena's current sprite sheet next to the frames rendered from
Ethan's 3D model in Blender. Usage: python3 make3d_page.py out/px ../trike_rig_test.html"""
import sys, json, base64, io
from PIL import Image
PX, OUT = sys.argv[1], sys.argv[2]
R = '../../../'
def url(path, webp=True):
    im = Image.open(path)
    b = io.BytesIO()
    if webp: im.save(b, 'WEBP', quality=92, alpha_quality=100, method=6); kind = 'webp'
    else: im.save(b, 'PNG', optimize=True); kind = 'png'
    return f'data:image/{kind};base64,' + base64.b64encode(b.getvalue()).decode()
old = {c: url(f'old/alamosaurus_full_{c}.png', False) for c in ('blue', 'red')}   # the game's picture with its leg pieces put on
new = {}
for mv in ('idle', 'walk', 'attack', 'hit'):
    new[mv] = {'blue': url(f'{PX}/alamo3d_{mv}.png'), 'red': url(f'{PX}/alamo3d_{mv}_red.png'),
               'n': Image.open(f'{PX}/alamo3d_{mv}.png').width // json.load(open(f'{PX}/alamo3d_meta.json'))['frame'][0]}
meta = open(f'{PX}/alamo3d_meta.json').read()
page = open('page3d.html').read().replace('__META__', meta).replace('__OLD__', json.dumps(old)).replace('__NEW__', json.dumps(new))
open(OUT, 'w').write(page); print(OUT, len(page) // 1024, 'KB')
