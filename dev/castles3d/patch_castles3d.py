# The castles on the map from Ethan's 3D models (Hi3D, 2026-12-20): "Can you use these 3d models of the castles for the map
# to make them more professional please". Each model is rendered here (render.c + castle.py) at the map's 45-degree view,
# lit from the front-left with soft shadows, and put in index.html:
#  - home castles (Dinosaur volcano, Robot war factory, Mammal waterfall mesa, Mythical floating castle): a board picture
#    with a soft ground shadow (ART.castle_<f>.board), drawn with the middle of its footprint on the hex (castleW / castlePos);
#    a smaller clean picture without the shadow for the panels and icons (ART.castle_<f>.uri).
#  - the neutral castle hex (CTN_SOFT): the stone castle fitted to the hex (hexfit.py), its walls along the hex's sides.
# usage: python3 patch_castles3d.py index.html   (re-runnable: it replaces whatever pictures are there)
import sys, re, json, base64, io, os
from PIL import Image, ImageFilter, ImageEnhance
H = os.path.dirname(os.path.abspath(__file__)); O = H + '/out'
path = sys.argv[1]; s = open(path, encoding='utf8').read()

def webp(png, q=90, w=None):
    im = Image.open(png).convert('RGBA')
    if w and im.width != w: im = im.resize((w, round(im.height * w / im.width)), Image.LANCZOS)
    rgb, a = im.convert('RGB'), im.getchannel('A')
    rgb = rgb.filter(ImageFilter.UnsharpMask(radius=1.2, percent=45, threshold=2))   # a touch crisper after the 3x supersampling
    rgb = ImageEnhance.Color(rgb).enhance(1.08)   # and a little more colour, like the map's art
    im = Image.merge('RGBA', (*rgb.split(), a))
    b = io.BytesIO(); im.save(b, 'WEBP', quality=q, method=6); return 'data:image/webp;base64,' + base64.b64encode(b.getvalue()).decode(), im.size

def art(f):
    bj = json.load(open(f'{O}/board_{f}.json')); ij = json.load(open(f'{O}/icon_{f}.json'))
    buri, (bw, bh) = webp(f'{O}/board_{f}.png', 88)
    iuri, (iw, ih) = webp(f'{O}/icon_{f}.png', 90)
    o = {'uri': iuri, 'ratio': round(ih / iw, 4), 'board': buri, 'bw': bw, 'bh': bh, 'mw': round(bj['model_w_px'], 2),
         'ax': round(bj['ax'], 2), 'ay': round(bj['ay'], 2)}
    if f == 'mythical':   # the Floating Castle hangs in its hex: the middle of the picture on the hex, as before
        o['ax'], o['ay'] = round(bw / 2, 2), round(bh / 2, 2)
    return o

A = {f: art(f) for f in ['dinos', 'robots', 'mammals', 'mythical', 'neutral']}
J = lambda o: json.dumps(o, separators=(', ', ': '))

def sub1(pat, rep, s, flags=0):
    s2, n = re.subn(pat, lambda m: rep, s, count=1, flags=flags)
    if n != 1: raise SystemExit('not found: ' + pat[:80])
    return s2

# ART (the big ART JSON): castle_dinos, castle_robots, castle_neutral as {"uri":..., "ratio":...[, ...]}
for f in ['dinos', 'robots', 'neutral']:
    s = sub1(r'"castle_' + f + r'": \{"uri": "data:[^"]+", "ratio": [0-9.]+[^}]*\}', '"castle_' + f + '": ' + J(A[f]), s)
# the Mammals' castle lives in MAMMAL_ART, the Mythical one in MYTH_ART (uri + castle_ratio)
s = sub1(r'MAMMAL_ART=\{"castle": \{"uri": "data:[^"]+", "ratio": [0-9.]+[^}]*\}', 'MAMMAL_ART={"castle": ' + J(A['mammals']), s)
s = sub1(r'MYTH_ART=\{"castle": "data:[^"]+"', 'MYTH_ART={"castle": "' + A['mythical']['uri'] + '"', s)
s = sub1(r'"castle_ratio": [0-9.]+', '"castle_ratio": ' + str(A['mythical']['ratio']), s)
myth_extra = {k: A['mythical'][k] for k in ['board', 'bw', 'bh', 'mw', 'ax', 'ay']}
s = sub1(r'ART\.castle_mythical=\{uri:MYTH_ART\.castle,ratio:MYTH_ART\.castle_ratio\}[^;]*;',
         'ART.castle_mythical=Object.assign({uri:MYTH_ART.castle,ratio:MYTH_ART.castle_ratio},' + J(myth_extra) + ');', s)

