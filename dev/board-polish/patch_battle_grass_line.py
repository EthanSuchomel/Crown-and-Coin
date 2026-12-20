# Battle transition, round 6 (Ethan, 2026-12-20): "can we get it to zoom in a little more so the grass lines up on both the
# map and the arena". The arena's grass field used to sit as a smaller rectangle inside the two hexes. Now, while it fades in,
# the arena is drawn bigger so its grass field fills the two hexes exactly (their outer edges on the field's left and right
# edges, the shared border down its middle); once it has faded in, the hexes' outline opens out to the whole battle screen
# while the view eases back to the arena's own size. Coming back runs the same steps in reverse.
def rep(s,a,b,n=1):
    assert s.count(a)==n,(a[:90],s.count(a)); return s.replace(a,b)
s=open('index.html',encoding='utf-8').read()
s=rep(s,"function pairClip(W,H,R,F){ const cx=W/2, cy=H/2,","function pairClip(W,H,R,F,cx=W/2,cy=H/2){")
s=rep(s,"  return {q, near:st(.6), full:st(1), id:{x:q[0],y:q[1],a:0,s:1}};\n}",
"""  return {q, near:st(.6), full:st(1), id:{x:q[0],y:q[1],a:0,s:1}, oc:[o.left-mr.left, o.top-mr.top]};
}
// the arena's grass field, in the battle overlay's pixels (null if it can't be measured, or the battle is turned sideways)
function arenaField(){ try{ const fr=$('#arenaFr'), d=fr&&fr.contentDocument, a=d&&d.querySelector('.arena'); if(!a) return null;
  const r=a.getBoundingClientRect(); if(r.width<80||r.height<50||r.height>r.width) return null;
  return {x:r.left+fr.offsetLeft, y:r.top+fr.offsetTop, w:r.width, h:r.height}; }catch(e){ return null; } }""")
s=rep(s,"const WAR_T={in:2300, dive:2000, open:1050, close:800, out:1900,","const WAR_T={in:2300, dive:2000, open:1300, close:1100, out:1900,")
# warOpen and warClose rewritten
i=s.index("async function warOpen(f){"); j=s.index("function warReset(){")
s=s[:i]+r"""async function warOpen(f){
  await WAR_Z;
  const ov=$('#arenaOv'), m=$('#map');
  if(!WAR||!ov.classList.contains('arprep')) return;
  const W=ov.clientWidth, H=ov.clientHeight, A=arenaField(), F=A||{x:0,y:0,w:W,h:H}, fx=F.x+F.w/2, fy=F.y+F.h/2, Rs=H/2;
  // Z: how much bigger the arena is drawn while its grass field lines up with the two hexes (their outer edges on its sides)
  const Z=A?Math.max(1,2*Math.sqrt(3)*Rs/F.w,2*Rs/F.h):1, full={...WAR.full,x:WAR.oc[0]+fx,y:WAR.oc[1]+fy};
  Object.assign(WAR,{Z,fc:[fx,fy],full2:full,settle:{...full,s:full.s/Z}});
  const opEase='cubic-bezier(.45,0,.25,1)';
  ov.style.transformOrigin=`${fx}px ${fy}px`; ov.style.transition='none'; ov.style.transform=`scale(${(Z*WAR.near.s/WAR.full.s).toFixed(4)})`;
  ov.style.clipPath=pairClip(W,H,Rs/Z,1,fx,fy); ov.style.opacity='0'; ov.getBoundingClientRect();
  ov.style.transition=`transform ${WAR_T.dive}ms ${WAR_EASE2}, opacity ${Math.round(WAR_T.dive*.6)}ms ease-in ${Math.round(WAR_T.dive*.3)}ms`;
  ov.style.transform=`scale(${Z.toFixed(4)})`; ov.style.opacity='1';
  WAR.open=true;
  await Promise.all([mapMove(m,full,WAR_T.dive,WAR_EASE2), new Promise(r=>setTimeout(r,WAR_T.dive+30))]);
  if(!WAR) return;
  // the hexes' outline opens out to the whole battle screen while the view eases back to the arena's own size
  ov.style.transition=`transform ${WAR_T.open}ms ${opEase}, clip-path ${WAR_T.open}ms ${opEase}`;
  ov.style.transform='scale(1)'; ov.style.clipPath=pairClip(W,H,Rs,3.2,fx,fy);
  await Promise.all([mapMove(m,WAR.settle,WAR_T.open,opEase), new Promise(r=>setTimeout(r,WAR_T.open+30))]);
  ov.style.transition=''; ov.style.clipPath=''; ov.style.transform=''; ov.style.opacity=''; ov.style.transformOrigin=''; ov.classList.remove('arprep');
}
"""+s[j:]
i=s.index("async function warClose(f){"); j=s.index("async function warZoomOut(){")
s=s[:i]+r"""async function warClose(f){
  const ov=$('#arenaOv'), m=$('#map');
  if(!WAR||!WAR.open||reducedMotion()){ showArena(false); warReset(); return; }
  WAR.open=false;
  const W=ov.clientWidth, H=ov.clientHeight, Rs=H/2, Z=WAR.Z||1, [fx,fy]=WAR.fc||[W/2,H/2], ease='cubic-bezier(.55,0,.3,1)', inEase='cubic-bezier(.45,0,.25,1)';
  // the battle screen closes to the two hexes' outline while the view leans back in to where the grass lines up
  ov.style.transformOrigin=`${fx}px ${fy}px`; ov.style.transition='none'; ov.style.clipPath=pairClip(W,H,Rs,3.2,fx,fy); ov.style.transform='scale(1)'; ov.getBoundingClientRect();
  ov.style.transition=`clip-path ${WAR_T.close}ms ${inEase}, transform ${WAR_T.close}ms ${inEase}`;
  ov.style.clipPath=pairClip(W,H,Rs/Z,1,fx,fy); ov.style.transform=`scale(${Z.toFixed(4)})`;
  await Promise.all([mapMove(m,WAR.full2||WAR.full,WAR_T.close,inEase), new Promise(r=>setTimeout(r,WAR_T.close+30))]);
  // then the arena fades back into the two hexes and the board turns back and eases out to its normal view
  ov.style.transition=`transform ${WAR_T.out}ms ${ease}, opacity ${Math.round(WAR_T.out*.4)}ms ease-out`;
  ov.style.transform=`scale(${(Z/WAR.full.s).toFixed(4)})`; ov.style.opacity='0';
  $('#app').classList.remove('warzoom'); WAR_HEX=null; try{ renderWarMarks(); }catch(e){}
  await mapMove(m,WAR.id,WAR_T.out,ease);
  ov.hidden=true; ov.style.transition=''; ov.style.clipPath=''; ov.style.transform=''; ov.style.opacity=''; ov.style.transformOrigin=''; ov.classList.remove('arprep');
  warReset();
}
"""+s[j:]
open('index.html','w',encoding='utf-8').write(s); print('ok')
