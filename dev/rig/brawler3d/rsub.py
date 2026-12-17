import numpy as np, subprocess, os, cv2
def rsub(P, I, sel, out, yaw, pit, S=6000, WH=1100, UVp='UV.npy'):
    T = I[sel[I].all(1)]; vs = np.unique(T); rm = -np.ones(len(P), np.int64); rm[vs] = np.arange(len(vs))
    np.save('/tmp/sP.npy', P[vs]); np.save('/tmp/sI.npy', rm[T]); np.save('/tmp/sUV.npy', np.load(UVp)[vs])
    subprocess.run(['python3', 'rend4.py', '/tmp/sP.npy', out, str(yaw), str(pit), '/tmp/sI.npy', '/tmp/sUV.npy'], check=True, env=dict(os.environ, S=str(S), WH=str(WH)))
    return cv2.imread(out)
