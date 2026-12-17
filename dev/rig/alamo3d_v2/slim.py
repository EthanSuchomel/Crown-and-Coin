# Slims the Alamosaurus model's hind legs to the 2D picture's proportions, 1:1:
# in Ethan's 2D picture, at every height between the ground and the belly, the near hind leg's width is r(t) times the
# near front leg's width (measured row by row between the dark outlines; t = 0 at the ground, 1 at the belly).
# Here each hind leg is narrowed about its own centre line so that its side-on width is r(t) x the same-side front
# leg's width at that height, and its front-to-back depth (unseen in the 2D) by the same rule against the front leg's
# depth. Above the belly the change fades out over the thigh into the hip, only near the leg's own centre.
# TUCK (optional): moves the far hind leg forward so the near leg hides it as much as in the 2D picture.
import numpy as np, json, sys
P = np.load('P.npy').astype(np.float64); Q = P.copy()
TUCK = '--tuck' in sys.argv
y0 = P[:, 1].min(); h = P[:, 1] - y0
HB = 0.1056          # belly clearance between the legs (model units, measured on the side silhouette)
HT = 0.20            # top of the fade (upper thigh / hip)
ref = json.load(open('ref_rows.json'))
rt = np.array([r['t'] for r in ref]); rr = np.array([r['hind'] / r['front'] for r in ref])
o = np.argsort(rt); rt, rr = rt[o], rr[o]
rs = np.array([np.median(rr[max(0, i - 5):i + 6]) for i in range(len(rr))])   # rolling median: outline-picking noise
fo = np.array([r['far_off'] / r['hind'] for r in ref])[o]; fos = np.array([np.median(fo[max(0, i - 5):i + 6]) for i in range(len(fo))])
def ss(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
HIND = (-0.06, 0.19); FRONT = (0.19, 0.45)
side = {'near': P[:, 0] < 0, 'far': P[:, 0] > 0}
TOP = 0.94
T = np.linspace(0.02, TOP, 47)
def legstats(zr, sd, t):
    band = side[sd] & (np.abs(h - t * HB) < 0.0025) & (P[:, 2] > zr[0]) & (P[:, 2] < zr[1])
    q = P[band]; return q[:, 2].min(), q[:, 2].max(), q[:, 0].min(), q[:, 0].max()
rep = {}
for sd in ('near', 'far'):
    hs = np.array([legstats(HIND, sd, t) for t in T]); fs = np.array([legstats(FRONT, sd, t) for t in T])
    hw, hd = hs[:, 1] - hs[:, 0], hs[:, 3] - hs[:, 2]; fw, fd = fs[:, 1] - fs[:, 0], fs[:, 3] - fs[:, 2]
    r = np.interp(T, rt, rs)
    fz = np.minimum(1, r * fw / hw); fx = np.minimum(1, r * fd / hd)
    zc = (hs[:, 0] + hs[:, 1]) / 2; xc = (hs[:, 2] + hs[:, 3]) / 2
    # smooth the per-height curves a little (5-sample running mean)
    k = np.ones(5) / 5; sm = lambda a: np.convolve(np.pad(a, 2, mode='edge'), k, 'valid')
    fz, fx, zc, xc = sm(fz), sm(fx), sm(zc), sm(xc)
    sel = side[sd] & (P[:, 2] > HIND[0]) & (P[:, 2] < HIND[1]) & (h < HT)
    t = np.clip(h[sel] / HB, T[0], T[-1])
    Fz, Fx, Zc, Xc = (np.interp(t, T, a) for a in (fz, fx, zc, xc))
    hw_at = np.interp(t, T, sm(hw))
    # weight: full on the leg below the belly; above, fades with height and with distance from the leg's centre
    above = ss(HB * TOP, HT, h[sel])
    rad = 1 - ss(0.5 * hw_at * 1.15, 0.5 * hw_at * 2.2, np.abs(P[sel, 2] - Zc))
    w = (1 - above) + above * 0 if False else (1 - above) * np.where(h[sel] < HB * TOP, 1, rad)
    sz = 1 - w * (1 - Fz); sx = 1 - w * (1 - Fx)
    Q[sel, 2] = Zc + (P[sel, 2] - Zc) * sz
    Q[sel, 0] = Xc + (P[sel, 0] - Xc) * sx
    if TUCK and sd == 'far':
        # far leg's back edge sits far_off x (near width) behind the near leg's back edge, as in the 2D
        near_back = np.array([legstats(HIND, 'near', tt)[0] for tt in T]); near_w = rep['near']['new_w']
        far_back_new = zc - (zc - hs[:, 0]) * fz
        dz = sm((near_back + (rep['near']['zc'] - near_back) * (1 - rep['near']['fz'])) - np.interp(T, rt, fos) * near_w - far_back_new)
        Dz = np.interp(t, T, dz) * (1 - above)
        Q[sel, 2] += Dz
        rep['far_dz'] = [round(float(v), 4) for v in dz[::8]]
    rep[sd] = dict(fz=fz, fx=fx, zc=zc, new_w=hw * fz)
    print(sd, 'hind w', np.round(hw[::8], 4), 'front w', np.round(fw[::8], 4), 'r', np.round(r[::8], 3))
    print(sd, 'fz', np.round(fz[::8], 3), 'fx', np.round(fx[::8], 3), 'verts', int(sel.sum()))
if TUCK: print('far dz', rep['far_dz'])
np.save(sys.argv[1], Q.astype(np.float32))
