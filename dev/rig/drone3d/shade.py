import numpy as np, cv2, subprocess, os, sys
def normals(P, I):
    fn = np.cross(P[I[:, 1]] - P[I[:, 0]], P[I[:, 2]] - P[I[:, 0]]); N = np.zeros_like(P)
    for k in range(3): np.add.at(N, I[:, k], fn)
    return N / (np.linalg.norm(N, axis=1, keepdims=True) + 1e-12)
def view(Pp, I, yaw, pit, out, S=800, WH=1000):
    P = np.load(Pp).astype(np.float64) if isinstance(Pp, str) else Pp; N = normals(P, I)
    y, p = np.radians(yaw), np.radians(pit)
    c, s = np.cos(y), np.sin(y); R1 = np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]]); c, s = np.cos(p), np.sin(p); R2 = np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])
    L = np.array([0.4, 0.7, 0.6]); L /= np.linalg.norm(L); Nv = N @ R1.T @ R2.T; lam = np.clip(Nv @ L, 0, 1) * 0.8 + 0.2
    np.save('/tmp/uv.npy', np.stack([lam, np.full_like(lam, 0.5)], 1).astype(np.float32)); np.save('/tmp/Pv.npy', P.astype(np.float32))
    subprocess.run(['python3', 'rend4.py', '/tmp/Pv.npy', out, str(yaw), str(pit), 'I.npy', '/tmp/uv.npy'], check=True, env=dict(os.environ, S=str(S), WH=str(WH)))
    return cv2.imread(out)
def row(ims, gap=20):
    h = max(i.shape[0] for i in ims); r = np.full((h, sum(i.shape[1] + gap for i in ims), 3), 255, np.uint8); x = 0
    for im in ims: r[:im.shape[0], x:x + im.shape[1]] = im; x += im.shape[1] + gap
    return r
