# measuring views: the model's own texture, orthographic, with a labelled grid (GLB units). grid.py out.png view mask
# view 'side' (h = z, v = y, camera at -x), 'sidefar' (camera at +x), 'front' (h = x, v = y, camera at +z), 'top' (h = z, v = -x)
import numpy as np, cv2, subprocess, sys
def gridview(P, I, sel, out, view='side', S=1600, step=0.05, tex='tex.png', UV='UV.npy'):
    UVa = np.load(UV) if isinstance(UV, str) else UV
    T = I[sel[I].all(1)]; vs = np.unique(T); rm = -np.ones(len(P), np.int64); rm[vs] = np.arange(len(vs)); Q = P[vs].astype(np.float64)
    if view == 'side': A = np.stack([np.zeros(len(Q)), Q[:, 1], Q[:, 2]], 1); D = Q[:, 0]; near = -1
    elif view == 'sidefar': A = np.stack([np.zeros(len(Q)), Q[:, 1], -Q[:, 2]], 1); D = Q[:, 0]; near = 1
    elif view == 'front': A = np.stack([np.zeros(len(Q)), Q[:, 1], -Q[:, 0]], 1); D = Q[:, 2]; near = 1
    elif view == 'top': A = np.stack([np.zeros(len(Q)), -Q[:, 0], Q[:, 2]], 1); D = Q[:, 1]; near = 1
    A[:, 0] = D
    hmin, vmax = A[:, 2].min(), A[:, 1].max(); W = int((A[:, 2].max() - hmin) * S) + 60; H = int((vmax - A[:, 1].min()) * S) + 60
    A.astype(np.float32).tofile('/tmp/gP.bin'); rm[T].astype(np.int64).tofile('/tmp/gI.bin'); UVa[vs].astype(np.float32).tofile('/tmp/gUV.bin')
    t = cv2.imread(tex)[:, :, ::-1].copy(); t.tofile('/tmp/gT.raw')
    subprocess.run(['./render', '/tmp/gP.bin', '/tmp/gI.bin', '/tmp/gUV.bin', '/tmp/gT.raw', str(t.shape[1]), str(t.shape[0]), '/tmp/gO.raw', str(S), str(W), str(H), str(near)], check=True)
    O = np.fromfile('/tmp/gO.raw', np.uint8).reshape(H, W, 4); img = np.where(O[..., 3:] > 0, O[..., :3][..., ::-1], 255).astype(np.uint8).copy()
    for g in np.arange(np.floor(hmin / step) * step, A[:, 2].max() + step, step):
        px = int((g - hmin) * S + 20); 
        if 0 <= px < W: cv2.line(img, (px, 0), (px, H - 1), (0, 0, 255) if abs(g / 0.1 - round(g / 0.1)) < 1e-6 else (200, 200, 255), 1); cv2.putText(img, f'{g:.2f}', (px + 2, 12), 0, 0.35, (0, 0, 200), 1)
    for g in np.arange(np.floor(A[:, 1].min() / step) * step, vmax + step, step):
        py = int((vmax - g) * S + 20)
        if 0 <= py < H: cv2.line(img, (0, py), (W - 1, py), (255, 0, 0) if abs(g / 0.1 - round(g / 0.1)) < 1e-6 else (255, 200, 200), 1); cv2.putText(img, f'{g:.2f}', (2, py - 2), 0, 0.35, (200, 0, 0), 1)
    cv2.imwrite(out, img); return img
if __name__ == '__main__':
    P = np.load('P.npy'); I = np.load('I.npy'); x = P[:, 0]
    sel = {'all': np.ones(len(P), bool), 'near': x < 0, 'far': x > 0}[sys.argv[3] if len(sys.argv) > 3 else 'all']
    gridview(P, I, sel, sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else 'side', S=int(sys.argv[4]) if len(sys.argv) > 4 else 1600)