# sizes and placement on the board: a castle with a 3D board picture is sized by the castle itself (not its shadow)
# and stands with the middle of its footprint a little above the hex's middle, so the troop count sits at its gate
old_cw = re.search(r"const castleW=f=>[^\n]*\n", s).group(0)
new_cw = ("const CASTLE_MW=24, CASTLE_MYTH=28, CASTLE_DY=-2.5;   // 3D castles (Ethan's models, 2026-12-20): the castle 24 wide (the Floating Castle 28), its footprint's middle 2.5 above the hex's\n"
          "const castleW=f=>{ const c=ART['castle_'+f]; if(c.board) return (f==='mythical'?CASTLE_MYTH:CASTLE_MW)*c.bw/c.mw;   // the picture's width, shadow and all\n"
          "  return f==='mythical'?26:Math.min(HH-3.5, 2*HFIT/(c.ratio+1/Math.sqrt(3))); };   // the Floating Castle (Ethan, 2026-11-10): drawn big, filling its hex\n"
          "const castleH=f=>{ const c=ART['castle_'+f]; return castleW(f)*(c.board?c.bh/c.bw:c.ratio); };\n"
          "const castlePos=(f,cx,cy)=>{ const c=ART['castle_'+f], w=castleW(f), h=castleH(f); return c.board?[cx-w*c.ax/c.bw, cy-h*c.ay/c.bh+(f==='mythical'?0:CASTLE_DY)]:[cx-w/2,cy-h/2]; };\n")
if 'const CASTLE_MW=' not in s: s = s.replace(old_cw, new_cw, 1)
s = sub1(r"for\(const f of \['dinos','robots','mammals','mythical','neutral'\]\)\{const c=ART\['castle_'\+f\], w=castleW\(f\); d\+=img\('ca-'\+f,c\.uri,\+w\.toFixed\(2\),\+\(w\*c\.ratio\)\.toFixed\(2\),0\);\}",
         "for(const f of ['dinos','robots','mammals','mythical','neutral']){const c=ART['castle_'+f], w=castleW(f); d+=img('ca-'+f,c.board||c.uri,+w.toFixed(2),+castleH(f).toFixed(2),0);}", s)
s = sub1(r"const f=castleArt\(t\), w=castleW\(f\), ch=w\*ART\['castle_'\+f\]\.ratio;\n(\s*)castles\+=`<use href=\"#ca-\$\{f\}\" x=\"\$\{\(cx-w/2\)\.toFixed\(2\)\}\" y=\"\$\{\(cy-ch/2\)\.toFixed\(2\)\}\"/>`;",
         "const f=castleArt(t), [px,py]=castlePos(f,cx,cy);\n      castles+=`<use href=\"#ca-${f}\" x=\"${px.toFixed(2)}\" y=\"${py.toFixed(2)}\"/>`;", s)

# the neutral castle hex: the stone castle fitted to the hex (its walls along the hex's sides), on the map's own ground
fit = json.load(open(f'{O}/tile_neutral_fit.json'))
turi, (tw, th) = webp(f'{O}/tile_neutral.png', 88)
R_UNITS = 17.6   # the hex the walls fit in (the board's hex is 18 from middle to corner)
k = R_UNITS / fit['R_px']   # board units per pixel
s = sub1(r'const CTN_SOFT="data:[^"]+";[^\n]*', f'const CTN_SOFT="{turi}";   // the neutral castle hex from Ethan\'s 3D model (dev/castles3d), on the map\'s own ground\n'
         f'const CTN_W={tw * k:.3f}, CTN_H={th * k:.3f}, CTN_X={fit["cx"] * k:.3f}, CTN_Y={fit["cy"] * k:.3f};   // its size, and where the hex\'s middle is in it, in board units', s)
s = sub1(r"d\+=img\('ctn',CTN_SOFT,\+\(GND_R\*Math\.sqrt\(3\)\*1\.10811\)\.toFixed\(2\),\+\(2\*GND_R\*1\.10938\)\.toFixed\(2\),0\);",
         "d+=img('ctn',CTN_SOFT,CTN_W,CTN_H,0);", s)
s = sub1(r'if\(ctile\) terr\+=`<use href="#ctn" x="\$\{\(cx-GND_R\*Math\.sqrt\(3\)\*1\.10811/2\)\.toFixed\(2\)\}" y="\$\{\(cy-GND_R\*1\.10938\)\.toFixed\(2\)\}"/>`;',
         'if(ctile) terr+=`<use href="#ctn" x="${(cx-CTN_X).toFixed(2)}" y="${(cy-CTN_Y).toFixed(2)}"/>`;', s)
open(path, 'w', encoding='utf8').write(s)
print('ok', {f: (A[f]['bw'], A[f]['bh'], len(A[f]['board']) // 1024, len(A[f]['uri']) // 1024) for f in A}, 'tile', tw, th, len(turi) // 1024)
