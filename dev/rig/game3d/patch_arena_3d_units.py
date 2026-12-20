# Puts the 3D-rendered Mammals and Mythical units into arena.html (Ethan, 2026-12-20: "Sweet lets implement everything in!"):
# Gorilla (ape), Porcupine (porc), Rhino, Palaeoloxodon (eleph), Bat, Desmodus (gbat), Minion, Mage, Minotaur, Griffin, Dragon.
# Numbers from make_3d_units.py (units3d.json). Run from the repo root: python3 dev/rig/game3d/patch_arena_3d_units.py
import json, re
G = json.load(open('dev/rig/game3d/units3d.json'))
s = open('arena.html', encoding='utf-8').read()
def rep(old, new, count=1):
    global s
    assert s.count(old) == count, (old[:90], s.count(old)); s = s.replace(old, new)
def pct(v): return f'{v * 100:.2f}%'
def js(v): return json.dumps(v).replace(' ', '')
# ---------- old pictures these replace: drop their style rules (the Mammals' sheets were built in; the Mythical ones are files) ----------
n0 = len(s)
s, k = re.subn(r"\n\.fighter\.(?:blue|red) \.mms-(?:ape|porc|rhino|eleph|bat|gbat)\{background-image:url\('data:image/png;base64,[^']+'\)\}", '', s); assert k == 12, k
for line in ["\n.mms-dragon{aspect-ratio:560/480}.fighter.blue .mms-dragon{background-image:url('myth/dragon_hover_blue.png')}.fighter.red .mms-dragon{background-image:url('myth/dragon_hover_red.png')}",
             "\n.fighter.soar.blue .mms-dragon{background-image:url('myth/dragon_soar_blue.png')}.fighter.soar.red .mms-dragon{background-image:url('myth/dragon_soar_red.png')}",
             "\n.mms-minotaur{aspect-ratio:171/192;background-size:1500% 100%}.fighter.blue .mms-minotaur{background-image:url('myth/minotaur_swing_blue.png')}.fighter.red .mms-minotaur{background-image:url('myth/minotaur_swing_red.png')}",
             "\n.mms.fls.mms-griffin,.mms.fls.mms-dragon{background-size:2400% 100%}   /* 24 frames */",
             "\n.mms-griffin{aspect-ratio:261/256}.fighter.blue .mms-griffin{background-image:url('myth/griffin_hover_blue.png')}.fighter.red .mms-griffin{background-image:url('myth/griffin_hover_red.png')}",
             "\n.fighter.soar.blue .mms-griffin{background-image:url('myth/griffin_soar_blue.png')}.fighter.soar.red .mms-griffin{background-image:url('myth/griffin_soar_red.png')}",
             "\n/* landed Dragon or Griffin: Ethan's folded-wing picture, walking (frame 0 standing, 1-8 the walk) */",
             "\n.fighter.landed.blue .mms-dragon{background-image:url('myth/dragon_walk_blue.png')!important}.fighter.landed.red .mms-dragon{background-image:url('myth/dragon_walk_red.png')!important}",
             "\n.fighter.landed.blue .mms-griffin{background-image:url('myth/griffin_walk_blue.png')!important}.fighter.landed.red .mms-griffin{background-image:url('myth/griffin_walk_red.png')!important}"]:
    rep(line, '')
print('old rules removed:', n0 - len(s), 'characters')
# ---------- CSS: the new sheets, placed by the numbers ----------
css = ['/* 3D-rendered Mammals and Mythical units (2026-12-20): sheets under mammal/ and myth/. Each picture fills its unit box (artW wide; the',
       '   body in its middle) and is moved down (translateY) so the feet stand where the drawn ones did; shadow and stun stars at the same spot */',
       '.mms.mms3{width:100%;margin:0}']
FLY = ('bat', 'gbat', 'griffin', 'dragon')
for k, g in G.items():
    fw, fh = g['frame']; c = 'm3-' + k; F = g['files']
    first = 'all' if 'all' in F else 'hover'
    css.append(f".mms3.{c}{{aspect-ratio:{fw}/{fh};background-size:{g['frames'][first] * 100}% 100%;transform:translateY({pct(g['artDrop'])})}}"
               f".fighter.blue .{c}{{background-image:url('{F[first]['blue']}')}}.fighter.red .{c}{{background-image:url('{F[first]['red']}')}}")
    for sh in F:
        if sh in ('all', 'hover'): continue
        css.append(''.join(f".fighter.{t}.s3-{sh} .{c}{{background-image:url('{F[sh][t]}');background-size:{g['frames'][sh] * 100}% 100%}}" for t in ('blue', 'red')))
    d = g['shadow']; side = (1 - d['w']) / 2; st = g['stun']
    css.append(f".fighter{'.flyer' if k in FLY else ''}.u-{k}::after{{left:{pct(side)};right:{pct(side)};bottom:{pct(d['bottom'])};height:{pct(d['h'])}}}"
               f".u-{k} .stunfx{{left:{pct(st['cx'] - st['w'] / 2)};width:{pct(st['w'])};bottom:{pct(st['bottom'])}}}")
