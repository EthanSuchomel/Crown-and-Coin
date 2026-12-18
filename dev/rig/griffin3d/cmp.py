# drawn standing Griffin | 3D stand pose (same camera, same scale), for the fold
import numpy as np, cv2, sys
import overlay, anim_g
hmin, vmax, S, PAD, ox, oy, s = np.load('/tmp/ov_map.npy')
fr = anim_g.stand(); img, A, Q, hm, vm = overlay.render(fr, '/tmp/cmp3d.png')
# keep the drawn frame's alignment: the body-only render's hmin/vmax may differ from this one's
dx = (hm - hmin) * S; dy = (vmax - vm) * S
d = overlay.drawn(); D = cv2.resize(d, None, fx=s, fy=s, interpolation=cv2.INTER_NEAREST)
Wc, Hc = 820, 560; L = np.full((Hc, Wc, 3), 255, np.uint8); Rr = L.copy()
def paste(dst, src, x, y, alpha=None):
    x, y = int(round(x)), int(round(y)); h, w = src.shape[:2]
    xa, ya = max(0, -x), max(0, -y); xb, yb = min(w, dst.shape[1] - x), min(h, dst.shape[0] - y)
    s_ = src[ya:yb, xa:xb]; t = dst[y + ya:y + yb, x + xa:x + xb]
    if s_.shape[2] == 4: a = s_[..., 3:4] / 255.0; t[:] = (t * (1 - a) + s_[..., :3][..., ::-1] * a).astype(np.uint8)
    else: t[:] = s_
paste(L, D, ox + 0, oy + 40)
paste(Rr, img, dx, dy + 40)
o = np.concatenate([L, Rr], 1)[100:520, 50:1600]
cv2.imwrite(sys.argv[1] if len(sys.argv) > 1 else '/tmp/cmp.png', o)
