# Battle transition, round 9 (Ethan, 2026-12-20): "That transition looked a little weird with the arena taking the place of the
# hexes it should be that the screen zooms in so the border is touching bottom to top not that it stops and has the other
# hexes peel away".
# Now: one continuous zoom until the two hexes' shared border runs the full height of the screen (the attacker's hex filling
# one half, the defender's the other). The arena fades in over the last stretch of that same zoom, growing in step with the
# board, its middle on the border, and arrives at its own size as the camera stops. No hex-shaped window, no pull-back.
# Coming back is the same in reverse: the arena fades as the board starts to pull out, then the board eases out to normal.
def rep(s,a,b,n=1):
    assert s.count(a)==n,(a[:90],s.count(a)); return s.replace(a,b)
s=open('index.html',encoding='utf-8').read()
s=rep(s,"const WAR_T={in:4300, rest:160, open:1300, close:1100, out:2900, hold:700};",
        "const WAR_T={in:4800, out:3300, hold:700};")
i=s.index("// the camera for a fight: the map's view stays put;"); j=s.index("// the arena's grass field, in the battle overlay's pixels")
s=s[:i]+r"""// the camera for a fight: the map's view stays put; the drawn map is turned and scaled (CSS) until the two hexes' shared
// border stands upright down the middle of the arena and runs the full height of the screen, the attacker on its army's side
function warCam(f){
  const m=$('#map'), ov=$('#arenaOv'); if(!m||!ov||!m.clientWidth) return null;
  const v=_vb||vbFor(null), Wm=m.clientWidth, Hm=m.clientHeight, k=Math.min(Wm/v[2],Hm/v[3]), ox=(Wm-v[2]*k)/2-v[0]*k, oy=(Hm-v[3]*k)/2-v[1]*k;
  const tA=fightTeam(f), L=tA===0?f.from:f.to, Rh=tA===0?f.to:f.from, [lx,ly]=hexCenter(L), [rx,ry]=hexCenter(Rh);
  const ang=-Math.atan2(ry-ly,rx-lx), q=[k*(lx+rx)/2+ox, k*(ly+ry)/2+oy];   // the border's middle, in the map's pixels
  const wasHid=ov.hidden; if(wasHid){ ov.style.visibility='hidden'; ov.hidden=false; }   // (measured while laid out)
  const mr=m.getBoundingClientRect(), o=ov.getBoundingClientRect(), W=ov.clientWidth, H=ov.clientHeight, A=H?arenaField():null;
  if(wasHid){ ov.hidden=true; ov.style.visibility=''; } if(!H) return null;
  const fx=A?A.x+A.w/2:W/2, fy=H/2;   // the arena's middle line (the border goes there), the screen's middle height
  // the border is one hex side long (HR): scaled so it spans the screen's height exactly
  const full={x:o.left-mr.left+fx, y:o.top-mr.top+fy, a:ang, s:H/HR/k};
  return {q, W, H, fc:[fx,fy], oc:[o.left-mr.left, o.top-mr.top], id:{x:q[0],y:q[1],a:0,s:1}, full};
}
"""+s[j:]
s=rep(s,"""// the arena overlay for a camera view: its grass field's middle on the border's middle, at the matching size (Z at full zoom)
function ovCss(st){ const W=WAR; return `translate(${(st.x-W.oc[0]-W.fc[0]).toFixed(2)}px,${(st.y-W.oc[1]-W.fc[1]).toFixed(2)}px) scale(${(W.Z*st.s/W.full.s).toFixed(5)})`; }""",
"""// the arena overlay for a camera view: its middle line on the border, growing with the board (its own size at full zoom)
function ovCss(st){ const W=WAR; return `translate(${(st.x-W.oc[0]-W.fc[0]).toFixed(2)}px,${(st.y-W.oc[1]-W.fc[1]).toFixed(2)}px) scale(${(st.s/W.full.s).toFixed(5)})`; }""")
s=rep(s,"const WAR_EASE_IN='cubic-bezier(.5,0,.25,1)', WAR_EASE_OPEN='cubic-bezier(.45,0,.3,1)', WAR_EASE_OUT='cubic-bezier(.6,0,.35,1)';",
        "const WAR_EASE_IN='cubic-bezier(.5,0,.25,1)', WAR_EASE_OUT='cubic-bezier(.55,0,.35,1)';")
