# per-point colour splat with a depth buffer (for weight pictures): view 'front' (h = x, from +z), 'side' (h = z, from -x)
import numpy as np, cv2
def splat(P, C, view='front', S=900, step=0.05):
    if view == 'front': h, v, d = P[:, 0], P[:, 1], P[:, 2]
    else: h, v, d = P[:, 2], P[:, 1], -P[:, 0]
    W = int((h.max() - h.min()) * S) + 40; H = int((v.max() - v.min()) * S) + 40
    px = ((h - h.min()) * S + 20).astype(int); py = ((v.max() - v) * S + 20).astype(int)
    o = np.argsort(d); img = np.full((H, W, 3), 255, np.uint8)
    for dx in (0, 1):
        for dy in (0, 1): img[py[o] + dy, px[o] + dx] = C[o]
    for g in np.arange(np.ceil(h.min() / step) * step, h.max(), step):
        x = int((g - h.min()) * S + 20); cv2.line(img, (x, 0), (x, H - 1), (0, 0, 255) if abs(g * 10 - round(g * 10)) < 1e-6 else (220, 220, 255), 1); cv2.putText(img, f'{g:.2f}', (x + 2, 12), 0, 0.35, (0, 0, 200), 1)
    for g in np.arange(np.ceil(v.min() / step) * step, v.max(), step):
        y = int((v.max() - g) * S + 20); cv2.line(img, (0, y), (W - 1, y), (255, 0, 0) if abs(g * 10 - round(g * 10)) < 1e-6 else (255, 220, 220), 1); cv2.putText(img, f'{g:.2f}', (2, y - 2), 0, 0.35, (200, 0, 0), 1)
    return img
