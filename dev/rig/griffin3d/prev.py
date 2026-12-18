import numpy as np, cv2, sys
from cam import camview
import anim_g
P = np.load('grif_P.npy').astype(np.float64); I = np.load('grif_I.npy'); idx = np.load('idx.npy'); w0 = np.load('w0.npy')
MI, MD = anim_g.fold_morph(P)
I3 = I.reshape(-1, 3); L0 = np.stack([np.linalg.norm(P[I3[:, a]] - P[I3[:, b]], axis=1) for a, b in ((0, 1), (1, 2), (2, 0))], 1)
def show(poses, out='/tmp/prev_g.png', S=300, cols=6):
    ims = []
    for name, fr in poses:
        W, T = fr[0], fr[1]; mw = fr[2] if len(fr) > 2 else 0.0
        P2 = P.copy(); P2[MI] += mw * MD
        Q = anim_g.skin(P2, idx, w0, W, T)
        L = np.stack([np.linalg.norm(Q[I3[:, a]] - Q[I3[:, b]], axis=1) for a, b in ((0, 1), (1, 2), (2, 0))], 1)
        tn = ((L > 1.8 * L0) & (L - L0 > 0.02)).any(1)
        im = camview(Q, I3[~tn], '/tmp/pv.png', 30, 8, S=S, step=0.25); cv2.putText(im, str(name), (10, 30), 0, 1, (0, 0, 255), 2); ims.append(im)
    h = max(i.shape[0] for i in ims); w = max(i.shape[1] for i in ims); rows = (len(ims) + cols - 1) // cols
    o = np.full((rows * h, min(cols, len(ims)) * w, 3), 255, np.uint8)
    for k, im in enumerate(ims): r, c = divmod(k, cols); o[r * h:r * h + im.shape[0], c * w:c * w + im.shape[1]] = im
    cv2.imwrite(out, o)
if __name__ == '__main__':
    F = anim_g.frames(); sel = [int(v) for v in sys.argv[1].split(',')]
    show([(f, F[f]) for f in sel], S=int(sys.argv[2]) if len(sys.argv) > 2 else 300)
