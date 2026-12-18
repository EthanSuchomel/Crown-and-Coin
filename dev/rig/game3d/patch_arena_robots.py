# Puts the five 3D-rendered Robot units into arena.html (Ethan, 2026-12-17: "implement the new robot sprites into the
# game"): Brawler (robot), Archer (rarch), Knight (rknight), Longbow (rlong), Laser Tank (rtank). Numbers from
# make_robot_sheets.py (robot_sheets.json). Run from the repo root: python3 dev/rig/game3d/patch_arena_robots.py
import json, re
G = json.load(open('dev/rig/game3d/robot_sheets.json'))
s = open('arena.html').read()
def rep(old, new, count=1):
    global s
    assert s.count(old) == count, (old[:90], s.count(old)); s = s.replace(old, new)
def pct(v): return f'{v * 100:.2f}%'
# ---------- CSS: the new sheets (files under robot/), placed by the numbers ----------
CLS = {'robot': ('rbs', 'rb3'), 'rarch': ('ras', 'ra3'), 'rknight': ('rks', 'rk3'), 'rlong': ('rls', 'rl3'), 'rtank': ('rts', 'rt3')}
css = ['/* 3D-rendered Robots (2026-12-17): sheet files under robot/; each picture moved down (translateY; the tank cannon by top) so the feet stand where the',
       '   drawn ones did; the ground patch and stun stars resized to the same spot on the field as before */']
for k, (base, c) in CLS.items():
    g = G[k]; fw, fh = g['frame']; hr = g['hold'] / g['hnew']; ww = (2.854 if k == 'robot' else None)
    css.append(f".{base}.{c}{{aspect-ratio:{fw}/{fh};background-size:{g['frames'] * 100}% 100%;transform:translateY({pct(g['drop'])})}}"
               f".fighter.blue .{base}.{c}{{background-image:url('robot/{g['file']}_sheet3d_blue.webp')}}.fighter.red .{base}.{c}{{background-image:url('robot/{g['file']}_sheet3d_red.webp')}}")
    w = {'robot': 2.854, 'rarch': 2.632, 'rknight': 7.058, 'rlong': 5.371, 'rtank': 19.845}[k]; aw = g['artW']
    side = (1 - 0.88 * w / aw) / 2; scx = 0.5 + (0.76 - g['ocx']) * w / aw; sw = 0.40 * w / aw
    css.append(f".u-{k}::after{{left:{pct(side)};right:{pct(side)};bottom:{pct(-0.06 * hr)};height:{pct(0.13 * hr)}}}"
               f".u-{k} .stunfx{{left:{pct(scx - sw / 2)};width:{pct(sw)};bottom:{pct(0.94 * hr)}}}")
g = G['rtank']
css.append(f".u-rtank .rtc{{background-size:{g['cannon3dN'] * 100}% 100%;transform-origin:{pct(g['pivot'][0])} {pct(g['pivot'][1])};top:{pct(g['drop'])}}}"
           f".fighter.blue.u-rtank .rtc{{background-image:url('robot/ltank_cannon3d_blue.webp')}}.fighter.red.u-rtank .rtc{{background-image:url('robot/ltank_cannon3d_red.webp')}}"
           f".u-rtank .rtt{{display:none}}")
rep(".fighter.flyer::after{left:30%;right:30%;bottom:-3%;height:11%;opacity:.8}",
    "\n".join(css) + "\n.fighter.flyer::after{left:30%;right:30%;bottom:-3%;height:11%;opacity:.8}")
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
        val = v if isinstance(v, str) else json.dumps(v).replace(' ', '')
        r = re.compile(r'([,{\s])' + k + r':(\{[^{}]*(\{[^{}]*\}[^{}]*)*\}|\[[^\[\]]*(\[[^\[\]]*\][^\[\]]*)*\]|[^,}\n]+)')
        if r.search(nb): nb = r.sub(lambda mm: mm.group(1) + k + ':' + val, nb, count=1)
        else: nb = nb[:-1] + ',' + k + ':' + val + '}'
    s = s[:m.start()] + nb + s[p + 1:]
def art(k): g = G[k]; return dict(artW=g['artW'], artDx=g['dx'], artAR=round(g['frame'][1] / g['frame'][0], 5), artDrop=g['drop'])
setT('robot', sheet=19, runFrames=12, sheetClass="'rbs rb3'", stride=G['robot']['stride'], bob=0.05, **art('robot'))
setT('rarch', sheet=18, runFrames=8, sheetClass="'ras ra3'", stride=G['rarch']['stride'], bob=0.05,
     gun='{muzzles:' + json.dumps(G['rarch']['muzzles']).replace(' ', '') + ',alt:true}', **art('rarch'))
