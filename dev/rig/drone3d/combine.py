import numpy as np
def combine(tag='rb', rotor='smooth', flip=True):
    """body (rebuilt) + rotor; part 0 body, 1 rotor. The rotor's mast foot is pushed down into the cap."""
    v = np.load(f'body_v_{tag}.npy').astype(np.float64); f = np.load(f'body_f_{tag}.npy').astype(np.int64)
    if flip: f = f[:, ::-1]
    if rotor == 'smooth':
        Pr = np.load('rotor_v.npy').astype(np.float64); Ir = np.load('rotor_f.npy').astype(np.int64)
        if flip: Ir = Ir[:, ::-1]
        low = Pr[:, 1] < 0.178; Pr[low, 1] = 0.150 + (Pr[low, 1] - Pr[low, 1].min()) * 0.0
    else:
        P = np.load('P.npy').astype(np.float64); I = np.load('I_orig.npy'); R = I[(P[I][:, :, 1] >= 0.169).all(1)]
        u = np.unique(R); remap = -np.ones(len(P), np.int64); remap[u] = np.arange(len(u)); Pr = P[u]; Ir = remap[R]
    Pc = np.vstack([v, Pr]); Ic = np.vstack([f, Ir + len(v)]); part = np.r_[np.zeros(len(v), np.uint8), np.ones(len(Pr), np.uint8)]
    return Pc, Ic, part
