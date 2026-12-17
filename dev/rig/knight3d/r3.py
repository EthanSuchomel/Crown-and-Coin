import numpy as np, subprocess, sys, cv2, os
F = np.load('/tmp/fr.npy'); yaw = sys.argv[1]; idx = [int(a) for a in sys.argv[2].split(',')]
ims = []
for i in idx:
    np.save('/tmp/Pf.npy', F[i]); subprocess.run(['python3', 'rend4.py', '/tmp/Pf.npy', f'/tmp/r{i}.png', yaw, '6'], check=True, env=dict(os.environ, S='500', WH='600'))
    ims.append(cv2.imread(f'/tmp/r{i}.png'))
h = max(im.shape[0] for im in ims); row = np.full((h + 10, sum(im.shape[1] + 20 for im in ims), 3), 255, np.uint8); x = 0
for im in ims: row[h - im.shape[0]:h, x:x + im.shape[1]] = im; x += im.shape[1] + 20
cv2.imwrite(sys.argv[3], row)
