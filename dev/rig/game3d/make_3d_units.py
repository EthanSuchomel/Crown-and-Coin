"""The 3D-rendered Mammals and Mythical units -> game sheets + units3d.json for patch_arena_3d_units.py.
(Ethan, 2026-12-20: "Sweet lets implement everything in!")

Mammals (files under mammal/): Gorilla (ape), Porcupine (porc), Rhino, Palaeoloxodon (eleph), Bat, Desmodus (gbat).
Mythical (files under myth/): Minion, Mage, Minotaur, Griffin (6 sheets), Dragon (5 sheets).

Each unit's frames are cropped to what they all cover, then padded left/right so the standing body sits in the middle of
the frame (the shadow and stun stars are on the unflipped unit box, so the body must be in its middle). The Bats' frames
are also shifted so the body stays put while the wings beat, as on their test page.

The numbers place the new picture where the drawn one was, at the size Ethan approved on the test pages:
  - ground units, Minion, Mage, Minotaur, Griffin: the same standing height as the drawn one (the Griffin landed)
  - Dragon: the same body width as the drawn one landed, x1.25 (its tail is longer than the drawn one's)
  - Bats: the same typical span (the Bat x1.25)
  - feet on the drawn feet (the Bats: the body on the drawn body)
The old pictures were shown 106% of the unit box (margin -3%); the new ones fill the box (artW wide), moved down by
artDrop of their height. Frames are shrunk to about PXU pixels per field unit (the arena is 100 units wide)."""
import json, re, base64, io, os, math, numpy as np
from PIL import Image
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '../../..')) + '/'
RIG = ROOT + 'dev/rig/'
PXU = 32          # pixels per field unit in the game sheets (an iPad's arena is about 2200 pixels across)
MAXW = 16000      # a WebP can't be wider than 16383
ARENA = open(ROOT + 'arena.html', encoding='utf-8').read()

def css_old(cls):   # an old Mammal sheet, built into arena.html's style sheet
    m = re.search(r"\.fighter\.blue \." + cls + r"\{background-image:url\('data:image/png;base64,([^']+)'\)", ARENA)
    return Image.open(io.BytesIO(base64.b64decode(m.group(1)))).convert('RGBA')
def box(a):         # alpha box (x0, y0, x1, y1), inclusive
    m = a[..., 3] > 8; ys = np.nonzero(m.any(1))[0]; xs = np.nonzero(m.any(0))[0]
    return int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())
def frames_of(path, fw, n=None):
    a = np.array(Image.open(path).convert('RGBA')); n = n or a.shape[1] // fw
    return [a[:, i * fw:(i + 1) * fw] for i in range(n)]
def steps(N, I, s):  # attack frame k starts at share q: impact frame I lands at strikeAt (s = strikeAt/lungeDur)
    q = lambda r: s * r / I if r <= I else s + (1 - s) * (r - I) / (N - 1 - I)
    return [round(s - 0.02, 3) if k + 1 == I else round((q(k) + q(k + 1)) / 2, 3) for k in range(N - 1)]

