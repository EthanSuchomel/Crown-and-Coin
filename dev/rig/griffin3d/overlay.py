# the drawn Griffin's standing frame laid over the 3D stand pose, both in the game camera (yaw 30, pitch 10)
import numpy as np, cv2, sys
from PIL import Image
import anim_g, grid
from cam import camrot
from rig_g import wing_w
P = np.load('grif_P.npy').astype(np.float64); I3 = np.load('grif_I.npy').reshape(-1, 3); idx = np.load('idx.npy'); w0 = np.load('w0.npy')
S = 700
def project(Q): A = Q @ camrot(30, 10).T; return A
def render(fr, out, hide_wings=False):
    W, T, mw = fr; MI, MD = anim_g.fold_morph(P); P2 = P.copy(); P2[MI] += mw * MD
    Q = anim_g.skin(P2, idx, w0, W, T); A = project(Q)
    sel = np.ones(len(P), bool)
    if hide_wings: sel = (wing_w(P, 'n') < 0.5) & (wing_w(P, 'f') < 0.5)
    img = grid.gridview(A, I3, sel, out, 'side', S=S, step=10, tex='grif_tex.png', UV='grif_UV.npy')
    T_ = I3[sel[I3].all(1)]; vs = np.unique(T_); hmin, vmax = A[vs, 2].min(), A[vs, 1].max()
    return img, A, Q, hmin, vmax
def drawn():
    a = np.array(Image.open('/home/claude/crown-and-coin/myth/griffin_walk_blue.png').convert('RGBA'))[:192, :196]
    return a
if __name__ == '__main__':
    fr = anim_g.stand()
    img, A, Q, hmin, vmax = render(fr, '/tmp/ov_body.png', hide_wings='nowing' in sys.argv)
    body = (wing_w(P, 'n') < 0.5) & (wing_w(P, 'f') < 0.5)
    px = lambda h, v: ((h - hmin) * S + 20, (vmax - v) * S + 20)
    # 3D landmarks: beak tip (front-most head point), ground (lowest foot point), tail end
    hb = A[body, 2].max(); ib = np.nonzero(body)[0][A[body, 2].argmax()]; g = A[body, 1].min()
    bx, by = px(A[ib, 2], A[ib, 1]); _, gy = px(0, g)
    d = drawn(); al = d[..., 3] > 40; ys, xs = np.nonzero(al)
    up = ys < 100; dbx = xs[up].max(); dby = ys[up][xs[up].argmax()]; dgy = ys.max()
    s = (gy - by) / (dgy - dby)
    D = cv2.resize(d, None, fx=s, fy=s, interpolation=cv2.INTER_LINEAR); ox = bx - dbx * s; oy = by - dby * s
    print('beak3d', bx, by, 'ground', gy, 'drawn beak', dbx, dby, 'ground', dgy, 'scale', s, 'offset', ox, oy)
    H, Wd = img.shape[:2]; PAD = 120
    can = np.full((H + 2 * PAD, Wd + 2 * PAD, 3), 255, np.uint8); can[PAD:PAD + H, PAD:PAD + Wd] = img
    o = can.astype(float); x0, y0 = int(round(ox)) + PAD, int(round(oy)) + PAD
    al_ = float(sys.argv[1]) if len(sys.argv) > 1 and sys.argv[1][0].isdigit() else 0.5
    for yy in range(D.shape[0]):
        Y = y0 + yy
        if not 0 <= Y < o.shape[0]: continue
        xa = max(0, -x0); xb = min(D.shape[1], o.shape[1] - x0)
        a = D[yy, xa:xb, 3:4] / 255.0 * al_; o[Y, x0 + xa:x0 + xb] = o[Y, x0 + xa:x0 + xb] * (1 - a) + D[yy, xa:xb, :3][:, ::-1] * a
    off = PAD
    cv2.imwrite('/tmp/overlay.png', o.astype(np.uint8))
    np.save('/tmp/ov_map.npy', np.array([hmin, vmax, S, PAD, ox, oy, s]))
