# Render one castle model for the map: castle.py DIR OUT.png PXW pitch [gshadow] [laz lel amb dif]
#  PXW: the model's width in pixels; the picture is cropped to what's drawn (castle + ground shadow) plus 2 px.
#  Writes OUT.png and OUT.json: size, the pixel where the middle of the castle's footprint is (anchor), px per model unit.
import sys, json, numpy as np, subprocess, os, cv2
d, out, PXW, pitch = sys.argv[1], sys.argv[2], int(sys.argv[3]), float(sys.argv[4])
gsh = float(sys.argv[5]) if len(sys.argv) > 5 else 0
laz, lel, amb, dif = [float(x) for x in sys.argv[6:10]] if len(sys.argv) > 9 else (-60, 55, .66, .5)
yaw = 0.0
P = np.fromfile(d + '/P.f32', np.float32).reshape(-1, 3)
y, p = np.radians(yaw), np.radians(pitch)
r = np.array([np.cos(y), 0, -np.sin(y)]); z0 = np.array([np.sin(y), 0, np.cos(y)]); Y = np.array([0, 1, 0]); u = Y * np.cos(p) - z0 * np.sin(p)
Ps = P[::5]; X, V = Ps @ r, Ps @ u
gy = float(P[:, 1].min())
foot = P[P[:, 1] < gy + 0.04]
fc = np.array([(foot[:, 0].min() + foot[:, 0].max()) / 2, gy, (foot[:, 2].min() + foot[:, 2].max()) / 2])
scale = PXW / (X.max() - X.min())
W = int((X.max() - X.min()) * scale * 1.6) + 8; H = int((V.max() - V.min()) * scale * 1.5) + 8
cx, cy = (X.max() + X.min()) / 2, (V.max() + V.min()) / 2
C = cx * r + cy * u
R = os.path.dirname(os.path.abspath(__file__)) + '/render'
DET = d + '/detail.u8' if os.path.exists(d + '/detail.u8') and os.environ.get('DETAIL', '1') == '1' else None   # smeared-texture fill (render.c)
def run(mode, g, extra=()):
    if DET and not extra: extra = (str(laz), str(lel))
    if DET: extra = (*extra, DET, '4096')
    subprocess.run([R, d, out + '.rgba', str(W), str(H), '3', str(yaw), str(pitch), str(scale), *[str(float(c)) for c in C],
                    str(laz), str(lel), str(amb), str(dif), '1', str(g), str(gy), str(mode), *extra], check=True)
    a = np.fromfile(out + '.rgba', np.uint8).reshape(H, W, 4); os.remove(out + '.rgba'); return a
im = run(0, 0)
if gsh > 0:   # a soft ground shadow: its own pass from a higher light, blurred, under the castle
    SEL = float(os.environ.get('SHADOW_EL', 66)); SAZ = float(os.environ.get('SHADOW_AZ', laz))
    sh = run(2, gsh, (str(SAZ), str(SEL)))[:, :, 3].astype(np.float32)
    k = max(3, int(PXW * float(os.environ.get('SHADOW_BLUR', .025))) | 1)
    sh = cv2.GaussianBlur(sh, (0, 0), k / 2.5)
    a = im[:, :, 3:4].astype(np.float32) / 255; s_ = sh[:, :, None] / 255
    oa = a + s_ * (1 - a)
    rgb = np.where(oa > 0, im[:, :, :3].astype(np.float32) * a / np.maximum(oa, 1e-6), 0)
    im = np.dstack([np.clip(rgb, 0, 255), np.clip(oa * 255, 0, 255)]).astype(np.uint8)
ys, xs = np.where(im[:, :, 3] > 3); x0, x1, y0, y1 = max(0, xs.min() - 2), min(W, xs.max() + 3), max(0, ys.min() - 2), min(H, ys.max() + 3)
im = im[y0:y1, x0:x1]
ax = W / 2 + (fc @ r - cx) * scale - x0; ay = H / 2 - (fc @ u - cy) * scale - y0
cv2.imwrite(out, cv2.cvtColor(im, cv2.COLOR_RGBA2BGRA))
info = {'w': int(im.shape[1]), 'h': int(im.shape[0]), 'ax': float(ax), 'ay': float(ay), 'scale': float(scale), 'pitch': pitch,
        'model_w_px': float((X.max() - X.min()) * scale), 'cx': float(cx), 'cy': float(cy), 'x0': int(x0), 'y0': int(y0), 'W': W, 'H': H, 'gy': gy}
json.dump(info, open(out[:-4] + '.json', 'w')); print(json.dumps(info))