# Palaeoloxodon: its War Trumpet is in its sheet now (the drawn trumpeting picture is not shown)
css.append(".fighter.shout.u-eleph .mms{visibility:visible}.u-eleph .eshout{display:none!important}")
# Dragon's fire run: the flame starts at its mouth (the breath frames' mouth), the same size on the field as before
g = G['dragon']; wf = 0.859 * 1.06 * 21.35 / g['artW']; mx, my = g['mouthMean']; fw, fh = g['frame']
css.append(f".m3-dragon .blowfx{{left:{pct(mx - 0.975 * wf)};top:{pct(my - 0.029 * wf * (276 / 340) * (fw / fh))};width:{pct(wf)}}}")
anchor = ".fighter.flyer::after{left:30%;right:30%;bottom:-3%;height:11%;opacity:.8}"
rep(anchor, "\n".join(css) + "\n" + anchor)
# ---------- TYPES ----------
def setT(key, **kv):
    global s
    m = re.search(r'\b' + key + r':\{label:', s); d = 0
    for p in range(m.start() + len(key) + 1, len(s)):
        if s[p] == '{': d += 1
        elif s[p] == '}':
            d -= 1
            if d == 0: break
    block = s[m.start():p + 1]; nb = block
    for k, v in kv.items():
        val = v if isinstance(v, str) else js(v)
        r = re.compile(r'([,{\s])' + k + r':(\{[^{}]*(\{[^{}]*\}[^{}]*)*\}|\[[^\[\]]*(\[[^\[\]]*\][^\[\]]*)*\]|[^,}\n]+)')
        if r.search(nb): nb = r.sub(lambda mm: mm.group(1) + k + ':' + val, nb, count=1)
        else: nb = nb[:-1] + ',' + k + ':' + val + '}'
    s = s[:m.start()] + nb + s[p + 1:]
def art(k): g = G[k]; return dict(artW=g['artW'], artDx=g['artDx'], artAR=g['artAR'], artDrop=g['artDrop'])
def ground(k, **extra):
    g = G[k]
    setT(k, walkSheet='true', sheet=g['frames']['all'], runFrames=16, sheetClass=f"'mms mms3 m3-{k}'", stride=g['stride'], atkFrames=g['atkFrames'],
         atkSteps=g['atkSteps'], bob=0.05, lungeFwd=0, **extra, **art(k))
ground('ape')
ground('porc', shotAt=G['porc']['shotAt'], noRecoil='true')
g = G['rhino']; ground('rhino', chgFrames=g['chgFrames'], chgN=g['chgN'], chgStride=g['chgStride'])
g = G['eleph']; ground('eleph', atk2Frames=g['atk2Frames'], trumpetFrames=g['trumpet'], ring=g['ring'])
ground('minion')
g = G['mage']; ground('mage', staff=g['hitAt'], staffRest=g['staffAt'])
ground('minotaur')
for k in ('bat', 'gbat'):
    g = G[k]; setT(k, sheet=24, sheetClass=f"'mms fls mms3 m3-{k}'", flapN=16, atkFrames=16, atkSteps=g['atkSteps'], **art(k))
for k in ('griffin', 'dragon'):
    g = G[k]; setT(k, sheet=24, sheetClass=f"'mms fls mms3 m3-{k}'", sheets3=g['frames'], stride=g['stride'], atkSteps=g['atkSteps'], **art(k))
