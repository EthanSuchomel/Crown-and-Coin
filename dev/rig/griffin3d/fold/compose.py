# compose: flying renders 0-47 from FLY + landed renders recoloured to the flying model (LUT from FLY 48 vs LAND 0) -> OUT
import numpy as np, cv2, json, shutil, sys, os
FLY, LAND, OUT = sys.argv[1:4]; os.chdir('/mnt/user-data/uploads/CrownAndCoin-Godot/art3d/griffin3d/renders')
rd_ = lambda p: cv2.imread(p, cv2.IMREAD_UNCHANGED)
def body(b, r): return (b[..., 3] > 200) & (np.abs(b[..., :3].astype(int) - r[..., :3].astype(int)).max(2) < 6)
rb, rr = rd_(f'{FLY}blue_48.png'), rd_(f'{FLY}red_48.png'); sb, sr = rd_(f'{LAND}blue_00.png'), rd_(f'{LAND}red_00.png')
Lr = cv2.cvtColor(rb[..., :3], cv2.COLOR_BGR2LAB)[body(rb, rr)].astype(float); Ls = cv2.cvtColor(sb[..., :3], cv2.COLOR_BGR2LAB)[body(sb, sr)].astype(float)
LUT = []
for c in range(3):
    q = np.linspace(0, 100, 101); xs = np.percentile(Ls[:, c], q); ys = np.percentile(Lr[:, c], q); xs, i = np.unique(xs, return_index=True)
    LUT.append(np.clip(np.interp(np.arange(256), xs, ys[i]), 0, 255).astype(np.uint8))
for i in range(48):
    for t in ('blue', 'red'): shutil.copy(f'{FLY}{t}_{i:02d}.png', f'{OUT}{t}_{i:02d}.png')
NL = len(json.load(open(f'{LAND}probes.json'))); NF = len(json.load(open(f'{FLY}probes.json')))
for i in range(NL):
    bl, rd = rd_(f'{LAND}blue_{i:02d}.png'), rd_(f'{LAND}red_{i:02d}.png')
    keep = (1 - np.clip((np.abs(bl[..., :3].astype(int) - rd[..., :3].astype(int)).max(2) - 4) / 10.0, 0, 1))[..., None]
    for t, im in (('blue', bl), ('red', rd)):
        lab = cv2.cvtColor(im[..., :3], cv2.COLOR_BGR2LAB)
        for c in range(3): lab[..., c] = cv2.LUT(lab[..., c], LUT[c])
        out = im.copy(); out[..., :3] = np.clip(cv2.cvtColor(lab, cv2.COLOR_LAB2BGR) * keep + im[..., :3] * (1 - keep), 0, 255).astype(np.uint8)
        cv2.imwrite(f'{OUT}{t}_{48 + i:02d}.png', out)
for j, i in enumerate(range(65, NF)):   # flying extras (air claw) go after the landed frames
    for t in ('blue', 'red'): shutil.copy(f'{FLY}{t}_{i:02d}.png', f'{OUT}{t}_{48 + NL + j:02d}.png')
json.dump(json.load(open(f'{FLY}probes.json'))[:48] + json.load(open(f'{LAND}probes.json')) + json.load(open(f'{FLY}probes.json'))[65:], open(f'{OUT}probes.json', 'w')); print('composed', OUT)
