# <nm>_rig.npz for blender_bat.py: per point its two bones (idx) and the first one's weight (w0); per frame each bone's
# W/T (GLB coords): 16 wingbeat frames then 8 attack frames; pivots J; probes per frame (the body's centre and the
# mouth); torn triangles per frame (hidden in that frame's picture); and the camera framing that holds every frame.
import numpy as np, sys, json
from anim_b import *
from cam import camrot
nm = sys.argv[1]; YAW, PITCH = float(sys.argv[2]), float(sys.argv[3]); RX, RY = int(sys.argv[4]), int(sys.argv[5])
P = np.load(nm + '_P.npy').astype(np.float64); A = Anim(nm); r = A.r
idx, w0 = r.weights(P); F = A.frames() + A.attack()
W = np.array([[f[0][k] for k in r.ORDER] for f in F], np.float32); T = np.array([[f[1][k] for k in r.ORDER] for f in F], np.float32)
Jm = np.array([r.J[k] for k in r.ORDER], np.float32)
mouth = int(np.argmax(np.where(P[:, 1] < r.J['head'][1] + 0.05, P[:, 2], -9)))
I = np.load(nm + '_I.npy').reshape(-1, 3)
_, first = np.unique(np.sort(I, 1), axis=0, return_index=True); keep = np.zeros(len(I), bool); keep[first] = True; I = I[keep]
def elen(X): return np.stack([np.linalg.norm(X[I[:, a]] - X[I[:, b]], axis=1) for a, b in ((0, 1), (1, 2), (2, 0))], 1)
L0 = elen(P); hide = []; probe = []; Rc = camrot(YAW, PITCH); lo = np.full(3, 9.0); hi = np.full(3, -9.0)
for Wf, Tf in F:
    X = r.skin(P, idx, w0, Wf, Tf); L = elen(X); hide.append(np.packbits(((L > 1.8 * L0) & (L - L0 > 0.02)).any(1)))
    C = X[::7] @ Rc.T; lo = np.minimum(lo, C.min(0)); hi = np.maximum(hi, C.max(0))
    probe.append([list(Tf['body']), list(X[mouth])])
print('torn faces per frame', [int(np.unpackbits(h)[:len(I)].sum()) for h in hide])
# camera framing: centre of the screen box (camera space: z right, y up) back in GLB, and the ortho width
cz, cy = (lo[2] + hi[2]) / 2, (lo[1] + hi[1]) / 2; w, h = hi[2] - lo[2], hi[1] - lo[1]
ortho = max(w, h * RX / RY) * 1.06; tgt = Rc.T @ np.array([0, cy, cz])
cam = {'YAW': YAW, 'PITCH': PITCH, 'ORTHO': round(float(ortho), 4), 'TARGET': [round(float(tgt[0]), 4), round(float(-tgt[2]), 4), round(float(tgt[1]), 4)], 'RES': [RX, RY]}
json.dump(cam, open(nm + '_cam.json', 'w')); print(cam, 'box w %.3f h %.3f' % (w, h))
np.savez_compressed(nm + '_rig.npz', hide=np.array(hide), nface=len(I), tri_check=I[:2000].astype(np.int32), idx=idx.astype(np.uint8), w0=w0.astype(np.float32),
                    W=W, T=T, J=Jm, names=np.array(r.ORDER), probe=np.array(probe, np.float32))
print(W.shape, 'mouth', P[mouth].round(3))
