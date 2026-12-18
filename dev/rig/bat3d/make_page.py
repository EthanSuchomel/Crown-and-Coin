"""Bat & Desmodus 3D test page: the arena's drawn flyers next to the ones rendered from Ethan's models.
python3 make_page.py out bats3d_test.html"""
import sys, json, base64, io, numpy as np
from PIL import Image
PX, OUT = sys.argv[1], sys.argv[2]
def url(im):
    b = io.BytesIO(); im.save(b, 'WEBP', quality=90, alpha_quality=100, method=6); return 'data:image/webp;base64,' + base64.b64encode(b.getvalue()).decode()
def boxes(path, fw, n):   # per frame: alpha box; returns widths, heights and the body-ish centre (alpha centroid)
    a = np.array(Image.open(path).convert('RGBA'))[..., 3] > 0; out = []
    for i in range(n):
        f = a[:, i * fw:(i + 1) * fw]; ys, xs = np.nonzero(f); out.append((xs.min(), xs.max(), ys.min(), ys.max(), xs.mean() / fw, ys.mean() / f.shape[0]))
    return out
UN = {'bat': dict(old=(198, 167), name='bat3d', flap=1.4, lunge=0.3), 'gbat': dict(old=(281, 257), name='gbat3d', flap=2.1, lunge=0.6)}
D = {}
for u, c in UN.items():
    ow, oh = c['old']; ob = boxes(f'old_{u}_blue.png', ow, 16)
    M = json.load(open(f'{PX}/{c["name"]}_meta.json')); fw, fh = M['frame']; nb = boxes(f'{PX}/{c["name"]}_blue.png', fw, 24)
    span_o = np.median([np.sqrt((b[1] - b[0]) * (b[3] - b[2])) for b in ob]); span_n = np.median([np.sqrt((b[1] - b[0]) * (b[3] - b[2])) for b in nb[:16]])   # same size on screen (typical box)
    OLDK = 1.4 if u == 'bat' else 1.15
    # the old frames hold the body still: anchor every old frame at its frame 0 centroid; new frames at the model's body centre
    c0 = (ob[0][4], ob[0][5])
    D[u] = {'old': {t: url(Image.open(f'old_{u}_{t}.png')) for t in ('blue', 'red')}, 'nw': {t: url(Image.open(f'{PX}/{c["name"]}_{t}.png')) for t in ('blue', 'red')},
            'oldD': {'fw': ow, 'fh': oh, 'k': OLDK, 'cx': [c0[0]], 'cy': [c0[1]]},
            'newD': {'fw': fw, 'fh': fh, 'k': OLDK * span_o / span_n * (1.25 if u == 'bat' else 1.0), 'cx': [b[0] for b in M['body']], 'cy': [b[1] for b in M['body']]},
            'flap': c['flap'], 'lunge': c['lunge'], 'atkSteps': [0.125, 0.25, 0.375, 0.5, 0.625, 0.75, 0.875], 'shadow': 50 if u == 'bat' else 75}
    print(u, 'span old', span_o, 'new', span_n, 'k', round(OLDK * span_o / span_n, 3))
page = open('page_bats.html').read().replace('__UNITS__', json.dumps(D))
open(OUT, 'w').write(page); print(OUT, len(page) // 1024, 'KB')
