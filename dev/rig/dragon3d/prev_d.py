import numpy as np, sys, cv2, rig_d as R, grid
from cam import camrot
P = np.load('A_P.npy').astype(float); I = np.load('A_I.npy').reshape(-1, 3); idx = np.load('A_idx.npy'); w0 = np.load('A_w0.npy')
def shot(Rd, out, yaw=15, S=500, view='side'):
    W, T = R.pose(Rd); Q = R.skin(P, idx, w0, W, T)
    return grid.gridview(Q @ camrot(yaw, 10).T, I, np.ones(len(P), bool), '/tmp/a.png', view, S=S, step=0.25, tex='A_tex.jpeg', UV='A_UV.npy')
if __name__ == '__main__':
    rz = lambda d: R.rot((0, 0, 1), d)
    test = {'Near wing upper arm': rz(-45), 'Far wing upper arm': rz(45), 'Jaw': R.rx(30), 'Neck 1': R.rx(15), 'Head': R.rx(-15),
            'Near back thigh': R.rx(-35), 'Near back shin': R.rx(30), 'Near front upper leg': R.rx(-40), 'Near front lower leg': R.rx(50),
            'Tail 3': R.rot((0, 1, 0), 25), 'Tail 5': R.rot((0, 1, 0), 25)}
    a = shot({}, None); b = shot(test, None)
    h = max(a.shape[0], b.shape[0]); o = np.full((h, a.shape[1] + b.shape[1], 3), 255, np.uint8); o[:a.shape[0], :a.shape[1]] = a; o[:b.shape[0], a.shape[1]:] = b
    cv2.imwrite('/tmp/dtest.png', o)
