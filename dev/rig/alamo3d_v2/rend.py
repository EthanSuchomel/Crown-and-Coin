import numpy as np, cv2, subprocess, sys
Pf = sys.argv[1]; out = sys.argv[2]; side = sys.argv[3] if len(sys.argv) > 3 else '1'
P = np.load(Pf).astype(np.float32); I = np.load('I.npy').astype(np.int64); UV = np.load('UV.npy').astype(np.float32)
tex = cv2.imread('tex.png'); th, tw = tex.shape[:2]
P.tofile('/tmp/P.bin'); I.tofile('/tmp/I.bin'); UV.tofile('/tmp/UV.bin'); tex.tofile('/tmp/T.raw')
S = 1600; W, H = 1660, 1010
subprocess.run(['./render', '/tmp/P.bin', '/tmp/I.bin', '/tmp/UV.bin', '/tmp/T.raw', str(tw), str(th), '/tmp/O.raw', str(S), str(W), str(H), side], check=True)
O = np.fromfile('/tmp/O.raw', np.uint8).reshape(H, W, 4)
bg = np.full((H, W, 3), 255, np.uint8); a = O[..., 3:] > 0; img = np.where(a, O[..., :3], bg)
cv2.imwrite(out, img)
