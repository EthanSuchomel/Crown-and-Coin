# First fit of Ethan's model-A skeleton to model C (soaring, wings spread): body and legs by a stretch about the body's middle,
# the tail along model C's centre line, the neck and head along its own shape, the spread wings from its outline.
import numpy as np, json, rig_d as R
C = np.load('C_P.npy').astype(float)
s, sz = 0.72, 0.95; cA = np.array([0, -0.10, 0.12]); cC = np.array([-0.005, -0.06, 0.12])
def m(p): d = np.asarray(p) - cA; return cC + np.array([d[0] * s, d[1] * s, d[2] * sz])
H = {k: m(R.J[k]) for k in R.ORDER}; T = {k: m(R.TAIL[k]) for k in R.ORDER}
def centre(z0, z1, n):
    out = []
    for z in np.linspace(z0, z1, n):
        sl = C[(np.abs(C[:, 2] - z) < 0.008) & (np.abs(C[:, 0]) < 0.06)]
        out.append(np.array([np.median(sl[:, 0]), (np.percentile(sl[:, 1], 3) + np.percentile(sl[:, 1], 97)) / 2, z]) if len(sl) else out[-1])
    return np.array(out)
tail = np.vstack([H['Hips'][None], centre(-0.12, C[:, 2].min() + 0.01, 60)])
L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(tail, axis=0), axis=1))]
tn = [k for k in R.ORDER if k.startswith('Tail')]; la = np.array([np.linalg.norm(R.TAIL[k] - R.J[k]) for k in tn]); cut = np.r_[0, np.cumsum(la)] / la.sum() * L[-1]
pts = [np.array([np.interp(c, L, tail[:, i]) for i in range(3)]) for c in cut]
for i, k in enumerate(tn): H[k] = pts[i]; T[k] = pts[i + 1]
# neck up from the chest, head forward to the snout, jaw under it
neck = [T['Chest'], np.array([0, -0.025, 0.315]), np.array([0, 0.0, 0.35]), np.array([0, 0.03, 0.385])]
for i, k in enumerate(['Neck 1', 'Neck 2', 'Neck 3']): H[k] = neck[i]; T[k] = neck[i + 1]
H['Head'] = neck[3]; T['Head'] = np.array([0, -0.02, 0.5]); H['Jaw'] = np.array([0, 0.0, 0.4]); T['Jaw'] = np.array([0, -0.05, 0.49])
# spread wings: shoulder on the back, elbow out, wrist at the thumb claw, hand to the wing tip, fingers to the trailing edge
for side, sg in (('Near', -1), ('Far', 1)):
    sh = np.array([sg * 0.04, 0.0, 0.15]); el = np.array([sg * 0.1, 0.06, 0.2]); wr = np.array([sg * 0.15, 0.15, 0.27])
    H[f'{side} wing upper arm'] = sh; T[f'{side} wing upper arm'] = el; H[f'{side} wing forearm'] = el; T[f'{side} wing forearm'] = wr
    H[f'{side} wing hand'] = wr; T[f'{side} wing hand'] = np.array([sg * 0.38, 0.2, -0.13])
    for k, e in zip((1, 2, 3), ((sg * 0.3, 0.15, -0.09), (sg * 0.21, 0.1, -0.08), (sg * 0.11, 0.04, -0.03))):
        H[f'{side} wing finger {k}'] = wr; T[f'{side} wing finger {k}'] = np.array(e)
b = lambda p: [float(p[0]), float(-p[2]), float(p[1])]
json.dump({k: {'head': b(H[k]), 'tail': b(T[k]), 'parent': R.PARENT[k]} for k in R.ORDER}, open('dragonC_joints_guess.json', 'w'), indent=1)
