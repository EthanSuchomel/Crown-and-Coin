# First fit of Ethan's model-A skeleton to model B (folded wings): body and legs by a stretch fitted to the feet, the tail and
# neck along model B's own centre line, the folded wings guessed from its shape. Ethan checks and moves the joints in Blender.
import numpy as np, json, rig_d as R
B = np.load('B_P.npy').astype(float); gA, gB = -0.3135, -0.2045
FA = {'nh': (-0.17, -0.041), 'nf': (-0.142, 0.205), 'fh': (0.106, -0.005), 'ff': (0.099, 0.234)}   # feet (x, z)
FB = {'nh': (-0.112, 0.0), 'nf': (-0.102, 0.195), 'fh': (0.112, -0.006), 'ff': (0.098, 0.311)}
sx, sy = 0.81, 0.83; bz = 0.256 / 0.243; az = -0.003 + 0.023 * bz
def m(p): return np.array([p[0] * sx, gB + sy * (p[1] - gA), az + bz * p[2]])
H = {k: m(R.J[k]) for k in R.ORDER}; T = {k: m(R.TAIL[k]) for k in R.ORDER}
LEGS = {'nh': ('Near back thigh', 'Near back shin', 'Near back foot'), 'fh': ('Far back thigh', 'Far back shin', 'Far back foot'),
        'nf': ('Near front upper leg', 'Near front lower leg', 'Near front foot'), 'ff': ('Far front upper leg', 'Far front lower leg', 'Far front foot')}
for l, (a, b, c) in LEGS.items():   # move each foot onto model B's foot, the knee half as far
    fa = np.array([FA[l][0] * sx, 0, az + bz * FA[l][1]]); d = np.array([FB[l][0], 0, FB[l][1]]) - fa
    H[c] = H[c] + d; T[c] = T[c] + d; H[b] = H[b] + d * 0.5; T[a] = H[b]
# centre line of the tail: the lowest band of points in each slice, from the hips back
def centre(z0, z1, n):
    zs = np.linspace(z0, z1, n); out = []
    for z in zs:
        s = B[np.abs(B[:, 2] - z) < 0.008]
        if len(s) == 0: out.append(out[-1] if out else np.array([0, 0, z])); continue
        lo = s[:, 1].min(); s = s[s[:, 1] < lo + 0.05]; out.append(np.array([np.median(s[:, 0]), (s[:, 1].min() + s[:, 1].max()) / 2, z]))
    return np.array(out)
tail = np.vstack([H['Hips'][None], centre(-0.09, B[:, 2].min() + 0.01, 60)])   # (behind the back feet; from the hips straight to there)
L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(tail, axis=0), axis=1))]
tn = [k for k in R.ORDER if k.startswith('Tail')]; la = np.array([np.linalg.norm(R.TAIL[k] - R.J[k]) for k in tn]); cut = np.r_[0, np.cumsum(la)] / la.sum() * L[-1]
pts = [np.array([np.interp(c, L, tail[:, i]) for i in range(3)]) for c in cut]
for i, k in enumerate(tn): H[k] = pts[i]; T[k] = pts[i + 1]
H['Tail 1'] = H['Hips'].copy()
# folded wings: shoulder from the fit, elbow back and up, wrist at the peak of the fold, hand and fingers trailing back to the tip
for side, s in (('Near', -1), ('Far', 1)):
    sh = H[f'{side} wing upper arm']; el = np.array([s * 0.09, 0.07, -0.02]); wr = np.array([s * 0.08, 0.15, 0.17])
    H[f'{side} wing forearm'] = el; T[f'{side} wing upper arm'] = el; T[f'{side} wing forearm'] = wr; H[f'{side} wing hand'] = wr; T[f'{side} wing hand'] = np.array([s * 0.12, -0.03, -0.2])
    for k, e in zip((1, 2, 3), ((s * 0.12, -0.05, -0.15), (s * 0.11, -0.04, -0.08), (s * 0.1, -0.02, 0.0))):
        H[f'{side} wing finger {k}'] = wr; T[f'{side} wing finger {k}'] = np.array(e)
b = lambda p: [float(p[0]), float(-p[2]), float(p[1])]   # glTF -> Blender
json.dump({k: {'head': b(H[k]), 'tail': b(T[k]), 'parent': R.PARENT[k]} for k in R.ORDER}, open('dragonB_joints_guess.json', 'w'), indent=1)
print({k: np.round(T[k], 3).tolist() for k in tn})
