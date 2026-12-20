# dragonA_rig.npz for blender_unit.py, and a camera that fits every frame (yaw 15, pitch 10, like the Griffin)
import numpy as np, sys, os
M = os.environ.get('DRAGON', 'A')
from anim_d import *
from cam import camrot
P = np.load(f'{M}_P.npy').astype(np.float64); I = np.load(f'{M}_I.npy').reshape(-1, 3); idx = np.load(f'{M}_idx.npy'); w0 = np.load(f'{M}_w0.npy')
F = flight_frames() if M == 'C' else frames()
# model C (flying) is scaled to model B's body size and its hips put on B's hips, so the Dragon is the same size on the ground
# and in the air; blender_unit poses points as (P - J) W^T + T, so W and T carry the scale
import json as _j
def _g(b): return np.array([b[0], b[2], -b[1]])
_JB = _j.load(open('dragonB_joints.json')); _JC = _j.load(open('dragonC_joints.json'))
_L = lambda J_: np.linalg.norm(_g(J_['Chest']['tail']) - _g(J_['Hips']['head']))
KS = _L(_JB) / _L(_JC) if M == 'C' else 1.0; SHIFT = (_g(_JB['Hips']['head']) - KS * _g(_JC['Hips']['head'])) if M == 'C' else np.zeros(3)
F = [({k: KS * w for k, w in Wf.items()}, {k: KS * t + SHIFT for k, t in Tf.items()}) for Wf, Tf in F]
print('scale', KS, 'shift', SHIFT)
Wa = np.array([[f[0][k] for k in ORDER] for f in F], np.float32); Ta = np.array([[f[1][k] for k in ORDER] for f in F], np.float32)
Jm = np.array([J[k] for k in ORDER], np.float32)
mouth = int(np.argmax(P[:, 2] + (P[:, 1] < 0.12) * -9))
_, first = np.unique(np.sort(I, 1), axis=0, return_index=True); keep = np.zeros(len(I), bool); keep[first] = True; I = I[keep]
def elen(X): return np.stack([np.linalg.norm(X[I[:, a]] - X[I[:, b]], axis=1) for a, b in ((0, 1), (1, 2), (2, 0))], 1)
STRAY = np.load('B_strayfaces.npy')[keep] if M == 'B' else None
L0 = elen(P); hide = []; probe = []; C = camrot(15, 10); lo = np.full(2, 9.0); hi = np.full(2, -9.0)
for Wf, Tf in F:
    X = skin(P, idx, w0, Wf, Tf); L = elen(X)
    torn = ((L > 1.8 * L0) & (L - L0 > 0.02)).any(1)
    if M == 'B': torn |= STRAY   # a loose speck under model B's tail (21 tiny bits in the model)
    hide.append(np.packbits(torn))
    tip = lambda k: Tf[k] + Wf[k] @ (TAIL[k] - J[k])   # the mouth: halfway between the snout tip and the lower jaw tip
    probe.append([[0, GROUND, 0], [0, GROUND, WALK['stride']], [0, GROUND, WALK['stride']], list((tip('Head') + tip('Jaw')) / 2)])
    Q = X @ C.T; lo = np.minimum(lo, Q[:, 1:].min(0)); hi = np.maximum(hi, Q[:, 1:].max(0))
print('torn faces per frame', [int(np.unpackbits(h)[:len(I)].sum()) for h in hide])
np.savez_compressed(f'dragon{M}_rig.npz', hide=np.array(hide), nface=len(I), tri_check=I[:2000].astype(np.int32), idx=idx.astype(np.uint8), w0=w0.astype(np.float32),
                    W=Wa, T=Ta, J=Jm, names=np.array(ORDER), probe=np.array(probe, np.float32))
print('camera-space extents (up, across)', lo, hi)
