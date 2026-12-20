# The battle transition lines up with the border between the two hexes (Ethan, 2026-12-20: "transition at the border of
# the hexes and turn the camera if it needs to line up with the borders. The borders should split the arena in half
# bottom to top"). The camera turns so the attacker's hex is on its army's side of the arena (Blue's on the left), the
# shared border standing upright in the middle of the screen; it eases in on the pair, dives until they fill the screen,
# the arena fades in inside their joint outline (its middle line on their border), and the outline opens to the screen.
# Back to the map runs it in reverse. All of it moves the drawn map with CSS transforms (no redrawing). Replaces the
# block from "// ----- the hex opening into the arena" to warZoomOut. Run from the repo root.
s = open('index.html', encoding='utf-8').read()
a = s.index("// ----- the hex opening into the arena (2026-12-20) -----")
b = s.index("// the two hexes glow while the board is zoomed in on them")
JS = r"""// ----- the battle transition: the two hexes open into the arena along their border (2026-12-20) -----
const WAR_T={in:2300, dive:2000, open:1050, close:800, out:1900};
let WAR_Z=Promise.resolve(), WAR=null;   // WAR: the camera for the battle on screen (so it can come back the same way)
const WAR_EASE1='cubic-bezier(.45,0,.75,.6)', WAR_EASE2='cubic-bezier(.25,.4,.35,1)';   // the in-zoom ends moving; the dive starts at that speed
// the arena laid out but not shown yet (it's set up behind the board while the board zooms)
function arPrep(f){ const ov=$('#arenaOv'); clearTimeout(_arHide); ov.classList.remove('arfade-in','arfade-out');
  if(reducedMotion()||!WAR){ showArena(true); return; }
  ov.hidden=false; ov.classList.add('arprep'); ov.style.opacity='0'; $('#arenaLoad').hidden=true; }
// the two hexes side by side, the shared border upright in the middle: their joint outline in the arena's own pixels
// (cx, cy its middle; R the hexes' radius), scaled by F about the middle
function pairClip(W,H,R,F){ const cx=W/2, cy=H/2, hw=R*Math.sqrt(3)/2, xl=cx-hw, xr=cx+hw;
  const P=[[xl,cy-R],[cx,cy-R/2],[xr,cy-R],[xr+hw,cy-R/2],[xr+hw,cy+R/2],[xr,cy+R],[cx,cy+R/2],[xl,cy+R],[xl-hw,cy+R/2],[xl-hw,cy-R/2]];
  return 'polygon('+P.map(([x,y])=>`${(cx+(x-cx)*F).toFixed(1)}px ${(cy+(y-cy)*F).toFixed(1)}px`).join(',')+')'; }
// the camera for a fight: the map's view stays put; the drawn map is turned and scaled (CSS) so the two hexes' border
// stands upright in the arena's middle, the attacker on its army's side
function warCam(f){
  const m=$('#map'), ov=$('#arenaOv'); if(!m||!ov||!m.clientWidth) return null;
  const v=_vb||vbFor(null), Wm=m.clientWidth, Hm=m.clientHeight, k=Math.min(Wm/v[2],Hm/v[3]), ox=(Wm-v[2]*k)/2-v[0]*k, oy=(Hm-v[3]*k)/2-v[1]*k;
  const tA=arenaTeam(f.att,f.def), L=tA===0?f.from:f.to, Rh=tA===0?f.to:f.from, [lx,ly]=hexCenter(L), [rx,ry]=hexCenter(Rh);
  const ang=-Math.atan2(ry-ly,rx-lx), q=[k*(lx+rx)/2+ox, k*(ly+ry)/2+oy];   // the border's middle, in the map's pixels
  const mr=m.getBoundingClientRect(), o=ov.getBoundingClientRect(), H=ov.clientHeight, c=[o.left+ov.clientWidth/2-mr.left, o.top+H/2-mr.top];
  const T=frac=>{ const s=frac*H/(2*HR)/k, cs=Math.cos(ang), sn=Math.sin(ang), rq=[cs*q[0]-sn*q[1], sn*q[0]+cs*q[1]];
    return {s, css:`translate(${(c[0]-s*rq[0]).toFixed(1)}px,${(c[1]-s*rq[1]).toFixed(1)}px) rotate(${(ang*180/Math.PI).toFixed(2)}deg) scale(${s.toFixed(4)})`}; };
  return {near:T(.6), full:T(1), id:'translate(0px,0px) rotate(0deg) scale(1)'};
}
const mapMove=(m,css,D,ease)=>new Promise(r=>{ m.style.transition=`transform ${D}ms ${ease}`; m.style.transform=css; setTimeout(r,D+20); });
async function warZoomIn(f){ if(!f||f.from==null||f.to==null||!S||!S.tiles[f.from]||reducedMotion()) return;
  const m=$('#map'); WAR=warCam(f); if(!WAR) return;
  try{ placeBubbles(false); }catch(e){} cancelAnimationFrame(_vbAnim);
  $('#app').classList.add('warzoom'); WAR_HEX=[f.from,f.to]; try{ renderWarMarks(); }catch(e){}
  m.style.overflow='visible'; m.style.transformOrigin='0 0'; m.style.willChange='transform'; m.style.transition='none'; m.style.transform=WAR.id; m.getBoundingClientRect();
  await mapMove(m,WAR.near.css,WAR_T.in,WAR_EASE1); }
async function warOpen(f){
  await WAR_Z;
  const ov=$('#arenaOv'), m=$('#map');
  if(!WAR||!ov.classList.contains('arprep')) return;
  const W=ov.clientWidth, H=ov.clientHeight, late=Math.round(WAR_T.dive*.78);
  ov.style.transformOrigin='50% 50%'; ov.style.transition='none'; ov.style.transform=`scale(${(WAR.near.s/WAR.full.s).toFixed(4)})`;
  ov.style.clipPath=pairClip(W,H,H/2,1); ov.style.opacity='0'; ov.getBoundingClientRect();
  ov.style.transition=`transform ${WAR_T.dive}ms ${WAR_EASE2}, opacity ${Math.round(WAR_T.dive*.7)}ms ease-in ${Math.round(WAR_T.dive*.2)}ms, clip-path ${WAR_T.open}ms cubic-bezier(.45,0,.25,1) ${late}ms`;
  ov.style.transform='scale(1)'; ov.style.opacity='1'; ov.style.clipPath=pairClip(W,H,H/2,3.2);
  WAR.open=true;
  await Promise.all([mapMove(m,WAR.full.css,WAR_T.dive,WAR_EASE2), new Promise(r=>setTimeout(r,late+WAR_T.open+30))]);
  ov.style.transition=''; ov.style.clipPath=''; ov.style.transform=''; ov.style.opacity=''; ov.classList.remove('arprep');
}
function warReset(){ const m=$('#map'); if(m){ m.style.transition='none'; m.style.transform=''; m.style.overflow=''; m.style.willChange=''; m.style.transformOrigin=''; }
  $('#app').classList.remove('warzoom'); WAR_HEX=null; try{ renderWarMarks(); }catch(e){} WAR=null; _zoomHex=null; _zoomMode=null; }
async function warClose(f){
  const ov=$('#arenaOv'), m=$('#map');
  if(!WAR||!WAR.open||reducedMotion()){ showArena(false); warReset(); return; }
  WAR.open=false;
  const W=ov.clientWidth, H=ov.clientHeight, late=Math.round(WAR_T.close*.7), ease='cubic-bezier(.55,0,.3,1)';
  // the battlefield closes to the two hexes' outline; while it closes it starts shrinking back with the board, which turns
  // back and eases out to its normal view, and fades away
  ov.style.transformOrigin='50% 50%'; ov.style.transition='none'; ov.style.clipPath=pairClip(W,H,H/2,3.2); ov.style.transform='scale(1)'; ov.getBoundingClientRect();
  ov.style.transition=`clip-path ${WAR_T.close}ms cubic-bezier(.45,0,.25,1), transform ${WAR_T.out}ms ${ease} ${late}ms, opacity ${Math.round(WAR_T.out*.45)}ms ease-out ${late+Math.round(WAR_T.out*.15)}ms`;
  ov.style.clipPath=pairClip(W,H,H/2,1); ov.style.transform=`scale(${(1/WAR.full.s).toFixed(4)})`; ov.style.opacity='0';
  await new Promise(r=>setTimeout(r,late));
  $('#app').classList.remove('warzoom'); WAR_HEX=null; try{ renderWarMarks(); }catch(e){}
  await mapMove(m,WAR.id,WAR_T.out,ease);
  ov.hidden=true; ov.style.transition=''; ov.style.clipPath=''; ov.style.transform=''; ov.style.opacity=''; ov.classList.remove('arprep');
  warReset();
}
async function warZoomOut(){ if(!WAR) return; const m=$('#map'); await mapMove(m,WAR.id,700,'cubic-bezier(.62,0,.32,1)'); warReset(); }
"""
s = s[:a] + JS + s[b:]
# the arena is laid out only once the camera knows where it's going
assert s.count("  WAR_Z=warZoomIn(f);") == 1
open('index.html', 'w', encoding='utf-8').write(s); print('ok')
