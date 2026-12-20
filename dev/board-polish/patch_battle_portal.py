# The hex opens into the arena (Ethan, 2026-12-20: "slow down the zoom in and I want it to be that the tiles transition
# into the arena ... smooth and uncut"). 1) The board eases in on the two hexes (now 1.8 s). 2) It keeps going in on the
# defending hex until the hex fills the screen, and the arena, already set up behind, grows with it inside the hex's own
# outline, fading in, so the hex's ground turns into the battlefield. 3) The hex-shaped window opens out to the whole
# screen. Going back runs it in reverse: the battlefield closes to the hex, shrinks back into its place on the board as the
# board eases out, and fades away. Run from the repo root.
s = open('index.html', encoding='utf-8').read()
def rep(a, b):
    global s
    assert s.count(a) == 1, (a[:70], s.count(a)); s = s.replace(a, b)
rep("  await animVB(warView(f),950); await new Promise(r=>setTimeout(r,reducedMotion()?0:180)); }",
    "  await animVB(warView(f),WAR_T.in); }")
rep("function playFight0(f,role,hooks){\n  showArena(true);",
    "function playFight0(f,role,hooks){\n  arPrep(f);")
rep("      else if(m.cc==='close'){ if(!AR.result) return; AR.onMsg=null; AR.abort=null; showArena(false); res(AR.result); }",
    "      else if(m.cc==='close'){ if(!AR.result) return; AR.onMsg=null; AR.abort=null; warClose(f).then(()=>res(AR.result)); }")
rep("    if(hooks.started) hooks.started();",
    "    if(hooks.started) hooks.started();\n    warOpen(f);")
JS = r"""
// ----- the hex opening into the arena (2026-12-20) -----
const WAR_T={in:1800, dive:1700, open:750, close:650, out:1500};
let WAR_OPEN=null;   // the arena opened from a hex: {f, ...} so it can close back into it
// the arena laid out but not shown yet (it's set up behind the board while the board zooms)
function arPrep(f){ const ov=$('#arenaOv'); clearTimeout(_arHide); ov.classList.remove('arfade-in','arfade-out');
  if(reducedMotion()||!f||f.to==null||!$('#map')){ showArena(true); return; }
  ov.hidden=false; ov.classList.add('arprep'); ov.style.opacity='0'; $('#arenaLoad').hidden=true; }
// where the board's hex id is on the screen now: its centre and height in pixels
function hexOnScreen(id,v){ const m=$('#map'), r=m.getBoundingClientRect(), W=m.clientWidth, H=m.clientHeight, k=Math.min(W/v[2],H/v[3]),
    ox=(W-v[2]*k)/2-v[0]*k, oy=(H-v[3]*k)/2-v[1]*k, [hx,hy]=hexCenter(id);
  return {x:r.left+ox+hx*k, y:r.top+oy+hy*k, h:2*HR*k, k}; }
const hexClip=(cx,cy,R)=>'polygon('+[0,1,2,3,4,5].map(i=>{ const a=Math.PI/3*i; return `${(cx-R*Math.sin(a)).toFixed(1)}px ${(cy-R*Math.cos(a)).toFixed(1)}px`; }).join(',')+')';
// the overlay drawn small, over the hex: its middle on the hex's middle, its height the hex's height
function ovOnHex(ov,hs){ const o=ov.getBoundingClientRect(), W=ov.clientWidth, H=ov.clientHeight, sc=hs.h/H;
  return `translate(${(hs.x-o.left-sc*W/2).toFixed(1)}px,${(hs.y-o.top-sc*H/2).toFixed(1)}px) scale(${sc.toFixed(5)})`; }
const nextFrame=()=>new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)));
async function warOpen(f){
  const ov=$('#arenaOv'), m=$('#map');
  if(!ov.classList.contains('arprep')){ return; }
  const W=ov.clientWidth, H=ov.clientHeight, id=f.to, from=_vb||vbFor(null);
  // the close-up: the defending hex as tall as the arena, in the arena's middle
  const o=ov.getBoundingClientRect(), mr=m.getBoundingClientRect(), k=H/(2*HR), [hx,hy]=hexCenter(id);
  const cxm=o.left+W/2-mr.left, cym=o.top+H/2-mr.top, to=[hx-cxm/k, hy-cym/k, m.clientWidth/k, m.clientHeight/k];
  const hs0=hexOnScreen(id,from);
  await nextFrame();   // let the arena draw its first frame behind
  ov.style.transformOrigin='0 0'; ov.style.transition='none'; ov.style.transform=ovOnHex(ov,hs0); ov.style.clipPath=hexClip(W/2,H/2,H/2); ov.style.opacity='0';
  ov.getBoundingClientRect();
  const ease='cubic-bezier(.62,0,.32,1)';
  ov.style.transition=`transform ${WAR_T.dive}ms ${ease}, opacity ${Math.round(WAR_T.dive*.7)}ms ease-in ${Math.round(WAR_T.dive*.2)}ms`;
  ov.style.transform='none'; ov.style.opacity='1';
  WAR_OPEN={f};
  await animVB(to,WAR_T.dive);
  // the hex-shaped window opens to the whole screen
  ov.style.transition=`clip-path ${WAR_T.open}ms cubic-bezier(.5,0,.3,1)`; ov.style.clipPath=hexClip(W/2,H/2,Math.hypot(W,H)*.62);
  await new Promise(r=>setTimeout(r,WAR_T.open+30));
  ov.style.transition=''; ov.style.clipPath=''; ov.style.transform=''; ov.style.opacity=''; ov.classList.remove('arprep');
}
async function warClose(f){
  const ov=$('#arenaOv');
  if(!WAR_OPEN||reducedMotion()){ WAR_OPEN=null; showArena(false); return; }
  WAR_OPEN=null;
  const W=ov.clientWidth, H=ov.clientHeight, id=f.to;
  ov.style.transition='none'; ov.style.clipPath=hexClip(W/2,H/2,Math.hypot(W,H)*.62); ov.getBoundingClientRect();
  ov.style.transition=`clip-path ${WAR_T.close}ms cubic-bezier(.5,0,.3,1)`; ov.style.clipPath=hexClip(W/2,H/2,H/2);
  await new Promise(r=>setTimeout(r,WAR_T.close+30));
  // shrink back into the hex as the board eases out to its normal view
  $('#app').classList.remove('warzoom'); WAR_HEX=null; try{ renderWarMarks(); }catch(e){}
  _zoomHex=null; _zoomMode=null; const to=vbFor(null), hs1=hexOnScreen(id,to);
  const ease='cubic-bezier(.62,0,.32,1)';
  ov.style.transformOrigin='0 0';
  ov.style.transition=`transform ${WAR_T.out}ms ${ease}, opacity ${Math.round(WAR_T.out*.55)}ms ease-out ${Math.round(WAR_T.out*.35)}ms`;
  ov.style.transform=ovOnHex(ov,hs1); ov.style.opacity='0';
  await animVB(to,WAR_T.out);
  ov.hidden=true; ov.style.transition=''; ov.style.clipPath=''; ov.style.transform=''; ov.style.opacity=''; ov.classList.remove('arprep');
}
"""
anchor = "// the view of the two hexes going to war"
rep(anchor, JS + anchor)
open('index.html', 'w', encoding='utf-8').write(s); print('ok')