M = 'mammal/'; Y = 'myth/'
U = {
 'ape':  dict(src='ape3d/out/ape3d_{t}.png', meta='ape3d/out/ape3d_meta.json', out=M + 'ape_sheet3d', old=('css', 'mms-ape', 9), w=4.6, match='height', shadow=0.88, atk=(6, 3, .14 / .32)),
 'porc': dict(src='porc3d/out/porc3d_{t}.png', meta='porc3d/out/porc3d_meta.json', out=M + 'porc_sheet3d', old=('css', 'mms-porc', 9), w=4.2, match='height', shadow=0.88, atk=(6, 3, .14 / .32)),
 'rhino': dict(src='rhino3d/out/rhino3d_{t}.png', meta='rhino3d/out/rhino3d_meta.json', out=M + 'rhino_sheet3d', old=('css', 'mms-rhino', 13), w=11.408, match='height', shadow=0.74, atk=(6, 3, .18 / .4)),
 'eleph': dict(src='eleph3d/out/eleph3d_{t}.png', meta='eleph3d/out/eleph3d_meta.json', out=M + 'eleph_sheet3d', old=('css', 'mms-eleph', 25), w=19.432, match='height', shadow=0.54, atk=(6, 3, .35 / .7)),
 'bat':  dict(src='bat3d/out/bat3d_{t}.png', meta='bat3d/out/bat3d_meta.json', out=M + 'bat_sheet3d', old=('css', 'mms-bat', 16), w=4.2, match='span', k=1.25),
 'gbat': dict(src='bat3d/out/gbat3d_{t}.png', meta='bat3d/out/gbat3d_meta.json', out=M + 'gbat_sheet3d', old=('css', 'mms-gbat', 16), w=8.8, match='span', k=1.0),
 'minion': dict(src='minion3d/out/minion3d_{t}.png', meta='minion3d/out/minion3d_meta.json', out=Y + 'minion_sheet3d', old=('file', Y + 'minion_blue.png', 1), w=1.5, match='height', shadow=0.88, atk=(6, 3, .13 / .3)),
 'mage': dict(src='mage3d/out/mage3d_{t}.png', meta='mage3d/out/mage3d_meta.json', out=Y + 'mage_sheet3d', old=('file', Y + 'mage_blue.png', 1), w=2.8, match='height', shadow=0.88, atk=(8, 4, .3 / .6)),
 'minotaur': dict(src='minotaur3d/minotaur3d_{t}.png', meta='minotaur3d/minotaur3d_meta.json', out=Y + 'minotaur_sheet3d', old=('file', Y + 'minotaur_swing_blue.png', 15), w=6.6, match='height', shadow=0.88, atk=(6, 3, .36 / .6)),
 'griffin': dict(sheets=['hover', 'soar', 'walk', 'bite', 'claw', 'airclaw'], src='griffin3d/out/griffin3d_{s}_{t}.png', meta='griffin3d/out/griffin3d_meta.json',
                 counts=dict(hover=24, soar=24, walk=17, bite=16, claw=16, airclaw=16), out=Y + 'griffin3d', old=('file', Y + 'griffin_walk_blue.png', 24), w=10.0, match='height'),
 'dragon': dict(sheets=['hover', 'soar', 'breath', 'walk', 'swipe'], src='dragon3d/out/dragon3d_{s}_{t}.png', meta='dragon3d/out/dragon3d_meta.json',
                counts=dict(hover=24, soar=24, breath=16, walk=17, swipe=16), out=Y + 'dragon3d', old=('file', Y + 'dragon_walk_blue.png', 24), w=21.35, match='width', k=1.25),
}
os.makedirs(ROOT + 'mammal', exist_ok=True)
RES = {}
for key, u in U.items():
    meta = json.load(open(RIG + u['meta'])); fw, fh = meta['frame']
    # ---- the old picture's frame 0 (the drawn unit standing; a Bat with its wings as drawn first) ----
    kind, ref, on = u['old']
    old = css_old(ref) if kind == 'css' else Image.open(ROOT + ref).convert('RGBA')
    oa = np.array(old); ofw = oa.shape[1] // on; ofh = oa.shape[0]; o0 = oa[:, :ofw]
    ox0, oy0, ox1, oy1 = box(o0)
    w = u['w']; sO = 1.06 * w / ofw                      # field units per old pixel
    Pold = ofh * sO; Hold_el = Pold - 0.06 * w             # the old picture's height; the old unit box's height
    # ---- the new frames, by sheet ----
    multi = 'sheets' in u
    if multi:
        SH = {s: {t: frames_of(RIG + u['src'].format(s=s, t=t), fw)[:u['counts'][s]] for t in ('blue', 'red')} for s in u['sheets']}
        f0 = SH['walk']['blue'][0]
    else:
        SH = {'all': {t: frames_of(RIG + u['src'].format(t=t), fw, meta['frames']) for t in ('blue', 'red')}}
        f0 = SH['all']['blue'][0]
    nx0, ny0, nx1, ny1 = box(f0)
    # shifts: the Bats' body is held still (as on their test page); everyone else's frames stay as rendered
    if u['match'] == 'span':
        B = [(b[0] * fw, b[1] * fh) for b in meta['body']]
        sh = [(round(B[0][0] - b[0]), round(B[0][1] - b[1])) for b in B]
        cx, cy = B[0]
    else:
        sh = None; cx = (nx0 + nx1 + 1) / 2; cy = None
    # union of what every frame covers (after its shift)
    X0 = Y0 = 10 ** 9; X1 = Y1 = -1
    for s, tt in SH.items():
        for i, f in enumerate(tt['blue']):
            if not (f[..., 3] > 8).any(): continue
            b = box(f); dx, dy = sh[i] if sh else (0, 0)
            X0 = min(X0, b[0] + dx); X1 = max(X1, b[2] + dx); Y0 = min(Y0, b[1] + dy); Y1 = max(Y1, b[3] + dy)
    gy = meta.get('ground', None)
    top = Y0 - 2; bot = Y1 + 3
    if gy is not None: bot = max(bot, int(math.ceil(gy * fh)) + 2)
    hw = int(math.ceil(max(cx - X0, X1 + 1 - cx))) + 2; W2 = 2 * hw; H2 = bot - top
    pl = hw - cx                                           # x in the new frame = x + pl (fractional; rounded when pasting)
    def place(f, i):
        dx, dy = sh[i] if sh else (0, 0)
        c = np.zeros((H2, W2, 4), np.uint8); X = int(round(pl)) + dx; Yo = -top + dy
        src = f[max(0, -Yo):min(fh, H2 - Yo), max(0, -X):min(fw, W2 - X)]
        c[max(0, Yo):max(0, Yo) + src.shape[0], max(0, X):max(0, X) + src.shape[1]] = src; return c
    PX = lambda fx: (fx * fw + round(pl)) / W2              # rendered-frame fraction -> new-frame fraction
    PY = lambda fy: (fy * fh - top) / H2
    # ---- size ----
    n0 = place(f0, 0); bx0, by0, bx1, by1 = box(n0)
    if u['match'] == 'height': sN = (oy1 - oy0 + 1) * sO / (by1 - by0 + 1)
    elif u['match'] == 'width': sN = (ox1 - ox0 + 1) * sO / (bx1 - bx0 + 1) * u.get('k', 1)
    else:   # typical span: median sqrt(box w x box h) over the wing beat
        def span(fr): return np.median([math.sqrt((b[2] - b[0]) * (b[3] - b[1])) for b in (box(x) for x in fr)])
        ob = [oa[:, i * ofw:(i + 1) * ofw] for i in range(16)]
        sN = sO * span(ob) / span(SH['all']['blue'][:16]) * u['k']
    artW = sN * W2; Hn = sN * H2
    nfr = max(len(v['blue']) for v in SH.values())
    scale = min(1.0, PXU * artW / W2, MAXW / (nfr * W2))
    W3 = max(2, int(round(W2 * scale / 2)) * 2); H3 = max(2, int(round(H2 * W3 / W2)))
    # ---- placement ----
    ocx = (ox0 + ox1 + 1) / 2
    artDx = (ocx - ofw / 2) * sO                            # the old body's middle, from the unit's x (facing right)
    if u['match'] == 'span':                                 # Bats: the body on the drawn body (frame 0's alpha centroid)
        m = o0[..., 3] > 8; ys, xs = np.nonzero(m); artDx = (xs.mean() - ofw / 2) * sO
        oldY = 0.03 * w - (ofh - ys.mean()) * sO; newY = PY(cy / fh) * H2
    else:                                                    # feet on the drawn feet
        oldY = 0.03 * w - (ofh - (oy1 + 1)) * sO; newY = PY(gy) * H2
    drop = (oldY + (H2 - newY) * sN) / Hn                    # move the picture down this share of its height
    # ---- write the sheets ----
    files = {}
    for s, tt in SH.items():
        for t, fr in tt.items():
            ims = [Image.fromarray(place(f, i)).resize((W3, H3), Image.LANCZOS) if scale < 1 else Image.fromarray(place(f, i)) for i, f in enumerate(fr)]
            sheet = Image.new('RGBA', (W3 * len(ims), H3))
            for i, im in enumerate(ims): sheet.paste(im, (i * W3, 0))
            name = u['out'] if s == 'all' else u['out'] + '_' + s
            path = f"{name}_{t}.webp"; sheet.save(ROOT + path, 'WEBP', quality=88, alpha_quality=100, method=6)
            files.setdefault(s, {})[t] = path
    r = dict(files=files, frames={s: len(v['blue']) for s, v in SH.items()}, frame=[W3, H3], artW=round(artW, 3), artDx=round(artDx, 4),
             artAR=round(H3 / W3, 5), artDrop=round(drop, 4), w=w, scale=round(scale, 3))
    # shadow and stun stars, on the (unflipped) unit box, whose middle is the body's
    sx = lambda field_w: round(field_w / artW, 4)
    if u['match'] == 'span' or multi:                        # flyers: as before (40% of the old width), same spot on the field
        r['shadow'] = dict(w=sx(0.4 * w), bottom=round(-0.03 * Hold_el / Hn, 4), h=round(0.11 * Hold_el / Hn, 4))
    else:                                                    # ground units: on the ground line under the body, deep enough for the near feet
        g = 1 - PY(gy) - drop; foot = (by1 + 1) / H2
        hh = max(0.13 * Hold_el / Hn, 2.5 * max(0.0, foot - PY(gy)))
        r['shadow'] = dict(w=sx(u['shadow'] * w), bottom=round(g - hh / 2, 4), h=round(hh, 4))
    r['stun'] = dict(cx=round(0.5 + (0.26 * w - artDx) / artW, 4), w=sx(0.4 * w), bottom=round(1 - by0 / H2 - drop, 4))
    # walking, attacks and the unit's own points (as new-frame fractions, drawn facing right)
    sf = meta.get('strideFrac')
    if sf: r['stride'] = round(sf * fw / W2 * artW, 3)
    if 'chargeStrideFrac' in meta: r['chgStride'] = round(meta['chargeStrideFrac'] * fw / W2 * artW, 3); r['chgFrames'] = meta['chgFrames']; r['chgN'] = meta['chargeFrames']
    if 'atk' in u: N, I, s_ = u['atk']; r['atkSteps'] = steps(N, I, s_); r['atkFrames'] = meta['atkFrames']
    if 'atk2Frames' in meta: r['atk2Frames'] = meta['atk2Frames']
    if 'trumpetFrames' in meta: r['trumpet'] = [meta['trumpetFrames'], meta['trumpetN']]
    if key in ('bat', 'gbat'): r['atkSteps'] = [0.125, 0.25, 0.375, 0.5, 0.625, 0.75, 0.875]; r['atkFrames'] = 16
    if multi: r['atkSteps'] = [round(i / 16, 4) for i in range(1, 16)]
    P = lambda p: [round(PX(p[0]), 4), round(PY(p[1]), 4)]
    for k in ('shotAt', 'hitAt', 'staffAt', 'horn', 'beak'):
        if k in meta: r[k] = P(meta[k])
    if key == 'eleph': r['ring'] = P((0.7358, 0.1381))
    if key == 'dragon':
        mo = meta['mouth']; r['mouth'] = [P(m) for m in mo]; mean = np.mean(mo[2:14], 0); r['mouthMean'] = P(mean)
    RES[key] = r; print(key, {k: v for k, v in r.items() if k not in ('files', 'mouth')})
json.dump(RES, open(RIG + 'game3d/units3d.json', 'w'), indent=1)
