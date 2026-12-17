# Measures, row by row in Ethan's 2D picture, the outer widths of the near hind leg and the near front leg (between their
# dark outlines), and the far hind leg's visible back edge. Rows from the ground (y 1262) up to just under the belly.
import numpy as np, cv2, json
im = cv2.imread('/mnt/user-data/uploads/5b772c54-image.png'); g = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY).astype(int)
GROUND, BELLY = 1262, 1084
def runs(y, a, b):
    d = np.nonzero(g[y, a:b] < 80)[0] + a; r = []
    for x in d:
        if r and x - r[-1][1] <= 2: r[-1][1] = x
        else: r.append([x, x])
    return r
def edge(y, a, b, side):
    r = runs(y, a, b)
    if not r: return None
    return int(r[0][0] if side == "L" else r[-1][1])
rows = []
for y in range(1090, 1246, 2):
    hl, hr = edge(y, 1005, 1050, 'L'), edge(y, 1115, 1175, 'R')
    fl, fr = edge(y, 1383, 1420, 'L'), edge(y, 1480, 1525, 'R')
    fb = edge(y, 930, 1000, 'L')
    if None in (hl, hr, fl, fr): continue
    rows.append(dict(y=y, t=(GROUND - y) / (GROUND - BELLY), hind=hr - hl, front=fr - fl, far_off=(hl - fb) if fb else None))
json.dump(rows, open('ref_rows.json', 'w'))
for r in rows[::4]: print(r, round(r['hind'] / r['front'], 3))
h = np.array([r['hind'] for r in rows]); f = np.array([r['front'] for r in rows])
print('median hind/front', np.median(h / f), 'n', len(rows))
