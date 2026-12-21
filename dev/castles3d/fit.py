# render a model fitted to a picture: fit.py DIR OUT.png PXW yaw pitch [laz lel amb dif shadow gshadow unlit SS pad]
# the picture is cropped to the model (plus pad px) at PXW wide; prints the size and the ground point
import sys, json, numpy as np, subprocess, os, cv2
d, out, PXW = sys.argv[1], sys.argv[2], int(sys.argv[3]); yaw, pitch = float(sys.argv[4]), float(sys.argv[5])
o = [float(x) for x in sys.argv[6:]] + [None] * 10
laz, lel, amb, dif = o[0] if o[0] is not None else -45, o[1] if o[1] is not None else 50, o[2] if o[2] is not None else .7, o[3] if o[3] is not None else .45
sh, gsh, unlit, SS, pad = int(o[4] if o[4] is not None else 1), o[5] if o[5] is not None else 0, int(o[6] or 0), int(o[7] or 3), int(o[8] if o[8] is not None else 4)
P = np.fromfile(d + '/P.f32', np.float32).reshape(-1, 3)[::7]
y, p = np.radians(yaw), np.radians(pitch)
r = np.array([np.cos(y), 0, -np.sin(y)]); z0 = np.array([np.sin(y), 0, np.cos(y)]); Y = np.array([0, 1, 0])
u = Y * np.cos(p) - z0 * np.sin(p)
X, V = P @ r, P @ u
gy = float(P[:, 1].min())
x0, x1, v0, v1 = X.min(), X.max(), V.min(), V.max()
if gsh > 0:   # leave room for the ground shadow on the far side (light from the left-front: shadow falls right and back)
    x1 += (x1 - x0) * .18; v1 += (v1 - v0) * .05
scale = (PXW - 2 * pad) / (x1 - x0); W = PXW; H = int(np.ceil((v1 - v0) * scale)) + 2 * pad
cx, cy = (x0 + x1) / 2, (v0 + v1) / 2
C = cx * r + cy * u   # a world point that projects to the picture's middle
subprocess.run([os.path.dirname(os.path.abspath(__file__)) + '/render', d, out + '.rgba', str(W), str(H), str(SS), str(yaw), str(pitch), str(scale),
                *[str(float(c)) for c in C], str(laz), str(lel), str(amb), str(dif), str(sh), str(gsh), str(gy), str(unlit)], check=True)
im = np.fromfile(out + '.rgba', np.uint8).reshape(H, W, 4); os.remove(out + '.rgba')
cv2.imwrite(out, cv2.cvtColor(im, cv2.COLOR_RGBA2BGRA))
print(json.dumps({'out': out, 'W': W, 'H': H, 'scale': scale, 'ground': gy}))
