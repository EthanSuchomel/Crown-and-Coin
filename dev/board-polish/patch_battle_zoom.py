# Battles zoom in on the two hexes going to war and the arena fades in over them, then fades out and the board zooms back
# (Ethan, 2026-12-20: "instead of it cutting to another screen could it zoom in on the tiles that are going to war and
# transition into the battle screen"). Run from the repo root.
s = open('index.html', encoding='utf-8').read()
def rep(a, b):
    global s
    assert s.count(a) == 1, (a[:70], s.count(a)); s = s.replace(a, b)
rep("function showArena(on){ $('#arenaOv').hidden=!on; $('#arenaLoad').hidden=!on||AR.ready; }",
r"""// the arena fades in over the zoomed board, and fades out again
let _arHide=0;
function showArena(on){ const ov=$('#arenaOv'); clearTimeout(_arHide);
  if(on){ ov.classList.remove('arfade-out'); ov.hidden=false; ov.classList.add('arfade-in'); $('#arenaLoad').hidden=AR.ready; return; }
  if(ov.hidden) return; ov.classList.remove('arfade-in'); ov.classList.add('arfade-out'); $('#arenaLoad').hidden=true;
  _arHide=setTimeout(()=>{ ov.hidden=true; ov.classList.remove('arfade-out'); },reducedMotion()?0:420); }
const reducedMotion=()=>!!(window.matchMedia&&matchMedia('(prefers-reduced-motion: reduce)').matches);
// the board's view eases to v over D ms
function animVB(to,D){ return new Promise(res=>{ cancelAnimationFrame(_vbAnim); const from=_vb||vbFor(null);
  if(reducedMotion()||!$('#map')){ setVB(to); res(); return; }
  const t0=performance.now(), step=now=>{ const k=Math.min(1,(now-t0)/D), e=k<.5?4*k*k*k:1-Math.pow(-2*k+2,3)/2;
    setVB(from.map((a,i)=>a+(to[i]-a)*e)); if(k<1) _vbAnim=requestAnimationFrame(step); else res(); };
  _vbAnim=requestAnimationFrame(step); }); }
// the view of the two hexes going to war, with a little of the land round them
function warView(f){ const [ax,ay]=hexCenter(f.from), [bx,by]=hexCenter(f.to), bd=$('.board'), W=bd&&bd.offsetWidth||400, H=bd&&bd.offsetHeight||300;
  let w=Math.abs(ax-bx)+HR*3.4, h=Math.abs(ay-by)+HR*3.4; if(w/h<W/H) w=h*W/H; else h=w*H/W;
  return toFull([(ax+bx)/2-w/2,(ay+by)/2-h/2,w,h]); }
async function warZoomIn(f){ if(!f||f.from==null||f.to==null||!S||!S.tiles[f.from]) return;
  try{ placeBubbles(false); }catch(e){} $('#app').classList.add('warzoom'); WAR_HEX=[f.from,f.to]; try{ renderWarMarks(); }catch(e){}
  await animVB(warView(f),950); await new Promise(r=>setTimeout(r,reducedMotion()?0:180)); }
async function warZoomOut(){ if(!$('#app').classList.contains('warzoom')) return; $('#app').classList.remove('warzoom'); WAR_HEX=null; try{ renderWarMarks(); }catch(e){}
  _zoomHex=null; _zoomMode=null; await animVB(vbFor(null),700); }
// the two hexes glow while the board is zoomed in on them
let WAR_HEX=null;
function renderWarMarks(){ const m=$('#map'); if(!m) return; let g=m.querySelector('#warmarks'); if(!g){ g=document.createElementNS('http://www.w3.org/2000/svg','g'); g.id='warmarks'; g.setAttribute('class','ico'); m.appendChild(g); }
  g.innerHTML=WAR_HEX?WAR_HEX.map((id,j)=>{ const [cx,cy]=hexCenter(id); return `<polygon class="warhex ${j?'def':'att'}" points="${hexPts(cx,cy,HR-.6)}"/>`; }).join(''):''; }""")
rep("""function playFight(f,role,hooks){
  hooks=hooks||{};
  showArena(true);
  return arenaReady().then(ok=>new Promise(res=>{""",
"""function playFight(f,role,hooks){
  hooks=hooks||{};
  return warZoomIn(f).then(()=>playFight0(f,role,hooks)).then(r=>{ warZoomOut(); return r; });
}
function playFight0(f,role,hooks){
  showArena(true);
  return arenaReady().then(ok=>new Promise(res=>{""")
css = """
/* battle zoom (2026-12-20): the board zooms in on the two hexes, the rest darkens, the arena fades in over them */
#app.warzoom .mapwrap::after{content:"";position:absolute;inset:0;pointer-events:none;z-index:4;background:radial-gradient(ellipse 46% 52% at 50% 50%,rgba(0,0,0,0) 55%,rgba(0,0,0,.55));animation:warVig .9s ease-out both}
@keyframes warVig{from{opacity:0}to{opacity:1}}
#warmarks .warhex{fill:none;stroke-width:1.6;stroke-linejoin:round;animation:warPulse .9s ease-in-out infinite alternate}
#warmarks .warhex.att{stroke:#ffd36b}#warmarks .warhex.def{stroke:#ff5a48}
@keyframes warPulse{from{stroke-opacity:.45}to{stroke-opacity:1}}
.arena-ov.arfade-in{animation:arIn .55s cubic-bezier(.2,.7,.2,1) both}
.arena-ov.arfade-out{animation:arOut .42s ease-in both}
@keyframes arIn{from{opacity:0;transform:scale(1.18);filter:blur(6px)}to{opacity:1;transform:none;filter:none}}
@keyframes arOut{from{opacity:1}to{opacity:0;transform:scale(.96)}}
@media (prefers-reduced-motion: reduce){.arena-ov.arfade-in,.arena-ov.arfade-out,#warmarks .warhex,#app.warzoom .mapwrap::after{animation:none}}
"""
h = s.index('</head>'); st = s.rindex('</style>', 0, h); s = s[:st] + css + s[st:]
open('index.html', 'w', encoding='utf-8').write(s); print('ok')
