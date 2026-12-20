# Battle transition, round 8 (Ethan, 2026-12-20): "Can you make the zoom and transition smoother please? It looks a little
# choppy and shaky".
# Why it was choppy: the camera was moved by script one frame at a time, so any work on the page (the arena setting the
# armies up while the board zooms) held frames back; the board was repainted on the fly to stay sharp (each repaint a hitch);
# and the zoom ran as two separate moves (in, then dive), with the arena's fade driven by a CSS transition that only roughly
# followed the camera, so the arena slid a little against the board ("shaky").
# Now the whole camera path is built up front as keyframes and handed to the browser's animator (Web Animations), which runs
# it on the GPU thread: script work can't stall it, and the browser paints the board once at the sharpest zoom the path
# reaches, so it stays sharp with no repaints along the way. The zoom in is one continuous move. The arena's keyframes are
# worked out from the same camera path, frame for frame, so it can't drift against the board.
def rep(s,a,b,n=1):
    assert s.count(a)==n,(a[:90],s.count(a)); return s.replace(a,b)
s=open('index.html',encoding='utf-8').read()
s=rep(s,"function pairClip(W,H,R,F,cx=W/2,cy=H/2){ hw=R*Math.sqrt(3)/2,","function pairClip(W,H,R,F,cx=W/2,cy=H/2){ const hw=R*Math.sqrt(3)/2,")
s=rep(s,"const WAR_T={in:2300, dive:2000, open:1300, close:1100, out:1900, hold:700};",
        "const WAR_T={in:4300, rest:160, open:1300, close:1100, out:2900, hold:700};")
