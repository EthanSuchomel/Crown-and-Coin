# Smooths the outer-radius map R(direction) of the drone's ball: a spherical Gaussian (SIG_DEG) removes the voxel
# terraces; the detail it removed is added back only where it is bigger than one voxel step (panel seams, the lens
# ring, the vents), shrunk by KEEP_T, so seams and features stay crisp-ish and the stair-steps go.
import numpy as np, cv2
from radial_smooth import NLAT, NLON
def sph_blur(R, sig_deg):
    lat = (np.pi / 2 - (np.arange(NLAT) + 0.5) / NLAT * np.pi); px = NLON / 360.0
    out = np.empty_like(R)
    for i in range(NLAT):
        s = sig_deg * px / max(np.cos(lat[i]), 0.05); s = min(s, NLON / 6)
        k = int(3 * s) | 1; row = np.concatenate([R[i, -k:], R[i], R[i, :k]])
        out[i] = cv2.GaussianBlur(row[None, :].astype(np.float32), (2 * k + 1, 1), s, borderType=cv2.BORDER_REPLICATE)[0, k:k + NLON]
    s = sig_deg * NLAT / 180.0
    return cv2.GaussianBlur(out, (1, int(6 * s) | 1), 0.001, s, borderType=cv2.BORDER_REFLECT)
def smooth_R(R, sig_deg=4.0, keep_t=0.006):
    Rs = sph_blur(R, sig_deg); D = R - Rs
    Dk = np.sign(D) * np.maximum(np.abs(D) - keep_t, 0) * (1 + keep_t / np.maximum(np.abs(D), 1e-6))   # >T: back nearly whole
    Dk[np.abs(D) <= keep_t] = 0
    return Rs + Dk
