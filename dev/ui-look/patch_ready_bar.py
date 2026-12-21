# The attack notice becomes one gold Ready button in a battle bar along the bottom (Ethan, 2026-12-20:
# "make the attack notice a simple ready button ... make it appear in the same style" as direction A).
import re,sys
p='index.html'; s=open(p).read()
def rep(a,b,n=1):
    global s
    c=s.count(a)
    if c!=n: sys.exit(f'expected {n} of {a[:70]!r}, found {c}')
    s=s.replace(a,b)

# ---------- styles ----------
css=r'''#fightWait:empty{display:none}
/* ===== the battle bar: the attack notice as one Ready button, in the "Warlord's table" look (Ethan, 2026-12-20) ===== */
.btlbar-shield{position:absolute;inset:0;z-index:8;background:linear-gradient(to top,rgba(4,7,10,.62),rgba(4,7,10,0) 42%);animation:fbFade .35s ease-out both}
.btlbar-shield.out{animation:fbGone .6s ease-in both}
.btlbar{position:absolute;z-index:9;bottom:.9em;left:calc(var(--fbl,0px) + var(--fbw,100%)/2);translate:-50% 0;width:min(calc(var(--fbw,100%) - 1.4em),60em);box-sizing:border-box;
  padding:.8em 1em;border-radius:14px;background:linear-gradient(180deg,rgba(44,34,24,.97),rgba(22,17,11,.97));border:1px solid #6b5228;
  box-shadow:0 0 0 2px #060907,0 14px 30px rgba(0,0,0,.6);color:#ece4cf;font-family:var(--font-display);container-type:inline-size;animation:fbUp .45s cubic-bezier(.2,.7,.3,1) both}
.btlbar.out{animation:fbOut .6s cubic-bezier(.55,0,.8,.35) both;pointer-events:none}
@keyframes fbUp{from{translate:-50% 2.5em;opacity:0}to{translate:-50% 0;opacity:1}}
@keyframes fbFade{from{opacity:0}to{opacity:1}}
@keyframes fbGone{from{opacity:1}to{opacity:0}}
@keyframes fbOut{from{translate:-50% 0;opacity:1}to{translate:-50% calc(100% + 2em);opacity:0}}
@keyframes fbOutUp{from{translate:-50% 0;opacity:1}to{translate:-50% calc(-100% - 2em);opacity:0}}
/* when the battle is near the bottom of the board, the bar sits at the top instead, so it never hides the two hexes */
.btlbar.top{bottom:auto;top:.9em;animation-name:fbDown}
.btlbar.top.out{animation-name:fbOutUp}
.btlbar-shield.top{background:linear-gradient(to bottom,rgba(4,7,10,.62),rgba(4,7,10,0) 42%)}
@keyframes fbDown{from{translate:-50% -2.5em;opacity:0}to{translate:-50% 0;opacity:1}}
.fb-main{display:grid;grid-template-columns:minmax(7em,10em) minmax(0,1fr) 8.5em;grid-template-areas:"t a g";align-items:center;gap:1em}
.fb-title{grid-area:t;display:flex;flex-direction:column;gap:.1em;min-width:0}
.fb-title small{font-size:.75em;letter-spacing:.18em;text-transform:uppercase;color:var(--gold)}
.btlbar.under .fb-title small{color:#ff8a7f}
.fb-title b{font-family:var(--cz);font-weight:700;font-size:1.25em;line-height:1.1}
.fb-title span{font-size:.82em;color:#b9b39c;line-height:1.2}
.fb-armies{grid-area:a;display:flex;align-items:center;justify-content:center;gap:.6em;min-width:0}
.fb-side{display:flex;gap:.35em;flex-wrap:wrap;justify-content:center;min-width:0}
.fb-vs{font-family:var(--cz);font-weight:900;font-size:1.3em;color:var(--gold);flex:none}
.fb-u{display:flex;flex-direction:column;align-items:center;gap:.1em;min-width:4.6em;box-sizing:border-box;padding:.35em .3em;border-radius:10px}
.fb-u img{height:2.7em;width:4.2em;object-fit:contain}
.fb-side.foe img{scale:-1 1}   /* the two armies face each other */
.fb-n{font-size:.74em;line-height:1.1;text-align:center;white-space:nowrap}
.fb-u b{font-weight:700;font-size:1.1em;line-height:1}
.btlbar.many .fb-u{min-width:3.7em;padding:.3em .15em}.btlbar.many .fb-u img{height:2.2em;width:3.4em}.btlbar.many .fb-n{display:none}
.fb-none{font-size:.85em;color:#b9b39c;padding:0 .4em}
.fb-go{grid-area:g;display:flex;flex-direction:column;align-items:stretch;gap:.35em}
.btlbar .fb-ready{min-height:2.5em;padding:0 .6em;border-radius:10px;border:2px solid #060907;background:var(--gold);color:#2a1d05;font-family:var(--cz);font-weight:900;font-size:1.35em;
  letter-spacing:.12em;box-shadow:inset 0 -4px 0 #c9952f,inset 0 2px 0 rgba(255,255,255,.35),0 0 22px rgba(239,193,90,.35)}
.btlbar .fb-ready:hover:not(:disabled){background:#f6cd6c}
.btlbar .fb-ready:disabled{opacity:1;cursor:default;background:#d9b04f;box-shadow:inset 0 -4px 0 #b8892c}
.btlbar .fb-ready:focus-visible{outline:2px solid rgba(236,228,207,.75);outline-offset:3px}
.btlbar .fb-off{min-height:2.2em;padding:0 .6em;border-radius:8px;background:transparent;border:1px solid #5c4524;box-shadow:none;color:#b9b39c;font-size:.85em}
.btlbar .fb-off:hover:not(:disabled){background:rgba(255,255,255,.05)}
.fb-foot{display:flex;flex-direction:column;gap:.25em;font-size:.85em;color:#c8c2ad;line-height:1.3}
.fb-foot p{margin:0}.fb-foot p:empty{display:none}.fb-foot:has(p:not(:empty)){margin-top:.6em}
.btlbar .fight-now{min-height:2em;padding:0 .9em;margin:.4em 0 .2em;border-radius:8px;border:2px solid #060907;background:var(--gold);color:#2a1d05;box-shadow:inset 0 -3px 0 #c9952f}
@container (max-width:38em){
  .fb-main{grid-template-columns:minmax(0,1fr) auto;grid-template-areas:"t g" "a a";gap:.55em .8em}
  .btlbar .fb-ready{min-height:2.1em;font-size:1.15em;padding:0 1.1em}
  .fb-u{min-width:4.3em}.fb-u img{height:2.2em;width:3.9em}
}
#stage.btlbar-on #stats{opacity:0;transition:opacity .3s}   /* the bar takes the bottom of the board while it shows */
.ffoc.in{animation:fbFade .35s ease-out both}'''
rep('#fightWait:empty{display:none}',css)

