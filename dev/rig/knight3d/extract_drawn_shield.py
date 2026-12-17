# Cut the drawn Knight's tower shield out of the game's sprite sheet (old/knight_blue.png) for the 3D Knight (Ethan:
# "Would you actually be able to take the shield from the original and use it in the 3d model?" "Yes please").
# The drawn shield sits on the same pixels in every frame; frames 0-9 are combined pixel by pixel (the most common value)
# so the fist and sword that touch it in some frames drop out. Its left edge is the outline column the knight never crosses
# in the frames where a gap shows (the largest left boundary over the frames). Writes drawn_shield.png (+ a red copy).
import numpy as np, sys
from PIL import Image
SRC = sys.argv[1] if len(sys.argv) > 1 else 'old/knight_blue.png'; OUT = sys.argv[2] if len(sys.argv) > 2 else 'drawn_shield.png'
s = np.array(Image.open(SRC).convert('RGBA')); FW = 258
F = np.stack([s[:, f * FW:(f + 1) * FW] for f in range(10)]); H, W = F.shape[1:3]
left = np.full(H, -1)
for y in range(H):
    best = -1
    for f in range(10):
        a = F[f, y, :, 3] > 20
        if not a[195]: continue
        x = 195
        while x > 0 and a[x - 1]: x -= 1
        best = max(best, x)
    left[y] = best
left[(np.arange(H) < 92)] = 159                     # the top rows (cut back below to the top edge's line)
last = max(y for y in range(H) if left[y] >= 0)
left[last + 1:] = left[last]                        # v7b: the bottom rows too (the bottom-left corner runs to the frame's edge)
out = np.zeros((H, W, 4), np.uint8)
for y in range(60, H):
    if left[y] < 0: continue
    for x in range(left[y], 216):
        v, c = np.unique(F[:, y, x], axis=0, return_counts=True); p = v[c.argmax()]
        if p[3] > 0: out[y, x] = p
# v7b (Ethan: "remove the weird little tab thing from the top of the shield"): the raised piece above the top-left corner
# (x 159-177) goes; the top edge there follows the line of the top edge to its right, with the dark outline along it
top = lambda x: int(np.nonzero(out[:, x, 3] > 0)[0].min())
xs_ = np.arange(178, 196); k, b = np.polyfit(xs_, [top(x) for x in xs_], 1); ink = out[top(185), 185].copy()
for x in range(150, 178):
    e = int(round(k * x + b)); out[:e, x] = 0
    if out[e, x, 3] > 0: out[e, x] = ink
# and anything of the knight (fist, sword guard) left of the shield's dark left outline goes
for y in range(H):
    row = out[y, 159:166].astype(int); dark = np.nonzero((row[:, 3] > 0) & (row[:, :3].sum(1) < 70))[0]
    if len(dark): out[y, 159:159 + dark[0]] = 0
ys, xs = np.nonzero(out[..., 3]); box = (xs.min(), ys.min(), xs.max() + 1, ys.max() + 1)
Image.fromarray(out[box[1]:box[3], box[0]:box[2]]).save(OUT)
print({'box_in_frame': [int(b) for b in box], 'size': [int(box[2] - box[0]), int(box[3] - box[1])], 'frame': [FW, H]})
