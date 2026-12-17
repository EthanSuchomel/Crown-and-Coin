import numpy as np, cv2, sys
ref = cv2.imread('ref_sil.png', 0) > 0; mod = cv2.imread(sys.argv[1], 0) > 0
ry, rx = np.nonzero(ref); my, mx = np.nonzero(mod)
mode = sys.argv[3] if len(sys.argv) > 3 else 'len'
k = (rx.max() - rx.min()) / (mx.max() - mx.min()) if mode == 'len' else (ry.max() - ry.min()) / (my.max() - my.min())
M = np.float32([[k, 0, rx.max() - k * mx.max()], [0, k, ry.max() - k * my.max()]])   # snout and feet aligned
mw = cv2.warpAffine(mod.astype(np.uint8) * 255, M, ref.shape[::-1], flags=cv2.INTER_NEAREST) > 0
out = np.full(ref.shape + (3,), 255, np.uint8)
out[ref & mw] = (170, 170, 170); out[ref & ~mw] = (60, 60, 230); out[~ref & mw] = (230, 120, 40)
cv2.imwrite(sys.argv[2], out); print('k', k)
np.save('M.npy', M)