# ---------- the map: the two hexes in the battle stand out ----------
rep("""  own+=borderSvg(bord);
  $('#cells').innerHTML=h;""","""  own+=borderSvg(bord);
  { const ff=fightFocusSvg(); if(ff) $('#dim').innerHTML+=ff; }
  $('#stage').classList.toggle('btlbar-on',!!(S.fight&&FIGHT_UI&&FIGHT_UI.id===S.fight.id&&FIGHT_UI.stage!=='battle'));
  $('#cells').innerHTML=h;""")

# ---------- the notice itself ----------
old_start=s.index('let FIGHT_UI=null;')
old_end=s.index('function fightWaiting(text)')
new=r'''let FIGHT_UI=null;   // the notice or battle on screen: {id, stage:'notice'|'wait'|'battle'}
// the two hexes in the battle stand out on the board while the bar shows: the rest dims, gold ring on your side, red on theirs
const FB_SWORDS='M14.5 17.5 3 6V3h3l11.5 11.5M13 19l6-6M16 16l4 4M19 21l2-2M9.5 17.5 21 6V3h-3L6.5 14.5M11 19l-6-6M8 16l-4 4M5 21l-2-2';
function fightFocusSvg(){
  const f=S&&S.fight; if(!f||!FIGHT_UI||FIGHT_UI.id!==f.id||FIGHT_UI.stage==='battle') return '';
  const mine=f.def===0?f.to:f.from, other=mine===f.from?f.to:f.from;
  const [ax,ay]=hexCenter(mine), [bx,by]=hexCenter(other), hole=(x,y)=>'M'+hexPts(x,y,HR).replace(/ /g,'L')+'Z';
  const ring=(x,y,c)=>`<polygon points="${hexPts(x,y,HR-1.4)}" fill="none" stroke="#060907" stroke-width="4" stroke-linejoin="round"/><polygon points="${hexPts(x,y,HR-1.4)}" fill="none" stroke="${c}" stroke-width="2.2" stroke-linejoin="round"/>`;
  const mx=((ax+bx)/2).toFixed(2), my=((ay+by)/2).toFixed(2), first=!FIGHT_UI.drawn; FIGHT_UI.drawn=true;
  return `<g class="ffoc${first?' in':''}" style="pointer-events:none"><path d="M-400,-400H700V700H-400Z ${hole(ax,ay)} ${hole(bx,by)}" fill="#060907" fill-opacity=".38" fill-rule="evenodd"/>${ring(ax,ay,'#efc15a')}${ring(bx,by,'#e45a4f')}`
    +`<g transform="translate(${mx} ${my})"><circle r="5.4" fill="#17110b" stroke="#060907" stroke-width="1.8"/><circle r="5.4" fill="none" stroke="#efc15a" stroke-width=".9"/>`
    +`<path transform="scale(.3) translate(-12 -12)" d="${FB_SWORDS}" fill="none" stroke="#efc15a" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"/></g></g>`;
}
const fbRgba=(hex,a)=>{ const m=/^#?([0-9a-f]{6})$/i.exec(hex||''); if(!m) return `rgba(128,128,128,${a})`; const n=parseInt(m[1],16); return `rgba(${n>>16},${n>>8&255},${n&255},${a})`; };
// the short name the recruit buttons use (Pachy, Brawler, Knight...), or the full one
const fbName=k=>{ for(const f in UNITS) for(const g in UNITS[f]) for(const e of UNITS[f][g]) if(e[0]===k) return e[1]; return unitName(k); };
function fbUnits(a,pid,foe){
  const ks=byStrength(a||{}), col=S.players[pid]?S.players[pid].color:'#888';
  if(!ks.length) return `<div class="fb-side${foe?' foe':''}"><span class="fb-none">No defenders</span></div>`;
  return `<div class="fb-side${foe?' foe':''}">`+ks.map(k=>`<span class="fb-u" style="background:${fbRgba(col,.18)};border:1px solid ${fbRgba(col,.6)}" title="${escH(unitName(k))}"><img src="${UNIT_ART[k]}" alt=""><span class="fb-n" aria-hidden="true">${escH(fbName(k))}</span><b><span class="vh">${escH(unitName(k))} </span>×${a[k]}</b></span>`).join('')+'</div>';
}
// where the bar sits: along the bottom of the board, beside the cards
function btlbarPlace(){ const bar=$('#btlbar'), bd=document.querySelector('#app .board'); if(!bar||!bd) return;
  bar.style.setProperty('--fbl',bd.offsetLeft+'px'); bar.style.setProperty('--fbw',bd.offsetWidth+'px');
  // the two hexes must stay in view: if the bar along the bottom would cover them, it goes to the top
  const st=$('#stage').getBoundingClientRect(), em=parseFloat(getComputedStyle(bar).fontSize)||16, top=st.bottom-.9*em-bar.offsetHeight-6;
  const low=Math.max(0,...[...document.querySelectorAll('#dim .ffoc polygon')].map(e=>e.getBoundingClientRect().bottom));
  const up=low>top; bar.classList.toggle('top',up); const sh=$('#btlbarShield'); if(sh) sh.classList.toggle('top',up); }
addEventListener('resize',()=>requestAnimationFrame(btlbarPlace));
// the bar leaves: it slides down as the battle begins (or goes at once)
function closeFightBar(now){
  const bar=$('#btlbar'), sh=$('#btlbarShield'), ff=document.querySelector('#dim .ffoc');
  if(ff){ ff.classList.remove('in'); ff.style.transition='opacity .5s ease'; ff.style.opacity='0'; }
  [bar,sh].forEach(e=>{ if(!e) return; e.removeAttribute('id'); e.querySelectorAll('[id]').forEach(x=>x.removeAttribute('id'));
    if(now){ e.remove(); return; } e.classList.add('out'); e.addEventListener('animationend',ev=>{ if(ev.target===e) e.remove(); }); setTimeout(()=>e.remove(),1000); });
}
// the attack notice: a bar with the two armies and one Ready button; nothing happens until both players press Ready
function fightNotice(f,onOk,opts){
  opts=opts||{};
  closeFightBar(true);
  FIGHT_UI={id:f.id,stage:'notice'};
  const B=S.tiles[f.to], an=S.players[f.att].name, dn=f.def>=0&&S.players[f.def]?S.players[f.def].name:'';
  const where=B.castle?(isHomeCastle(B)?'home castle':'castle'):'land';
  const at=MAP_AT[f.map]||'in the arena', title=at.charAt(0).toUpperCase()+at.slice(1);
  const label=f.att===0?'Attack':f.def===0?'Under attack!':'Battle';
  const sub=f.att===0?`You attack the ${dn}' ${where}`:f.def===0?`The ${an} attack your ${where}`:`The ${an} attack the ${dn}' ${where}`;
  const youDefend=f.def===0, L=youDefend?{a:f.def0,p:f.def}:{a:f.sel,p:f.att}, R=youDefend?{a:f.sel,p:f.att}:{a:f.def0,p:f.def};
  const kinds=byStrength(f.sel||{}).length+byStrength(f.def0||{}).length, mods=modsLine(f);
  $('#stage').insertAdjacentHTML('beforeend',`<div id="btlbarShield" class="btlbar-shield"></div>
    <div id="btlbar" class="btlbar${youDefend?' under':''}${kinds>5?' many':''}" role="alertdialog" aria-labelledby="fightH" aria-describedby="fbSub">
      <div class="fb-main">
        <div class="fb-title"><small>${label}</small><b id="fightH">${escH(title)}</b><span id="fbSub">${escH(sub)}</span></div>
        <div class="fb-armies">${fbUnits(L.a,L.p,false)}<b class="fb-vs" aria-label="against">VS</b>${fbUnits(R.a,R.p,true)}</div>
        <div class="fb-go"><button class="fb-ready" id="fightOk">Ready</button>${opts.cancel?'<button class="fb-off" id="fightNo">Call off the attack</button>':''}</div>
      </div>
      <div class="fb-foot"><p class="fb-mods">${mods.join(' · ')}</p><p id="fightWait" aria-live="polite">${opts.note||''}</p></div>
    </div>`);
  try{ renderMap(); }catch(e){}
  btlbarPlace();
  const ok=$('#fightOk'); ok.focus({preventScroll:true});
  ok.onclick=()=>{ ok.disabled=true; ok.textContent='Ready ✓'; onOk(); };
  if(opts.cancel) $('#fightNo').onclick=()=>opts.cancel();
}
'''
s=s[:old_start]+new+s[old_end:]

