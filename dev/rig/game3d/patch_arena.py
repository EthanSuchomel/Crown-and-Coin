"""Puts the 3D-rendered dinosaur sheets into arena.html (Pachycephalosaurus, Dilophosaurus, Megaraptor, Stegosaurus,
Alamosaurus; the Triceratops went in on 2026-12-09). Numbers from make_game_sheets.py (game_sheets.json)."""
import json, re, sys
P = sys.argv[1] if len(sys.argv) > 1 else 'arena.html'
s = open(P, encoding='utf-8').read()
G = json.load(open('dev/rig/game3d/game_sheets.json'))
def rep(old, new, count=1):
    global s
    assert s.count(old) == count, (old[:80], s.count(old)); s = s.replace(old, new)
# 1) sheet CSS
CSS = {'galli': 'pachy', 'dilo': 'dilo', 'mega': 'mega', 'quetz': 'stego'}
for key, nm in CSS.items():
    g = G[key]; fw, fh = g['frame']
    m = re.search(r"\.dns-" + nm + r"\{[^\n]*\n", s); assert m, nm
    s = s[:m.start()] + (f".dns-{nm}{{aspect-ratio:{fw}/{fh};background-size:{g['frames']*100}% 100%}}.fighter.blue .dns-{nm}{{background-image:url('dino/{nm}_sheet3d_blue.webp')}}"
                         f".fighter.red .dns-{nm}{{background-image:url('dino/{nm}_sheet3d_red.webp')}}\n") + s[m.end():]
g = G['alamo']; fw, fh = g['frame']
m = re.search(r"\.dns-stego\{[^\n]*\n", s)
s = s[:m.end()] + (f".dns-alamo{{aspect-ratio:{fw}/{fh};background-size:{g['frames']*100}% 100%}}.fighter.blue .dns-alamo{{background-image:url('dino/alamo_sheet3d_blue.webp')}}"
                   f".fighter.red .dns-alamo{{background-image:url('dino/alamo_sheet3d_red.webp')}}\n") + s[m.end():]
# 2) unit numbers
def disp_h(key):   # 97% of the frame's shown height, like the Triceratops
    g = G[key]; return 0.97 * g['artW'] * 1.06 * g['frame'][1] / g['frame'][0]
def setT(key, **kv):
    global s
    m = re.search(r"\n  " + key + r":\{label:[^\n]*\n[^\n]*\n", s); assert m, key
    block = m.group(0)
    for k, v in kv.items():
        val = json.dumps(v).replace(' ', '') if not isinstance(v, str) else v
        if re.search(r"([{,])" + k + r":", block):
            block = re.sub(r"([{,])" + k + r":(\[[^\]]*\]|'[^']*'|[^,}\]]+)", lambda mm: mm.group(1) + k + ':' + val, block, count=1)
        else:   # add it after walkSheet/sheet keys: at the end of the first line's key list
            block = block.replace(",ranged:", f",{k}:{val},ranged:", 1)
    s = s[:m.start()] + block + s[m.end():]
for key in ('galli', 'dilo', 'mega', 'quetz'):
    g = G[key]; w = float(re.search(r"\n  " + key + r":\{[^\n]*?[{,]w:([0-9.]+)", s).group(1))
    kv = dict(artW=g['artW'], ratio=round(disp_h(key) / w, 4), sheet=g['frames'], runFrames=12, stride=g['stride'], atkFrames=13, atkSteps=g['atkSteps'], bob=0.05)
    if key == 'quetz': kv.update(lungeDur=g['lunge'][0], strikeAt=g['lunge'][1])   # the full-body tail swing is 30 rendered frames
    setT(key, **kv)
# Dilophosaurus: the spit leaves from the snout tip of its spit frame
g = G['dilo']; fw = g['frame'][0]; cx, cy = g['snout_px']
w = float(re.search(r"\n  dilo:\{[^\n]*?[{,]w:([0-9.]+)", s).group(1)); h = disp_h('dilo')
up = (213 - cy) / fw * g['artW'] * 1.06   # snout height above the feet (feetY 213 in the dilo render)
setT('dilo', shotAt=[round(cx / fw * 1.06 - 0.03, 3), round(1 - up / h, 3)])
# Alamosaurus: from the cut-out picture with CSS-animated legs to the 3D sheet
g = G['alamo']; w = 21
rep("legs:true,multi:4}", "multi:4}")
setT('alamo', artW=g['artW'], ratio=round(disp_h('alamo') / w, 4), walkSheet='true', sheet=g['frames'], sheetClass="'mms dns-alamo'", runFrames=12, runCycle=0.7,
     stride=g['stride'], atkFrames=13, atkSteps=g['atkSteps'])
rep("lungeDur:.6,strikeAt:.3,bob:0.4,bobRate:0.5,multi:4},   //", "lungeDur:.6,strikeAt:.3,bob:0.05,bobRate:0.5,multi:4},   // 3D-rendered sheet (2026-12-17): its walk already bobs;")
# 3) shadows under the feet and the Alamosaurus' stun stars over its new head position
rep(".u-galli::after{left:16%;right:12%}.u-alamo::after{left:30%;right:17%}.u-mega::after{left:30%;right:22%}",
    ".u-galli::after{left:46%;right:24%}.u-dilo::after{left:45%;right:23%}.u-alamo::after{left:46%;right:22%}.u-mega::after{left:30%;right:34%}.u-quetz::after{left:23%;right:13%}")
rep(".u-alamo .stunfx{left:80%;width:22%;bottom:93%}", ".u-alamo .stunfx{left:75%;width:22%;bottom:86%}")
# 4) preload: the Alamosaurus' still picture is built in (data:), so name its sheet stem directly
rep("  if(k==='dragon') stems.add('myth/flame');", "  if(k==='dragon') stems.add('myth/flame');\n  if(k==='alamo') stems.add('dino/alamo');   // its 3D sheet (its still picture is built in)")
open(P, 'w', encoding='utf-8').write(s); print('ok')
