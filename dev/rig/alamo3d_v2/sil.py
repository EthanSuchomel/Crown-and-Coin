import numpy as np, cv2, sys
P = np.load(sys.argv[1] if len(sys.argv) > 1 else 'P.npy'); I = np.load('I.npy')
S = 1600  # px per model unit
x = (P[:, 2] - P[:, 2].min()) * S + 20; y = (P[:, 1].max() - P[:, 1]) * S + 20
W = int(x.max() + 40); H = int(y.max() + 40)
pts = np.stack([x, y], 1)[I] * 16
m = np.zeros((H, W), np.uint8)
cv2.fillPoly(m, list(np.round(pts).astype(np.int32)), 255, lineType=cv2.LINE_8, shift=4)
cv2.imwrite(sys.argv[2] if len(sys.argv) > 2 else 'model_sil.png', m)
print(W, H, 'ymax', P[:, 1].max(), 'zmin', P[:, 2].min())
