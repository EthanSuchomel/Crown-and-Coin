import numpy as np, cv2, subprocess, sys
# rend3.py P.npy out.png yaw pitch : yaw about vertical, then pitch about the body's long axis (positive: from above)
P = np.load(sys.argv[1]).astype(np.float64); yaw, pit = np.radians(float(sys.argv[3])), np.radians(float(sys.argv[4]))
c, s = np.cos(yaw), np.sin(yaw); R1 = np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])
c, s = np.cos(pit), np.sin(pit); R2 = np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])
P = (P @ R1.T @ R2.T).astype(np.float32)
I = np.load(sys.argv[5] if len(sys.argv)>5 else "I.npy").astype(np.int64); UV = np.load(sys.argv[6] if len(sys.argv)>6 else 'UV.npy').astype(np.float32); tex = cv2.imread('tex.png'); th, tw = tex.shape[:2]
P.tofile('/tmp/P.bin'); I.tofile('/tmp/I.bin'); UV.tofile('/tmp/UV.bin'); tex.tofile('/tmp/T.raw')
import os; S = int(os.environ.get("S","900")); W = H = int(os.environ.get("WH","1100"))
subprocess.run(['./render', '/tmp/P.bin', '/tmp/I.bin', '/tmp/UV.bin', '/tmp/T.raw', str(tw), str(th), '/tmp/O.raw', str(S), str(W), str(H), '-1'], check=True)
O = np.fromfile('/tmp/O.raw', np.uint8).reshape(H, W, 4); a = O[..., 3:] > 0
img = np.where(a, O[..., :3], 255).astype(np.uint8); m = a[..., 0]; ys, xs = np.nonzero(m)
cv2.imwrite(sys.argv[2], img[ys.min():ys.max() + 1, xs.min():xs.max() + 1])
