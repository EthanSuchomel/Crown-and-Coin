# Battle transition, round 5 (Ethan, 2026-12-20): "Before zooming in can you have the cards and other screen buttons and such
# move away and then have it zoom in". Everything on screen but the board itself (the side panel with the cards and buttons,
# the coins box, any other controls) slides off toward its nearest screen edge and fades, then the camera starts its zoom.
# Coming back, the board zooms out first and then they slide back in. Uses the CSS 'translate' property so it never fights
# a transform a panel already has.
def rep(s,a,b,n=1):
    assert s.count(a)==n,(a[:90],s.count(a)); return s.replace(a,b)
s=open('index.html',encoding='utf-8').read()
s=rep(s,"let WAR_GATE=Promise.resolve();","""let WAR_GATE=Promise.resolve();
const WAR_UI_T={out:600, back:650};
let WAR_UI=null;   // the panels slid away for a battle: [{el, prev opacity}]
function warUiEls(){ const app=$('#app'); if(!app) return [];
  const board=app.querySelector('.board'), els=[...app.children].filter(e=>e!==board);
  if(board) els.push(...[...board.children].filter(e=>!e.classList.contains('mapwrap')));
  return els.filter(e=>e.id!=='arenaOv'&&!e.hidden&&getComputedStyle(e).display!=='none'&&e.getBoundingClientRect().width>0); }
function warUiAway(){
  if(WAR_UI) return Promise.resolve(); const W=innerWidth, H=innerHeight;
  WAR_UI=warUiEls().map(el=>{ const r=el.getBoundingClientRect(), d=[r.right, W-r.left, r.bottom, H-r.top], k=d.indexOf(Math.min(...d)), gap=24;   // the shortest way off the screen
    const mv=[`${-(r.right+gap)}px 0px`, `${W-r.left+gap}px 0px`, `0px ${-(r.bottom+gap)}px`, `0px ${H-r.top+gap}px`][k];
    const it={el, op:el.style.opacity, tr:el.style.transition, pe:el.style.pointerEvents};
    el.style.transition=`translate ${WAR_UI_T.out}ms cubic-bezier(.55,0,.8,.35), opacity ${WAR_UI_T.out}ms ease-in`;
    el.style.translate=mv; el.style.opacity='0'; el.style.pointerEvents='none'; return it; });
  return new Promise(r=>setTimeout(r,WAR_UI.length?WAR_UI_T.out:0)); }
function warUiBack(){
  const L=WAR_UI; WAR_UI=null; if(!L) return;
  for(const it of L){ const el=it.el; el.style.transition=`translate ${WAR_UI_T.back}ms cubic-bezier(.2,.65,.3,1), opacity ${WAR_UI_T.back}ms ease-out`; el.style.translate=''; el.style.opacity=it.op; }
  setTimeout(()=>{ for(const it of L){ if(WAR_UI&&WAR_UI.some(x=>x.el===it.el)) continue; it.el.style.transition=it.tr; it.el.style.pointerEvents=it.pe; } }, WAR_UI_T.back+40); }""")
# zoom in: the panels go first
s=rep(s,"async function warZoomIn(f){ if(!f||f.from==null||f.to==null||!S||!S.tiles[f.from]||reducedMotion()) return;",
        "async function warZoomIn(f){ if(!f||f.from==null||f.to==null||!S||!S.tiles[f.from]||reducedMotion()) return;\n  await warUiAway();")
# back: they return once the board is back to normal (warReset runs at the end of every path)
s=rep(s,"function warReset(){ cancelAnimationFrame(_camRaf); CAM=null;","function warReset(){ cancelAnimationFrame(_camRaf); CAM=null; warUiBack();")
open('index.html','w',encoding='utf-8').write(s); print('ok')
s=open('index.html',encoding='utf-8').read()
s=rep(s,"  await warUiAway();\n  const m=$('#map'); WAR=warCam(f); if(!WAR) return;","  const m=$('#map'); WAR=warCam(f); if(!WAR) return;   // (set at once: the arena is prepared against it while the panels move)\n  const W0=WAR; await warUiAway(); if(WAR!==W0) return;")
open('index.html','w',encoding='utf-8').write(s)
