# griffin_rig.npz for blender_unit.py (Blender): per point its two bones (idx) and the first one's weight (w0); per frame
# each bone's W/T (GLB coords); pivots J; probes per frame (ground under the body, the ground one stride ahead, again,
# the beak tip); torn triangles per frame; the camera framing that holds every frame.
import numpy as np, sys, json
from anim_g import *
sys.path.insert(0, '.'); from cam import camrot
YAW, PITCH, RX, RY = float(sys.argv[1]), float(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4])
P = np.load('grif_P.npy').astype(np.float64); idx, w0 = weights(P); F = frames(); MI, MD = fold_morph(P)   # the folded wings (a morph, used while landed)
W = np.array([[f[0][k] for k in ORDER] for f in F], np.float32); T = np.array([[f[1][k] for k in ORDER] for f in F], np.float32)
Jm = np.array([J[k] for k in ORDER], np.float32)
beak = int(np.argmax(P[:, 2])); I = np.load('grif_I.npy').reshape(-1, 3)
_, first = np.unique(np.sort(I, 1), axis=0, return_index=True); keep = np.zeros(len(I), bool); keep[first] = True; I = I[keep]
def elen(X): return np.stack([np.linalg.norm(X[I[:, a]] - X[I[:, b]], axis=1) for a, b in ((0, 1), (1, 2), (2, 0))], 1)
L0 = elen(P); hide = []; probe = []; Rc = camrot(YAW, PITCH); lo = np.full(3, 9.0); hi = np.full(3, -9.0)
for Wf, Tf, mw in F:
    P2 = P.copy(); P2[MI] += mw * MD; X = skin(P2, idx, w0, Wf, Tf); L = elen(X)
    hide.append(np.packbits(((L > 1.8 * L0) & (L - L0 > 0.02)).any(1)))
    C = X[::5] @ Rc.T; lo = np.minimum(lo, C.min(0)); hi = np.maximum(hi, C.max(0))
    probe.append([[0, GROUND, 0], [0, GROUND, WALK['stride']], [0, GROUND, WALK['stride']], list(X[beak])])
print('torn faces per frame', [int(np.unpackbits(h)[:len(I)].sum()) for h in hide])
cz, cy = (lo[2] + hi[2]) / 2, (lo[1] + hi[1]) / 2; w, h = hi[2] - lo[2], hi[1] - lo[1]
ortho = (max(w, h * RX / RY) if RX >= RY else max(h, w * RY / RX)) * 1.06; tgt = Rc.T @ np.array([0, cy, cz])
cam = {'YAW': YAW, 'PITCH': PITCH, 'ORTHO': round(float(ortho), 4), 'TARGET': [round(float(tgt[0]), 4), round(float(-tgt[2]), 4), round(float(tgt[1]), 4)], 'RES': [RX, RY]}
json.dump(cam, open('griffin_cam.json', 'w')); print(cam)
np.savez_compressed('griffin_rig.npz', hide=np.array(hide), nface=len(I), tri_check=I[:2000].astype(np.int32), idx=idx.astype(np.uint8), w0=w0.astype(np.float32),
                    W=W, T=T, J=Jm, names=np.array(ORDER), probe=np.array(probe, np.float32),
                    mi=MI.astype(np.int32), md=MD, mw=np.array([f[2] for f in F], np.float32))