setT('rknight', sheet=18, runFrames=8, sheetClass="'rks rk3'", stride=G['rknight']['stride'], bob=0.05, atkFrames=9,
     atkSteps=[0.11, 0.22, 0.33, 0.42, 0.52, 0.64, 0.76, 0.88], glowX=G['rknight']['glowX'], **art('rknight'))
setT('rlong', sheet=10, runFrames=6, sheetClass="'rls rl3'", stride=G['rlong']['stride'], bob=0.05,
     gun='{muzzles:' + json.dumps(G['rlong']['muzzles']).replace(' ', '') + '}', **art('rlong'))
g = G['rtank']
setT('rtank', sheet=7, runFrames=6, sheetClass="'rts rt3'", stride=g['stride'], muzzle=g['muzzle'], pivot=g['pivot'],
     cannonN=[g['cannon']['idle'], g['cannon']['fire']], **art('rtank'))
# ---------- placement: the picture is centred on its body, which stands where the drawn body did ----------
rep("const pivotPt=f=>({x:f.x+f.face*(f.T.pivot[0]-0.5)*f.T.w,y:f.y-f.alt-f.h*(1-f.T.pivot[1])});",
    "// 3D-rendered units (artDx): the picture's middle is its body's; artPt = a point of the picture (frame fractions, as\n"
    "// drawn facing right) on the field\n"
    "const artLeft=f=>f.x+f.face*f.T.artDx-f.T.artW/2;\n"
    "function artPt(f,px,py){ const T=f.T, H=T.artW*T.artAR; return {x:artLeft(f)+T.artW*(f.face>0?px:1-px), y:f.y-f.alt+T.artDrop*H-H*(1-py)}; }\n"
    "const pivotPt=f=>f.T.artDx!=null?artPt(f,f.T.pivot[0],f.T.pivot[1]):({x:f.x+f.face*(f.T.pivot[0]-0.5)*f.T.w,y:f.y-f.alt-f.h*(1-f.T.pivot[1])});")
rep("const REST_AIM=Math.atan2((TYPES.rtank.muzzle[1]-TYPES.rtank.pivot[1])*TYPES.rtank.w*TYPES.rtank.ratio,(TYPES.rtank.muzzle[0]-TYPES.rtank.pivot[0])*TYPES.rtank.w)*180/Math.PI;",
    "const REST_AIM=(T=>Math.atan2((T.muzzle[1]-T.pivot[1])*(T.artW?T.artW*T.artAR:T.w*T.ratio),(T.muzzle[0]-T.pivot[0])*(T.artW||T.w))*180/Math.PI)(TYPES.rtank);")
rep("  const vx=(T.muzzle[0]-T.pivot[0])*T.w, vy=(T.muzzle[1]-T.pivot[1])*f.h;",
    "  const vx=(T.muzzle[0]-T.pivot[0])*(T.artW||T.w), vy=(T.muzzle[1]-T.pivot[1])*(T.artDx!=null?T.artW*T.artAR:f.h);")
rep("    e.style.left=(f.x-f.T.w/2)+'%';", "    e.style.left=(f.T.artDx!=null?artLeft(f):f.x-f.T.w/2)+'%';")
# shots: from the picture's cannons; the Archer fires both lasers from one arm-cannon, the arms taking turns
rep("    for(const [mx,my] of f.T.gun.muzzles) shootFrom(f,f.x+f.face*(mx-0.5)*f.T.w,f.y-f.alt-f.h*(1-my),t,1,'laser',st); return; }   // two lasers, one from each cannon",
    "    if(f.T.gun.alt){ const [mx,my]=f.T.gun.muzzles[f.arm==='l'?1:0], p=artPt(f,mx,my); shootFrom(f,p.x,p.y,t,1,'laser',st); shootFrom(f,p.x,p.y+0.15,t,1,'laser',st); return; }   // Archer: both lasers from the arm that punches out\n"
    "    for(const [mx,my] of f.T.gun.muzzles){ const p=f.T.artDx!=null?artPt(f,mx,my):{x:f.x+f.face*(mx-0.5)*f.T.w,y:f.y-f.alt-f.h*(1-my)}; shootFrom(f,p.x,p.y,t,1,'laser',st); } return; }   // two lasers, one from each cannon")
# shield wall line: on the drawn shield of the new frame
rep("    const ks=W.knights, T=W.T, x=ks.reduce((s,k)=>s+k.x,0)/ks.length+W.face*T.w*0.3;",
    "    const ks=W.knights, T=W.T, x=T.glowX!=null?ks.reduce((s,k)=>s+artPt(k,T.glowX,0).x,0)/ks.length:ks.reduce((s,k)=>s+k.x,0)/ks.length+W.face*T.w*0.3;")
