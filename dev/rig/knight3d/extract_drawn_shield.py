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
left[(np.arange(H) < 92)] = 159                     # the top: the shield's raised back edge starts at x 159
out = np.zeros((H, W, 4), np.uint8)
for y in range(60, H):
    if left[y] < 0: continue
    for x in range(left[y], 216):
        v, c = np.unique(F[:, y, x], axis=0, return_counts=True); p = v[c.argmax()]
        if p[3] > 0: out[y, x] = p
ys, xs = np.nonzero(out[..., 3]); box = (xs.min(), ys.min(), xs.max() + 1, ys.max() + 1)
Image.fromarray(out[box[1]:box[3], box[0]:box[2]]).save(OUT)
print({'box_in_frame': [int(b) for b in box], 'size': [int(box[2] - box[0]), int(box[3] - box[1])], 'frame': [FW, H]})