i=s.index("async function warOpen(f){"); j=s.index("function warReset(){")
s=s[:i]+r"""async function warOpen(f){
  const W0=WAR; if(!W0) return; await W0.started;
  const ov=$('#arenaOv');
  if(WAR!==W0||!ov.classList.contains('arprep')) return;
  const [fx,fy]=W0.fc;
  ov.style.transition='none'; ov.style.clipPath=''; ov.style.transformOrigin=`${fx}px ${fy}px`; ov.style.opacity='0';
  // the arena rides the same zoom as the board and fades in over its last stretch, arriving at its own size as it stops
  const fade=W0.cam&&W0.cam.playState!=='finished';
  const run=warRun(ov,camKeys(W0.id,W0.full,u=>({opacity:fade?sstep(.8,.985,u):1})),WAR_T.in,WAR_EASE_IN);
  if(fade){ try{ await W0.cam.ready; run.an.startTime=W0.cam.startTime; }catch(e){} }   // frame for frame with the board
  else run.an.currentTime=WAR_T.in-450;   // the camera got there first (the arena was slow to load): a short fade
  W0.open=true;
  await Promise.all([WAR_Z, run.done]); if(WAR!==W0) return;
  ov.style.transform=''; ov.style.opacity=''; ov.style.transformOrigin=''; ov.classList.remove('arprep');
}
"""+s[j:]
i=s.index("async function warClose(f){"); j=s.index("// a battle that ends some other way")
s=s[:i]+r"""async function warClose(f){
  const ov=$('#arenaOv'), m=$('#map'), W0=WAR;
  if(!W0||!W0.open||reducedMotion()){ showArena(false); warReset(); return; }
  W0.open=false;
  const [fx,fy]=W0.fc;
  // the board starts to pull out, the arena shrinking with it and fading back into the two hexes, then out to the whole board
  ov.style.transition='none'; ov.style.clipPath=''; ov.style.transformOrigin=`${fx}px ${fy}px`; ov.style.opacity='1'; ov.style.transform=ovCss(W0.full);
  $('#app').classList.remove('warzoom'); WAR_HEX=null; try{ renderWarMarks(); }catch(e){}
  const d=warRun(ov,camKeys(W0.full,W0.id,u=>({opacity:1-sstep(.005,.17,u)})),WAR_T.out,WAR_EASE_OUT), e=warRun(m,camKeys(W0.full,W0.id),WAR_T.out,WAR_EASE_OUT);
  await Promise.all([d.done,e.done]);
  ov.hidden=true; ov.style.transition=''; ov.style.clipPath=''; ov.style.transform=''; ov.style.opacity=''; ov.style.transformOrigin=''; ov.classList.remove('arprep');
  warReset();
}
"""+s[j:]
open('index.html','w',encoding='utf-8').write(s); print('ok')
# (same day) the turn finishes before the arena starts to fade in (and starts only after it has faded out on the way back),
# and the arena fades in at nearly its own size over the whole screen, not as a small box growing with the board
s=open('index.html',encoding='utf-8').read()
s=rep(s,"const camAt=(A,B,u)=>({x:A.x+(B.x-A.x)*u, y:A.y+(B.y-A.y)*u, a:A.a+(B.a-A.a)*u,",
        "const camAt=(A,B,u,r=u)=>({x:A.x+(B.x-A.x)*u, y:A.y+(B.y-A.y)*u, a:A.a+(B.a-A.a)*r,")
s=rep(s,"function ovCss(st){ const W=WAR; return `translate(${(st.x-W.oc[0]-W.fc[0]).toFixed(2)}px,${(st.y-W.oc[1]-W.fc[1]).toFixed(2)}px) scale(${(st.s/W.full.s).toFixed(5)})`; }",
        "function ovCss(st){ const W=WAR; return `translate(${(st.x-W.oc[0]-W.fc[0]).toFixed(2)}px,${(st.y-W.oc[1]-W.fc[1]).toFixed(2)}px) scale(${Math.pow(st.s/W.full.s,.07).toFixed(5)})`; }   // grows only the last few percent")
s=rep(s,"function camKeys(A,B,ov){ const K=[]; for(let i=0;i<=WAR_N;i++){ const u=i/WAR_N, st=camAt(A,B,u),",
        "function camKeys(A,B,ov,rot){ const K=[]; for(let i=0;i<=WAR_N;i++){ const u=i/WAR_N, st=camAt(A,B,u,rot?rot(u):u),")
s=rep(s,"const run=warRun(m,camKeys(WAR.id,WAR.full),WAR_T.in,WAR_EASE_IN);","const run=warRun(m,camKeys(WAR.id,WAR.full,null,WAR_ROT_IN),WAR_T.in,WAR_EASE_IN);")
s=rep(s,"const run=warRun(ov,camKeys(W0.id,W0.full,u=>({opacity:fade?sstep(.8,.985,u):1})),WAR_T.in,WAR_EASE_IN);",
        "const run=warRun(ov,camKeys(W0.id,W0.full,u=>({opacity:fade?sstep(.8,.985,u):1}),WAR_ROT_IN),WAR_T.in,WAR_EASE_IN);")
s=rep(s,"const d=warRun(ov,camKeys(W0.full,W0.id,u=>({opacity:1-sstep(.005,.17,u)})),WAR_T.out,WAR_EASE_OUT), e=warRun(m,camKeys(W0.full,W0.id),WAR_T.out,WAR_EASE_OUT);",
        "const d=warRun(ov,camKeys(W0.full,W0.id,u=>({opacity:1-sstep(.005,.17,u)}),WAR_ROT_OUT),WAR_T.out,WAR_EASE_OUT), e=warRun(m,camKeys(W0.full,W0.id,null,WAR_ROT_OUT),WAR_T.out,WAR_EASE_OUT);")
s=rep(s,"const WAR_EASE_IN='cubic-bezier(.5,0,.25,1)', WAR_EASE_OUT='cubic-bezier(.55,0,.35,1)';",
        "const WAR_EASE_IN='cubic-bezier(.5,0,.25,1)', WAR_EASE_OUT='cubic-bezier(.55,0,.35,1)';\nconst WAR_ROT_IN=u=>sstep(0,.74,u), WAR_ROT_OUT=u=>sstep(.24,1,u);   // the turn: done before the arena fades in; begun after it fades out")
open('index.html','w',encoding='utf-8').write(s)