setT('dragon', mouth=G['dragon']['mouthMean'], mouthLand=G['dragon']['beak'])
# ---------- frames ----------
# Griffin / Dragon: one sheet per move. Landed: the walk (by the ground covered), bite and claw swipe taking turns (Griffin) or
# the claw swipe (Dragon). Flying: the wing beat, the glide while it soars, the air claw (Griffin), the fire breath for 1 s
# after it breathes and all through its fire run (Dragon). Attacks play their 16 frames across the lunge.
rep("      } else if(f.T.flapSheet){   // Bats: wings beat all the way up and down (they stop as it falls)",
    "      } else if(f.T.sheets3){   // 3D Griffin and Dragon: a sheet for each move (the class s3-<move> picks it)\n"
    "        const so=!!(f.T.soar&&!f.dead&&!over&&f.walking&&f.lunge<0&&f.baseAlt>(ALT+LOW_ALT)/2&&!(f.stun>0));\n"
    "        if(so!==!!f.soaring){ f.soaring=so; e.classList.toggle('soar',so); }\n"
    "        const bw=!!(f.swoop&&f.swoop.st===1&&!f.dead&&!over&&!(f.stun>0)&&(f.x-AW/2)*(f.team===HOLD?1:-1)>-16);   // fire run: blowing fire from the middle on\n"
    "        if(bw!==!!f.blowShown){ f.blowShown=bw; e.classList.toggle('blowing',bw); }\n"
    "        const ld=!!(f.grounded&&!f.dead); if(ld!==!!f.landedShown){ f.landedShown=ld; e.classList.toggle('landed',ld); }\n"
    "        const S=f.T.sheets3, atk=f.lunge>=0&&!over&&!(f.stun>0)&&!f.dead, q=atk?f.lunge/f.T.lungeDur:0;\n"
    "        const ak=()=>{ const A=f.T.atkSteps; let i=A.findIndex(v=>q<v); return i<0?A.length:i; };\n"
    "        let sh,k;\n"
    "        if(f.dead){ sh=f.sh3||'hover'; k=f.frame||0; }\n"
    "        else if(ld){ if(atk){ sh=S.swipe?'swipe':(f.alt2?'claw':'bite'); k=ak(); }\n"
    "          else{ sh='walk'; k=(f.walking&&!over&&!(f.stun>0))?1+Math.floor((f.odo||0)/f.T.stride*16)%16:0; } }\n"
    "        else if(S.breath&&(bw||clock-(f.breathAt??-9)<1)){ sh='breath'; k=Math.floor((bw?clock+f.phase:clock-f.breathAt)*16)%16; }\n"
    "        else if(atk&&S.airclaw){ sh='airclaw'; k=ak(); }\n"
    "        else{ sh=so?'soar':'hover'; k=Math.floor(((clock+(f.wph??(f.wph=f.phase)))/(so?f.T.soar.period:f.T.flap))*S[sh])%S[sh]; }\n"
    "        if(sh!==f.sh3){ if(f.sh3) e.classList.remove('s3-'+f.sh3); e.classList.add('s3-'+sh); f.sh3=sh; f.fkey=''; }\n"
    "        if(sh+k!==f.fkey){ f.fkey=sh+k; (f.sheetEl||(f.sheetEl=e.querySelector('.mms'))).style.backgroundPosition=(k/(S[sh]-1)*100).toFixed(3)+'% 0'; }\n"
    "        fr=f.frame=k;\n"
    "      } else if(f.T.flapSheet){   // Bats: wings beat all the way up and down (they stop as it falls)")
# ground units: the Palaeoloxodon's War Trumpet (raise, trumpet with trunk flicks, lower, as on its test page) and the Rhino's
# charging gallop (by the ground covered)
rep("        if(f.lunge>=0&&f.T.atkFrames&&!over&&!(f.stun>0)){ const q=f.lunge/f.T.lungeDur, S=f.T.atkSteps; let k=S?S",
    "        if(f.shoutT>0&&f.T.trumpetFrames&&!over&&!f.dead){ const [T0]=f.T.trumpetFrames, s_=f.T.trumpet.dur-f.shoutT;\n"
    "          fr=s_<0.12?T0:s_<0.24?T0+1:f.shoutT<=0.16?T0+4:T0+2+Math.floor((s_-0.24)/0.3)%2; }\n"
    "        else if(f.lunge>=0&&f.T.atkFrames&&!over&&!(f.stun>0)){ const q=f.lunge/f.T.lungeDur, S=f.T.atkSteps; let k=S?S")
rep("        else if(f.walking&&!over&&f.lunge<0&&!(f.stun>0)){\n          const fast=",
    "        else if(f.rcharge&&f.T.chgFrames&&!over&&!(f.stun>0)&&!f.dead) fr=f.T.chgFrames+Math.floor((f.odo||0)/f.T.chgStride*f.T.chgN)%f.T.chgN;   // Rhino Charge: its gallop\n"
    "        else if(f.walking&&!over&&f.lunge<0&&!(f.stun>0)){\n          const fast=")