# ---------- frames ----------
rep("        fr=(f.walking&&!over)?1+Math.floor(f.phase/9/f.T.runCycle*RF)%RF:0;\n"
    "        const cf=(f.beamOn&&!over&&!(f.stun>0))?1+Math.floor(clock*14)%3:0, ce=f.cannonEl||(f.cannonEl=e.querySelector('.rtc'));",
    "        fr=(f.walking&&!over)?(f.T.stride?1+Math.floor((f.odo||0)/f.T.stride*RF)%RF:1+Math.floor(f.phase/9/f.T.runCycle*RF)%RF):0;   // 3D: the treads roll by the distance driven\n"
    "        const CN=f.T.cannonN, fireC=f.beamOn&&!over&&!(f.stun>0);   // 3D cannon: 8 frames crackling while idle (12 a second), 6 blazing while the beam fires (14 a second)\n"
    "        const cf=CN?(fireC?CN[0]+Math.floor(clock*14)%CN[1]:Math.floor((clock+f.phase)*12)%CN[0]):fireC?1+Math.floor(clock*14)%3:0, ce=f.cannonEl||(f.cannonEl=e.querySelector('.rtc'));")
rep("ce.style.backgroundPosition=(cf/3*100).toFixed(3)+'% 0';", "ce.style.backgroundPosition=(cf/(CN?CN[0]+CN[1]-1:3)*100).toFixed(3)+'% 0';")
rep("        if(f.lunge>=0){ const q=f.lunge; fr=q<f.T.strikeAt*.7?1+RF:q<f.T.strikeAt+.07?2+RF:3+RF; }\n"
    "        else if(f.walking&&!over) fr=1+Math.floor(f.phase/9/f.T.runCycle*RF)%RF;",
    "        if(f.lunge>=0&&f.T.atkFrames){ const q=f.lunge/f.T.lungeDur, S=f.T.atkSteps; let k=S.findIndex(v=>q<v); if(k<0) k=S.length; fr=f.T.atkFrames+k; }   // 3D: the 9-frame cut, hitting on its 5th frame\n"
    "        else if(f.lunge>=0){ const q=f.lunge; fr=q<f.T.strikeAt*.7?1+RF:q<f.T.strikeAt+.07?2+RF:3+RF; }\n"
    "        else if(f.walking&&!over) fr=f.T.stride?1+Math.floor((f.odo||0)/f.T.stride*RF)%RF:1+Math.floor(f.phase/9/f.T.runCycle*RF)%RF;")
rep("        if(f.lunge>=0){ const q=f.lunge-f.T.strikeAt; fr=q<0?1+RF:q<.07?2+RF:q<.15?3+RF:1+RF; }\n"
    "        else if(f.walking&&!over) fr=1+Math.floor(f.phase/9/f.T.runCycle*RF)%RF;",
    "        if(f.lunge>=0&&f.T.gun.alt){ const q=f.lunge-f.T.strikeAt, b=2+RF+(f.arm==='l'?4:0); fr=q<-.07?1+RF:q<0?b:q<.07?b+1:q<.15?b+2:b+3; }   // 3D Archer: both arms bent, then one arm straightens, fires, bends back (the arms take turns)\n"
    "        else if(f.lunge>=0){ const q=f.lunge-f.T.strikeAt; fr=q<0?1+RF:q<.07?2+RF:q<.15?3+RF:1+RF; }\n"
    "        else if(f.walking&&!over) fr=f.T.stride?1+Math.floor((f.odo||0)/f.T.stride*RF)%RF:1+Math.floor(f.phase/9/f.T.runCycle*RF)%RF;")
rep("      else if(f.walking&&!over) fr=1+Math.floor(f.phase/9/f.T.runCycle*RF)%RF;\n      if(fr!==f.frame)",
    "      else if(f.walking&&!over) fr=f.T.stride?1+Math.floor((f.odo||0)/f.T.stride*RF)%RF:1+Math.floor(f.phase/9/f.T.runCycle*RF)%RF;\n      if(fr!==f.frame)")
# ---------- loading: the robot/ sheet files ----------
rep("for(const m of t.matchAll(/url\\([\"']?((?:myth|dino)\\/[^\"')]+)[\"']?\\)/g)) out.add(m[1]);",
    "for(const m of t.matchAll(/url\\([\"']?((?:myth|dino|robot)\\/[^\"')]+)[\"']?\\)/g)) out.add(m[1]);")
rep("  if(k==='ptero') stems.add('dino/ptero');",
    "  if(k==='ptero') stems.add('dino/ptero');\n"
    "  const R3={robot:'brawler',rarch:'archer',rknight:'knight',rlong:'longbow',rtank:'ltank'}; if(R3[k]) stems.add('robot/'+R3[k]);   // 3D sheets (the drawn ones are built in)")
open('arena.html', 'w').write(s); print('patched', len(s))