i=s.index("// the camera for a fight: the map's view stays put;"); j=s.index("// the two hexes glow while the board is zoomed in on them")
s=s[:i]+r"""// the camera for a fight: the map's view stays put; the drawn map is turned and scaled (CSS) so the two hexes' border
// stands upright in the middle of the arena's grass, the attacker on its army's side. Also works out how much bigger the arena
// is drawn while it fades in (Z), so its grass field lines up with the two hexes (their outer edges on the field's sides).
function warCam(f){
  const m=$('#map'), ov=$('#arenaOv'); if(!m||!ov||!m.clientWidth) return null;
  const v=_vb||vbFor(null), Wm=m.clientWidth, Hm=m.clientHeight, k=Math.min(Wm/v[2],Hm/v[3]), ox=(Wm-v[2]*k)/2-v[0]*k, oy=(Hm-v[3]*k)/2-v[1]*k;
  const tA=fightTeam(f), L=tA===0?f.from:f.to, Rh=tA===0?f.to:f.from, [lx,ly]=hexCenter(L), [rx,ry]=hexCenter(Rh);
  const ang=-Math.atan2(ry-ly,rx-lx), q=[k*(lx+rx)/2+ox, k*(ly+ry)/2+oy];   // the border's middle, in the map's pixels
  const wasHid=ov.hidden; if(wasHid){ ov.style.visibility='hidden'; ov.hidden=false; }   // (measured while laid out)
  const mr=m.getBoundingClientRect(), o=ov.getBoundingClientRect(), W=ov.clientWidth, H=ov.clientHeight, A=H?arenaField():null;
  if(wasHid){ ov.hidden=true; ov.style.visibility=''; } if(!H) return null;
  const F=A||{x:0,y:0,w:W,h:H}, fx=F.x+F.w/2, fy=F.y+F.h/2, Rs=H/2, Z=A?Math.max(1,2*Math.sqrt(3)*Rs/F.w,2*Rs/F.h):1;
  const full={x:o.left-mr.left+fx, y:o.top-mr.top+fy, a:ang, s:Rs/HR/k};
  return {q, W, H, Rs, Z, fc:[fx,fy], oc:[o.left-mr.left, o.top-mr.top], id:{x:q[0],y:q[1],a:0,s:1}, full, settle:{...full,s:full.s/Z}};
}
// the arena's grass field, in the battle overlay's pixels (null if it can't be measured, or the battle is turned sideways)
function arenaField(){ try{ const fr=$('#arenaFr'), d=fr&&fr.contentDocument, a=d&&d.querySelector('.arena'); if(!a) return null;
  const r=a.getBoundingClientRect(); if(r.width<80||r.height<50||r.height>r.width) return null;
  return {x:r.left+fr.offsetLeft, y:r.top+fr.offsetTop, w:r.width, h:r.height}; }catch(e){ return null; } }
// a camera view: the border's middle at (x, y) in the map element's pixels, turned by a, scaled by s
const camAt=(A,B,u)=>({x:A.x+(B.x-A.x)*u, y:A.y+(B.y-A.y)*u, a:A.a+(B.a-A.a)*u, s:Math.exp(Math.log(A.s)+(Math.log(B.s)-Math.log(A.s))*u)});   // zoom even in log terms
function camCss(st){ const q=WAR.q, cs=Math.cos(st.a), sn=Math.sin(st.a), rx=cs*q[0]-sn*q[1], ry=sn*q[0]+cs*q[1];
  return `translate(${(st.x-st.s*rx).toFixed(2)}px,${(st.y-st.s*ry).toFixed(2)}px) rotate(${(st.a*180/Math.PI).toFixed(3)}deg) scale(${st.s.toFixed(5)})`; }
// the arena overlay for a camera view: its grass field's middle on the border's middle, at the matching size (Z at full zoom)
function ovCss(st){ const W=WAR; return `translate(${(st.x-W.oc[0]-W.fc[0]).toFixed(2)}px,${(st.y-W.oc[1]-W.fc[1]).toFixed(2)}px) scale(${(W.Z*st.s/W.full.s).toFixed(5)})`; }
const WAR_N=72;   // keyframes along a camera path
// the camera's path from view A to view B as keyframes, for the board and (with ov) for the arena overlay
function camKeys(A,B,ov){ const K=[]; for(let i=0;i<=WAR_N;i++){ const u=i/WAR_N, st=camAt(A,B,u), k=ov?{transform:ovCss(st)}:{transform:camCss(st)}; if(ov) Object.assign(k,ov(u)); K.push(k); } return K; }
// runs keyframes on an element in the browser's animator; resolves when done, leaving the last frame in place
function warRun(el,K,D,ease){ const an=el.animate(K,{duration:D,easing:ease,fill:'forwards'}); (WAR&&WAR.anims||[]).push(an);
  return {an, done:an.finished.then(()=>{ try{ an.commitStyles(); }catch(e){} an.cancel(); },()=>{})}; }
const WAR_EASE_IN='cubic-bezier(.5,0,.25,1)', WAR_EASE_OPEN='cubic-bezier(.45,0,.3,1)', WAR_EASE_OUT='cubic-bezier(.6,0,.35,1)';
async function warZoomIn(f){ if(!f||f.from==null||f.to==null||!S||!S.tiles[f.from]||reducedMotion()) return;
  const m=$('#map'); WAR=warCam(f); if(!WAR) return;   // (set at once: the arena is prepared against it while the panels move)
  const W0=WAR; W0.anims=[]; let go; W0.started=new Promise(r=>go=r);
  await warUiAway(); if(WAR!==W0){ go(); return; }
  try{ placeBubbles(false); }catch(e){} cancelAnimationFrame(_vbAnim);
  $('#app').classList.add('warzoom'); WAR_HEX=[f.from,f.to]; try{ renderWarMarks(); }catch(e){}
  m.style.overflow='visible'; m.style.transformOrigin='0 0'; m.style.transition='none'; m.style.transform=camCss(WAR.id); m.getBoundingClientRect();
  // one continuous move from the whole board to the two hexes, turning on the way
  const run=warRun(m,camKeys(WAR.id,WAR.full),WAR_T.in,WAR_EASE_IN); W0.cam=run.an; go(); await run.done; }
async function warOpen(f){
  const W0=WAR; if(!W0) return; await W0.started;
  const ov=$('#arenaOv'), m=$('#map');
  if(WAR!==W0||!ov.classList.contains('arprep')) return;
  const {W,H,Rs,Z}=W0, [fx,fy]=W0.fc;
  ov.style.transition='none'; ov.style.transformOrigin=`${fx}px ${fy}px`; ov.style.clipPath=pairClip(W,H,Rs/Z,1,fx,fy); ov.style.opacity='0';
  // the arena rides the same path as the camera, fading in as it nears the two hexes
  const fade=W0.cam&&W0.cam.playState!=='finished';
  const run=warRun(ov,camKeys(W0.id,W0.full,u=>({opacity:fade?sstep(.55,.92,u):1})),WAR_T.in,WAR_EASE_IN);
  if(fade){ try{ await W0.cam.ready; run.an.startTime=W0.cam.startTime; }catch(e){} }   // frame for frame with the board
  else run.an.currentTime=WAR_T.in-450;   // the camera got there first (the arena was slow to load): a short fade
  W0.open=true;
  await Promise.all([WAR_Z, run.done]); if(WAR!==W0) return;
  await new Promise(r=>setTimeout(r,WAR_T.rest));
  // the hexes' outline opens out to the whole battle screen while the view eases back to the arena's own size
  const cl=[pairClip(W,H,Rs/Z,1,fx,fy),pairClip(W,H,Rs,3.2,fx,fy)];
  const a=warRun(ov,camKeys(W0.full,W0.settle,()=>({})),WAR_T.open,WAR_EASE_OPEN);
  const c=warRun(ov,[{clipPath:cl[0]},{clipPath:cl[1]}],WAR_T.open,WAR_EASE_OPEN);
  const b=warRun(m,camKeys(W0.full,W0.settle),WAR_T.open,WAR_EASE_OPEN);
  await Promise.all([a.done,b.done,c.done]); if(WAR!==W0) return;
  ov.style.clipPath=''; ov.style.transform=''; ov.style.opacity=''; ov.style.transformOrigin=''; ov.classList.remove('arprep');
}
function warReset(){ const W0=WAR; if(W0&&W0.anims) for(const an of W0.anims){ try{ an.cancel(); }catch(e){} }
  warUiBack(); const m=$('#map'); if(m){ m.style.transition='none'; m.style.transform=''; m.style.overflow=''; m.style.willChange=''; m.style.transformOrigin=''; }
  $('#app').classList.remove('warzoom'); WAR_HEX=null; try{ renderWarMarks(); }catch(e){} WAR=null; _zoomHex=null; _zoomMode=null; }
async function warClose(f){
  const ov=$('#arenaOv'), m=$('#map'), W0=WAR;
  if(!W0||!W0.open||reducedMotion()){ showArena(false); warReset(); return; }
  W0.open=false;
  const {W,H,Rs,Z}=W0, [fx,fy]=W0.fc, cl=[pairClip(W,H,Rs,3.2,fx,fy),pairClip(W,H,Rs/Z,1,fx,fy)];
  // the battle screen closes to the two hexes' outline while the view leans back in to where the grass lines up
  ov.style.transition='none'; ov.style.transformOrigin=`${fx}px ${fy}px`; ov.style.opacity='1'; ov.style.clipPath=cl[0]; ov.style.transform=ovCss(W0.settle);
  const a=warRun(ov,camKeys(W0.settle,W0.full,()=>({})),WAR_T.close,WAR_EASE_OPEN), c=warRun(ov,[{clipPath:cl[0]},{clipPath:cl[1]}],WAR_T.close,WAR_EASE_OPEN);
  const b=warRun(m,camKeys(W0.settle,W0.full),WAR_T.close,WAR_EASE_OPEN);
  await Promise.all([a.done,b.done,c.done]); if(WAR!==W0) return;
  await new Promise(r=>setTimeout(r,WAR_T.rest));
  // then the arena fades back into the two hexes as the board turns back and eases out to its normal view
  $('#app').classList.remove('warzoom'); WAR_HEX=null; try{ renderWarMarks(); }catch(e){}
  const d=warRun(ov,camKeys(W0.full,W0.id,u=>({opacity:1-sstep(0,.3,u)})),WAR_T.out,WAR_EASE_OUT), e=warRun(m,camKeys(W0.full,W0.id),WAR_T.out,WAR_EASE_OUT);
  await Promise.all([d.done,e.done]);
  ov.hidden=true; ov.style.transition=''; ov.style.clipPath=''; ov.style.transform=''; ov.style.opacity=''; ov.style.transformOrigin=''; ov.classList.remove('arprep');
  warReset();
}
// a battle that ends some other way (left, or the arena didn't load): the board eases straight back
async function warZoomOut(){ const W0=WAR; if(!W0) return; const m=$('#map');
  for(const an of m.getAnimations()){ try{ an.commitStyles(); }catch(e){} an.cancel(); }
  m.style.transition='transform .7s cubic-bezier(.62,0,.32,1)'; m.style.transform=camCss(W0.id); await new Promise(r=>setTimeout(r,720));
  if(WAR===W0) warReset(); }
"""+s[j:]
open('index.html','w',encoding='utf-8').write(s); print('ok')
s=open('index.html',encoding='utf-8').read()
s=rep(s,"const WAR_EASE1='cubic-bezier(.45,0,.75,.6)', WAR_EASE2='cubic-bezier(.25,.4,.35,1)';   // the in-zoom ends moving; the dive starts at that speed\n","")
open('index.html','w',encoding='utf-8').write(s)
