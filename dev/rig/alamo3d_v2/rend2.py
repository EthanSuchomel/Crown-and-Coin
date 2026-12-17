import numpy as np, cv2, subprocess, sys
# rend2.py P.npy out.png yaw_deg : yaw rotates the model about the vertical axis before the side render (camera at -x)
P = np.load(sys.argv[1]).astype(np.float64); yaw = np.radians(float(sys.argv[3]))
c, s = np.cos(yaw), np.sin(yaw); R = np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])
P = (P @ R.T).astype(np.float32)
I = np.load('I.npy').astype(np.int64); UV = np.load('UV.npy').astype(np.float32); tex = cv2.imread('tex.png'); th, tw = tex.shape[:2]
P.tofile('/tmp/P.bin'); I.tofile('/tmp/I.bin'); UV.tofile('/tmp/UV.bin'); tex.tofile('/tmp/T.raw')
S = 1600; W, H = 1700, 1010
subprocess.run(['./render', '/tmp/P.bin', '/tmp/I.bin', '/tmp/UV.bin', '/tmp/T.raw', str(tw), str(th), '/tmp/O.raw', str(S), str(W), str(H), '-1'], check=True)
O = np.fromfile('/tmp/O.raw', np.uint8).reshape(H, W, 4); a = O[..., 3:] > 0
cv2.imwrite(sys.argv[2], np.where(a, O[..., :3], 255).astype(np.uint8))
