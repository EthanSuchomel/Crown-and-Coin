# Robot Archer: is the game picture the model's shape, 1:1? (Ethan: "do a comparison to the 3d model shape in blender and
# the shape for the game and make sure they are a 1:1")
# 1) Blender's own render of the model exactly as imported vs the same model sent through the rig (every part at rest)
#    -> must be the same picture, pixel for pixel.
# 2) that render vs the game sprite made from it by the post step (outline, halve, sharpen): silhouettes compared at the
#    same scale, and the post's scale is the same across and down.
# 3) every posed frame: each rigid part keeps its exact size and shape (all distances inside a part unchanged), and the
#    bone lengths (joint to joint) are the model's.
import sys, os, json, numpy as np, cv2
from PIL import Image
R = '/mnt/user-data/uploads/CrownAndCoin-Godot/art3d/archer3d/renders/'
A = np.array(Image.open(R + 'cmp_model_rest.png').convert('RGBA')); B = np.array(Image.open(R + 'cmp_f_00.png').convert('RGBA'))
out = {}
d = np.abs(A.astype(int) - B.astype(int)); out['1_blender_vs_rig_rest'] = {'pixels_different': int((d.max(-1) > 2).sum()), 'max_diff': int(d.max())}
K = 2; OUTLINE = (10, 10, 6)
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'tank3d', 'tank_post_lib.py')).read())
ys, xs = np.nonzero(A[..., 3] > 0); m = 8
x0, x1, y0, y1 = xs.min() - m, xs.max() + 1 + m, ys.min() - m, ys.max() + 1 + m
x1 += (x1 - x0) % 2; y1 += (y1 - y0) % 2; size = ((x1 - x0) // 2, (y1 - y0) // 2)
S = post(A[y0:y1, x0:x1], size)
raw = A[y0:y1, x0:x1, 3] > 127
up = cv2.resize((S[..., 3] > 127).astype(np.uint8), (x1 - x0, y1 - y0), interpolation=cv2.INTER_NEAREST) > 0
inner = cv2.erode(up.astype(np.uint8), np.ones((5, 5), np.uint8)) > 0        # the sprite less its added 1-px outline ring
iou = (raw & up).sum() / (raw | up).sum()
def box(a): y, x = np.nonzero(a); return x.min(), y.min(), x.max(), y.max()
bx_r, bx_s = box(raw), box(up)
out['2_render_vs_sprite'] = {'sprite_size': list(size), 'scale_x': (x1 - x0) / size[0], 'scale_y': (y1 - y0) / size[1],
    'silhouette_overlap_IoU': round(float(iou), 4), 'model_covered_by_sprite': round(float((raw & up).sum() / raw.sum()), 4),
    'sprite_inside_model_(less_outline)': round(float((inner & raw).sum() / max(inner.sum(), 1)), 4),
    'bbox_render_px': [int(v) for v in bx_r], 'bbox_sprite_px_x2': [int(v) for v in bx_s],
    'height_ratio_sprite/render': round((bx_s[3] - bx_s[1]) / (bx_r[3] - bx_r[1]), 4), 'width_ratio_sprite/render': round((bx_s[2] - bx_s[0]) / (bx_r[2] - bx_r[0]), 4)}
sys.path.insert(0, '/home/claude/archer')
from rig_a import ORDER, PIVOT, J
D = np.load('/home/claude/archer/archer_rig.npz'); P = np.load('/home/claude/archer/P.npy').astype(np.float64); lab = D['lab']; names = list(D['names'])
rng = np.random.RandomState(0); worst = 0.0; worst_at = None
for f in range(D['W'].shape[0]):
    Q = np.empty_like(P)
    for k in range(len(names)):
        mm = lab == k; Q[mm] = (P[mm] - D['piv'][k]) @ D['W'][f, k].T.astype(np.float64) + D['T'][f, k]
    for k, n in enumerate(names):
        idx = np.nonzero(lab == k)[0]; s = rng.choice(idx, min(400, len(idx)), replace=False)
        d0 = np.linalg.norm(P[s][:, None] - P[s][None], axis=-1); d1 = np.linalg.norm(Q[s][:, None] - Q[s][None], axis=-1)
        e = np.abs(d1 - d0).max()
        if e > worst: worst, worst_at = e, (f, n)
out['3_rigid_parts'] = {'largest_change_in_any_distance_inside_a_part': float(worst), 'where': worst_at, 'model_height': 0.892}
bones = {'thigh': ('hipL', 'knL'), 'shin': ('knL', 'anL'), 'upper arm': ('shL', 'elL'), 'forearm': ('elL', 'wrL')}
out['3_bones_model'] = {b: round(float(np.linalg.norm(J[a] - J[c])), 4) for b, (a, c) in bones.items()}
print(json.dumps(out, indent=1, default=str))
# picture: Blender's render | the game sprite (shown at the render's scale) | overlay (white both, red model only, cyan sprite only)
cr = A[y0:y1, x0:x1]; sp = cv2.resize(S, (x1 - x0, y1 - y0), interpolation=cv2.INTER_NEAREST)
def on_bg(a): bg = np.zeros(a.shape[:2] + (3,), np.uint8); bg[:] = (58, 108, 60); al = a[..., 3:4] / 255; return (a[..., :3] * al + bg * (1 - al)).astype(np.uint8)
ov = np.zeros(raw.shape + (3,), np.uint8); ov[raw & up] = (235, 235, 235); ov[raw & ~up] = (230, 40, 40); ov[~raw & up] = (40, 200, 230)
gap = np.full((raw.shape[0], 20, 3), 255, np.uint8)
Image.fromarray(np.concatenate([on_bg(cr), gap, on_bg(sp), gap, ov], 1)).save('/tmp/shape_check.png')