rep("if(T.atk2Frames) f.alt2=!f.alt2;", "if(T.atk2Frames||T.sheets3) f.alt2=!f.alt2;", 2)   # the Griffin's bite and claw take turns
# ---------- points on the new pictures ----------
rep("  const sa=f.T.shotAt; shootFrom(f,f.x+f.face*(sa?sa[0]-0.5:0.35)*(f.T.artW||f.T.w),f.y-f.alt-f.h*(sa?1-sa[1]:0.55),t,f.shotMult); }",
    "  const sa=f.T.shotAt, sp=sa&&f.T.artDx!=null?artPt(f,sa[0],sa[1]):null;   // 3D: from the quills on its picture\n"
    "  shootFrom(f,sp?sp.x:f.x+f.face*(sa?sa[0]-0.5:0.35)*(f.T.artW||f.T.w),sp?sp.y:f.y-f.alt-f.h*(sa?1-sa[1]:0.55),t,f.shotMult); }")
rep("  const st=f.T.staff, p0={x:f.x+f.face*(st[0]-0.5)*f.T.w,y:f.y-f.alt-f.h*(1-st[1])};",
    "  const st=f.T.staff, p0=f.T.artDx!=null?artPt(f,st[0],st[1]):{x:f.x+f.face*(st[0]-0.5)*f.T.w,y:f.y-f.alt-f.h*(1-st[1])};   // 3D: the orb, held out at the cast")
rep("  const m=ms[Math.floor(R()*ms.length)], st=f.T.staff;\n  zap(f,[{x:f.x+f.face*(st[0]-0.5)*f.T.w,y:f.y-f.alt-f.h*(1-st[1])},aimPt(m)]);",
    "  const m=ms[Math.floor(R()*ms.length)], st=f.T.staffRest||f.T.staff;\n  zap(f,[f.T.artDx!=null?artPt(f,st[0],st[1]):{x:f.x+f.face*(st[0]-0.5)*f.T.w,y:f.y-f.alt-f.h*(1-st[1])},aimPt(m)]);")
rep("  const M=f.grounded?f.T.mouthLand:f.T.mouth, mx=f.x+f.face*(M[0]-0.5)*f.T.w, my=f.y-f.alt-f.h*(1-M[1]);",
    "  f.breathAt=clock;   // 3D Dragon: its fire-breath frames play for 1 s\n"
    "  const M=f.grounded?f.T.mouthLand:f.T.mouth, MP=f.T.artDx!=null?artPt(f,M[0],M[1]):null, mx=MP?MP.x:f.x+f.face*(M[0]-0.5)*f.T.w, my=MP?MP.y:f.y-f.alt-f.h*(1-M[1]);")
rep("  const hx=f.x+f.face*(f.T.w*(0.708-0.5)), hy=f.y-f.h*0.84;",
    "  const RP=f.T.ring&&f.T.artDx!=null?artPt(f,f.T.ring[0],f.T.ring[1]):null, hx=RP?RP.x:f.x+f.face*(f.T.w*(0.708-0.5)), hy=RP?RP.y:f.y-f.h*0.84;   // 3D: from its raised trunk")
# ---------- loading: the new sheet files ----------
rep("for(const m of t.matchAll(/url\\([\"']?((?:myth|dino|robot)\\/[^\"')]+)[\"']?\\)/g)) out.add(m[1]);",
    "for(const m of t.matchAll(/url\\([\"']?((?:myth|dino|robot|mammal)\\/[^\"')]+)[\"']?\\)/g)) out.add(m[1]);")
rep("  const R3={robot:'brawler',rarch:'archer',rknight:'knight',rlong:'longbow',rtank:'ltank'}; if(R3[k]) stems.add('robot/'+R3[k]);",
    "  const R3={robot:'brawler',rarch:'archer',rknight:'knight',rlong:'longbow',rtank:'ltank'}; if(R3[k]) stems.add('robot/'+R3[k]);\n"
    "  const N3={ape:'mammal/ape',porc:'mammal/porc',rhino:'mammal/rhino',eleph:'mammal/eleph',bat:'mammal/bat',gbat:'mammal/gbat',minion:'myth/minion',minotaur:'myth/minotaur',griffin:'myth/griffin3d',dragon:'myth/dragon3d'};\n"
    "  if(N3[k]) stems.add(N3[k]); if(/^mage/.test(k)) stems.add('myth/mage');   // 3D sheets (2026-12-20)")
open('arena.html', 'w', encoding='utf-8').write(s); print('patched', len(s))