# ---------- the places the notice was closed ----------
rep("""  closeModal(); FIGHT_UI.stage='battle';
  let r=null;""","""  closeFightBar(); FIGHT_UI.stage='battle';
  let r=null;""")
rep("if(NF.fid&&FIGHT_UI&&FIGHT_UI.stage!=='battle'){ FIGHT_UI=null; closeModal(); }","if(NF.fid&&FIGHT_UI&&FIGHT_UI.stage!=='battle'){ FIGHT_UI=null; closeFightBar(); closeModal(); }")
rep("""  FIGHT_UI=null; closeModal(); netPresence({fight:null,ok:null}); NF.fid=null; render();""","""  FIGHT_UI=null; closeFightBar(); netPresence({fight:null,ok:null}); NF.fid=null; render();""")
rep("""  NF.started=true; closeModal(); FIGHT_UI={id:f.id,stage:'battle'};""","""  NF.started=true; closeFightBar(); closeModal(); FIGHT_UI={id:f.id,stage:'battle'};""")
rep("""  if(AR.cancel) AR.cancel(); if(AR.abort) AR.abort(); showArena(false);
  FIGHT_UI=null; closeModal(); render();""","""  if(AR.cancel) AR.cancel(); if(AR.abort) AR.abort(); showArena(false);
  FIGHT_UI=null; closeFightBar(true); closeModal(); render();""")

# ---------- words: "click OK" is now "press Ready" ----------
rep("to click OK…`","to press Ready…`",2)
rep("hasn't clicked OK yet.","hasn't pressed Ready yet.")
rep("// both clicked OK: the battle starts","// both pressed Ready: the battle starts")
open(p,'w').write(s); print('ok')
