# Direction A, "Warlord's table", built into the game (pass 1, Ethan 2026-12-20: "A looks so clean I love it!"):
# the slim top bar, the painted icons, the rival and buttons top right, the hand of cards along the bottom, and the
# card / opponent / unit panels as one bar along the bottom. Only when the game is landscape-shaped (not the narrow 'tall' strip).
import json,sys
p='index.html'; s=open(p).read()
IC=json.load(open('/tmp/ui_ic.json'))
def rep(a,b,n=1):
    global s
    c=s.count(a)
    if c!=n: sys.exit(f'expected {n} of {a[:80]!r}, found {c}')
    s=s.replace(a,b)

# ---------- 1. the painted icons (Ethan's OpenArt sheet) ----------
rep("""(function(){
  let css='';
  for(const k in ART.icons) css+=`.px-${k}{background-image:url(${ART.icons[k]})}`;""",
"""// the painted icon set for the new look (Ethan's pick, 2026-12-20; repo dev/ui-look/icons): resources and the six actions
const UI_IC="""+json.dumps(IC)+""";
(function(){
  let css='';
  for(const k in ART.icons) css+=`.px-${k}{background-image:url(${ART.icons[k]})}`;
  const pxOf={gold:'coin',materials:'mat',magic:'magic',harvest:'harvest',recruit:'recruit',build:'build',move:'move',fortify:'fortify',advance:'advance'};
  for(const k in pxOf) css+=`.px.px-${pxOf[k]}{background-image:url(${UI_IC[k]});image-rendering:auto}`;
  css+=`.ic-castle{background-image:url(${UI_IC.castle})}`;""")

# ---------- 2. the top bar's place in the page ----------
rep("""  <section class="stats" id="stats" aria-label="Your empire"></section>
</div>""","""  <section class="stats" id="stats" aria-label="Your empire"></section>
  <header class="topbar" id="topbar" aria-label="Your empire"></header>
</div>""")

# ---------- 3. the layout: top bar, board, hand ----------
rep("""function fitStage(){
  const vx=_vis?_vis.x:0, vy=_vis?_vis.y:0;""","""const LOOK_A_ON=true;   // the new look (direction A); false brings back the cards column on the right
const lookA=()=>{ const st=document.getElementById('stage'); return !!st&&st.classList.contains('lookA'); };
function fitStage(){
  const vx=_vis?_vis.x:0, vy=_vis?_vis.y:0;""")
rep("""  const tall=!rot&&sh>sw*1.6;
  st.classList.toggle('tall',tall); st.classList.toggle('wide',tall&&sw>=640);""","""  const tall=!rot&&sh>sw*1.6;
  st.classList.toggle('tall',tall); st.classList.toggle('wide',tall&&sw>=640);
  // the new look: the buttons sit top right on their own; in the narrow strip they go back above the cards
  { const A=LOOK_A_ON&&!tall&&sh>=520, hd=$('#sidehead'), sd=$('#app .side'); st.classList.toggle('lookA',A);
    if(hd&&sd){ if(A&&hd.parentElement!==$('#app')) $('#app').insertBefore(hd,sd); else if(!A&&hd.parentElement!==sd) sd.insertBefore(hd,sd.firstChild); }
    if(A&&(SOLO_T||st.classList.contains('solo'))){ cancelAnimationFrame(_soloAnim); _soloRun=false; SOLO_T=0; st.classList.remove('solo','headroom'); st.dataset.soloGoal='0'; } }""")
rep("""  } else {
    // the map column is 66% of the width; the board is as large as fits in it, and no taller than the screen allows""","""  } else if(lookA()){
    // the new look: the board fills the width, between the top bar and the hand of cards along the bottom
    const full=sw-padL-padR, tb=$('#topbar'), topR=((tb&&tb.offsetHeight)||3.3*fs)+.55*fs, dockR=11.4*fs;
    [mw,mh]=fit(full, Math.max(sh*.38, sh-padT-padB-topR-dockR));
    st.style.setProperty('--topR',topR.toFixed(1)+'px'); st.style.setProperty('--dockR',dockR.toFixed(1)+'px');
    const ap2=$('#app').style; ap2.gridTemplateColumns=''; ap2.columnGap='';
  } else {
    // the map column is 66% of the width; the board is as large as fits in it, and no taller than the screen allows""")

# not your turn: in the new look the board stays put (the bar along the bottom shows their card)
rep("""  st.classList.toggle('narrow',!rot&&!tall&&(sw-1.6*14)*(1-MAP_SHARE)<300);""","""  st.classList.toggle('narrow',!rot&&!tall&&!lookA()&&(sw-1.6*14)*(1-MAP_SHARE)<300);   // (the new look has no cards column)
  if(lookA()) st.classList.remove('wide');""")
rep("""function setSolo(){
  const st=$('#stage'), on=!!(S&&!S.over&&S.current!==0&&!ui.info), goal=on?1:0;""","""function setSolo(){
  if(lookA()){ const st=$('#stage'); if(SOLO_T||st.classList.contains('solo')){ cancelAnimationFrame(_soloAnim); _soloRun=false; SOLO_T=0; st.classList.remove('solo','headroom'); fitStage(); } st.dataset.soloGoal='0'; return; }
  const st=$('#stage'), on=!!(S&&!S.over&&S.current!==0&&!ui.info), goal=on?1:0;""")
# the old numbers box isn't used in the new look
rep("""function placeStats(){
  const box=$('#stats'), app=$('#app'), wrap=$('.board .mapwrap'), side=$('#app .side');""","""function placeStats(){
  if(lookA()){ if(STATS_PAD.r||STATS_PAD.b){ STATS_PAD.key=''; padTo(0,0); } return; }
  const box=$('#stats'), app=$('#app'), wrap=$('.board .mapwrap'), side=$('#app .side');""")

# ---------- 4. the top bar ----------
rep("""// details of the tapped hex, floating in the board's corner
function renderHexInfo(){""","""// the new look's top bar: who you are, the round, gold (or magic) with what it brings in, materials, castles
function renderTopbar(){
  const el=$('#topbar'); if(!el||!S) return;
  const me=S.players[0], c=cur(), myth=isMyth(0), W=winCastles(), cas=W&&!homeCounts()?winCount(0):castleCount(0);
  const units=S.tiles.filter(t=>t.owner===0).reduce((n,t)=>n+t.troops,0);
  const turn=S.over?'Game over':c.id===0?(me.out?'You are out, watching':'Your turn'):NET&&!c.cpu&&netNameOf(c.id)?`${escH(netNameOf(c.id))}'s turn`:`${c.name}' turn`;
  el.style.setProperty('--pc',me.color);
  el.innerHTML=`<span class="tb-crest" aria-hidden="true"><span class="px px-c-${me.faction}"></span></span>
    <span class="tb-who"><b>${(FACTIONS[me.faction]||{}).name||me.name}</b><small>Round ${S.turn} · ${turn}</small></span><i class="tb-sep" aria-hidden="true"></i>
    <span class="tb-res" title="${myth?'Magic':'Gold'} you have, and what you collect each turn"><span class="px px-${myth?'magic':'coin'}" aria-hidden="true"></span><span><b class="g">${me.gold}</b><small>+${incomeOf(0).total} a turn<span class="vh"> ${myth?'magic':'gold'}</span></small></span></span>
    ${usesMat(0)?`<button class="tb-res" data-head="trade" title="Materials: tap to buy more at your markets"><span class="px px-mat" aria-hidden="true"></span><span><b>${matOf(0)}</b><small>materials</small></span></button>`:''}
    <span class="tb-res" title="${!W?'Castles held':homeCounts()?`Castles held: hold ${W} to win`:`Captured castles: hold ${W} to win`}"><span class="ic ic-castle" aria-hidden="true"></span><span><b>${cas}${W?`<em> / ${W}</em>`:''}</b><small>${W?'castles to win':`castle${cas===1?'':'s'}`}</small></span></span>
    <span class="tb-res tb-units" title="Your units on the board"><span><b>${units}</b><small>unit${units===1?'':'s'}</small></span></span>`;
}
// the rivals, top right in the new look: their castles and units, lit while it's their turn
function rivalsHtml(){
  if(!S) return '';
  return S.players.filter(p=>p.id!==0).map(p=>{ const u=S.tiles.filter(t=>t.owner===p.id).reduce((n,t)=>n+t.troops,0), W=winCastles(), cs=W&&!homeCounts()?winCount(p.id):castleCount(p.id);
    return `<span class="tb-rival${S.current===p.id&&!S.over?' now':''}${p.out?' out':''}" style="--pc:${p.color}"><i aria-hidden="true">${escH(p.name.charAt(0))}</i><span><b>${p.name}${S.current===p.id&&!S.over?' <em>playing</em>':''}</b><small>${p.out?'out':`${cs}${W?' / '+W+' castles':` castle${cs===1?'':'s'}`} · ${u} unit${u===1?'':'s'}`}</small></span></span>`; }).join('');
}
// details of the tapped hex, floating in the board's corner
function renderHexInfo(){""")
rep("""function renderStats(){
  const box=$('#stats'); box.classList.toggle('mini',statsHidden);""","""function renderStats(){
  try{ renderTopbar(); }catch(e){}
  const box=$('#stats'); box.classList.toggle('mini',statsHidden);""")
rep("""  $('#sidehead').innerHTML=`<span class="sh-btns">""","""  $('#sidehead').innerHTML=`<span class="tb-rivals">${rivalsHtml()}</span><span class="sh-btns">""")
rep("""$('#stats').addEventListener('click',e=>{ if(e.target.closest('button[data-head="trade"]')) openTrade();""","""$('#topbar').addEventListener('click',e=>{ if(e.target.closest('button[data-head="trade"]')) openTrade(); });
$('#stats').addEventListener('click',e=>{ if(e.target.closest('button[data-head="trade"]')) openTrade();""")

# ---------- 5. the hand: cards with their names; the picked card lifts with its Play button ----------
rep("""function handCard(cid){
  const c=cardOf(0,cid);
  const art=CARD_ART[cid]&&cardUps(0);   // Robot and Dinosaur cards: the picture on the left, no name (Ethan, 2026-11-12)
  return `<button class="gcard" data-act="pick" data-cid="${cid}" style="--fc:${S.players[0].color}"${art?` aria-label="${c.name}"`:''}>${favStrip(0,cid)}${art?`<img class="cart" src="${CARD_ART[cid]}" alt="">`:''}<span class="gc-body">
    ${art?'':`<span class="cname">${c.name}</span>`}""","""function handCard(cid){
  const c=cardOf(0,cid);
  const art=CARD_ART[cid]&&cardUps(0);   // Robot and Dinosaur cards: the picture on the left, no name (Ethan, 2026-11-12); the new look shows both
  const pk=ui.pick===cid, A=lookA();
  const card=`<button class="gcard${pk?' picked':''}${art?' has-art':''}" data-act="pick" data-cid="${cid}" style="--fc:${S.players[0].color}"${art?` aria-label="${c.name}"`:''}${A?` aria-pressed="${pk}"`:''}>${favStrip(0,cid)}${art?`<img class="cart" src="${CARD_ART[cid]}" alt="">`:''}<span class="gc-body">
    ${art&&!A?'':`<span class="cname">${c.name}</span>`}""")
rep("""      return `<span class="act"><span class="num">${i+1}</span>${actIcon(0,cid,i,a)} ${actName(a,S.players[0].faction)}${l?trophies(l):''}</span>`;}).join('')}</span></span></button>`;
}""","""      return `<span class="act"><span class="num">${i+1}</span>${actIcon(0,cid,i,a)} ${actName(a,S.players[0].faction)}${l?trophies(l):''}</span>`;}).join('')}</span></span></button>`;
  return A?`<div class="hcard${pk?' up':''}">${card}${pk?`<button class="primary hplay" data-act="play" data-cid="${cid}">Play this card</button>`:''}</div>`:card;
}""")
rep("""  if(a==='pick'){ ui.pick=b.dataset.cid; render(); }""","""  if(a==='pick'){ ui.pick=lookA()&&ui.pick===b.dataset.cid?null:b.dataset.cid; render(); }""")
rep("""  // a card picked from the hand: it takes over the column until you play it or go back
  if(ui.pick){""","""  // a card picked from the hand: it takes over the column until you play it or go back (the new look: it lifts in the hand)
  if(ui.pick&&!lookA()){""")
rep("""  P.innerHTML=`<div class="handlist">${me.hand.map(handCard).join('')}</div><p class="reserve">In reserve: ${me.reserve.map(c=>cardOf(0,c).name).join(', ')}</p>${canSwap(0)?'<button class="swapbtn" data-act="swap">⇄ Swap a card <span class="hint">(once a game)</span></button>':''}`;""",
"""  if(lookA()){   // the new look: the hand along the bottom, the reserve pile in the corner
    const nr=me.reserve.length;
    P.innerHTML=`<div class="hand-a"><div class="handlist" aria-label="Your cards: choose one to play">${me.hand.map(handCard).join('')}</div>
      <div class="hpile"><div class="hp-stack" title="In reserve: ${escH(me.reserve.map(c=>cardOf(0,c).name).join(', '))}"><b>${nr}</b><small>in reserve</small></div>${canSwap(0)?'<button class="swapbtn" data-act="swap">⇄ Swap a card</button>':''}</div></div>`;
    return;
  }
  P.innerHTML=`<div class="handlist">${me.hand.map(handCard).join('')}</div><p class="reserve">In reserve: ${me.reserve.map(c=>cardOf(0,c).name).join(', ')}</p>${canSwap(0)?'<button class="swapbtn" data-act="swap">⇄ Swap a card <span class="hint">(once a game)</span></button>':''}`;""")
# their card: marked as theirs, so the bar takes their colour
rep("""    if(S.play) P.innerHTML=bigCard(p.id,S.play.card,{step:S.play.step,tag:`${p.name}' card`,""","""    if(S.play) P.innerHTML=bigCard(p.id,S.play.card,{step:S.play.step,cls:'theirs',tag:`${p.name}' card`,""")
# the card's name shows beside its picture in the bars too
rep("""    <div class="bc-head">${CARD_ART[cid]&&cardUps(pid)?`<img class="bc-art" src="${CARD_ART[cid]}" alt="${c.name}">`:`<span class="bc-name">${c.name}</span>`}<span class="bc-tag">${opts.tag||''}</span></div>""",
"""    <div class="bc-head">${CARD_ART[cid]&&cardUps(pid)?`<img class="bc-art" src="${CARD_ART[cid]}" alt="${lookA()?'':c.name}">${lookA()?`<span class="bc-name">${c.name}</span>`:''}`:`<span class="bc-name">${c.name}</span>`}<span class="bc-tag">${opts.tag||''}</span></div>""")

# ---------- 6. troop counts on the board: pill-shaped badges ----------
rep('''      const n=String(t.troops), hh=8, w=Math.max(hh,3.6+n.length*4.3);   // same height as the bonus coin (8); one digit makes a square like it''',
'''      const n=String(t.troops), hh=8, w=Math.max(hh*1.5,6+n.length*4.3);   // same height as the bonus coin (8); a pill (the new look, 2026-12-20)''')
rep('''height="${hh}" rx="1" fill="${S.players[t.owner].color}" stroke="#060907" stroke-width="1"/>
        <rect x="${(bx-w/2+.8).toFixed(2)}" y="${(by-hh/2+.8).toFixed(2)}" width="${(w-1.6).toFixed(2)}" height="1" fill="#fff" opacity=".35"/>''',
'''height="${hh}" rx="${hh/2}" fill="${S.players[t.owner].color}" stroke="#060907" stroke-width="1"/>
        <rect x="${(bx-w/2+hh/2).toFixed(2)}" y="${(by-hh/2+1.05).toFixed(2)}" width="${(w-hh).toFixed(2)}" height=".9" rx=".45" fill="#fff" opacity=".35"/>''')

# ---------- 7. the battle bar in the new look: the full width along the bottom, in place of the hand ----------
rep('''function btlbarPlace(){ const bar=$('#btlbar'), bd=document.querySelector('#app .board'); if(!bar||!bd) return;
  bar.style.setProperty('--fbl',bd.offsetLeft+'px'); bar.style.setProperty('--fbw',bd.offsetWidth+'px');''','''function btlbarPlace(){ const bar=$('#btlbar'), bd=document.querySelector('#app .board'); if(!bar||!bd) return;
  if(lookA()){ const ap=$('#app'), cs=getComputedStyle(ap), L=parseFloat(cs.paddingLeft)||0, R=parseFloat(cs.paddingRight)||0;
    bar.style.setProperty('--fbl',L+'px'); bar.style.setProperty('--fbw',(ap.clientWidth-L-R)+'px'); }
  else { bar.style.setProperty('--fbl',bd.offsetLeft+'px'); bar.style.setProperty('--fbw',bd.offsetWidth+'px'); }''')

# ---------- 8. the styles ----------
css=r'''
/* ===================== Direction A, "Warlord's table" (Ethan, 2026-12-20) =====================
   the slim top bar, the rival and buttons top right, the hand along the bottom, the card bars; only in #stage.lookA */
.ic{display:inline-block;width:1.15em;height:1.15em;vertical-align:-.2em;background:center/contain no-repeat;flex:none}
#topbar{display:none}
#stage.lookA #stats{display:none!important}
#stage.lookA #app{grid-template-columns:minmax(0,1fr)!important;grid-template-rows:var(--topR,3.8em) minmax(0,1fr) var(--maph,70vh) minmax(0,1fr) var(--dockR,11em);grid-template-areas:"." "." "board" "." ".";column-gap:0!important;row-gap:0}
#stage.lookA{--wood:linear-gradient(180deg,rgba(44,34,24,.96),rgba(22,17,11,.96));--rim:#6b5228;--a-out:#060907}
/* the top bar */
#stage.lookA #topbar{display:flex;align-items:center;gap:1.05em;position:absolute;z-index:4;left:max(.8em,var(--sa-l,0px));top:max(.55em,var(--sa-t,0px));
  max-width:calc(100% - 2em);box-sizing:border-box;padding:.35em 1.1em .35em .35em;border-radius:12px;background:var(--wood);border:1px solid var(--rim);
  box-shadow:0 0 0 2px var(--a-out),0 .6em 1.4em rgba(0,0,0,.45);font-family:var(--font-display);color:#ece4cf}
.tb-crest{width:2.9em;height:2.9em;flex:none;border-radius:50%;background:radial-gradient(circle at 50% 40%,color-mix(in srgb,var(--pc,#31507f) 55%,#000),color-mix(in srgb,var(--pc,#31507f) 22%,#000));border:2px solid #c9952f;box-shadow:0 0 0 2px var(--a-out);display:flex;align-items:center;justify-content:center;overflow:hidden}
.tb-crest .px{width:2.4em;height:2.1em;background-position:center bottom}
.tb-who{display:flex;flex-direction:column;gap:.05em;min-width:0}
.tb-who b{font-family:var(--cz);font-weight:700;font-size:1.06em;letter-spacing:.03em;line-height:1.1;white-space:nowrap}
.tb-who small,.tb-res small{font-size:.74em;color:#a5b49e;white-space:nowrap}
.tb-sep{width:1px;align-self:stretch;margin:.3em 0;background:#4a3a22}
.tb-res{display:flex;align-items:center;gap:.45em}
.tb-res>span:last-child{display:flex;flex-direction:column;line-height:1.05}
.tb-res .px,.tb-res .ic{width:1.85em;height:1.85em;vertical-align:middle}
.tb-res b{font-weight:600;font-size:1.22em;font-variant-numeric:tabular-nums}
.tb-res b.g{color:var(--gold)}
.tb-res b em{font-style:normal;font-size:.72em;color:#a5b49e}
#stage.lookA #topbar button.tb-res{padding:0 .1em;margin:0;background:none;border:0;box-shadow:none;font:inherit;color:inherit;text-align:left;cursor:pointer}
#stage.lookA #topbar button.tb-res:hover b,#stage.lookA #topbar button.tb-res:focus-visible b{text-decoration:underline}
/* the buttons and the rivals, top right */
#stage.lookA #sidehead{position:absolute;z-index:4;right:max(.8em,var(--sa-r,0px));top:max(.55em,var(--sa-t,0px));max-width:min(36em,calc(100% - 2em));
  display:flex;flex-wrap:wrap;justify-content:flex-end;align-items:center;gap:.5em;padding:0;background:none!important;border:0;box-shadow:none}
#stage.lookA .tb-rivals{display:flex;gap:.5em;flex-wrap:wrap;justify-content:flex-end}
#stage:not(.lookA) .tb-rivals{display:none}
.tb-rival{display:flex;align-items:center;gap:.5em;padding:.3em .8em .3em .35em;border-radius:12px;background:var(--wood);border:1px solid var(--rim);box-shadow:0 0 0 2px var(--a-out)}
.tb-rival i{width:1.9em;height:1.9em;border-radius:50%;background:var(--pc);border:2px solid var(--a-out);display:flex;align-items:center;justify-content:center;font-style:normal;font-family:var(--cz);font-weight:700;font-size:.9em;color:#fff;text-shadow:0 1px 0 rgba(0,0,0,.5)}
.tb-rival>span{display:flex;flex-direction:column;line-height:1.1}
.tb-rival b{font-weight:600;font-size:.92em}
.tb-rival b em{font-style:normal;font-weight:500;font-size:.8em;color:var(--gold);margin-left:.3em}
.tb-rival small{font-size:.72em;color:#a5b49e}
.tb-rival.now{border-color:var(--pc);box-shadow:0 0 0 2px var(--a-out),0 0 1em color-mix(in srgb,var(--pc) 55%,transparent)}
.tb-rival.out{opacity:.5}
#stage.lookA .sh-btns{margin:0;gap:.4em}
#stage.lookA .sh-btns button{min-height:2.55em;min-width:2.55em;padding:.2em .7em;border-radius:10px;font-size:.88em;border:1px solid var(--rim);background:var(--wood);box-shadow:0 0 0 2px var(--a-out)}
#stage.lookA .sh-btns button:hover:not(:disabled){background:linear-gradient(180deg,rgba(60,47,32,.97),rgba(30,23,15,.97))}
#stage.lookA .side-head .siege,#stage.lookA .side-head .netbar{flex-basis:auto;max-width:30em;background:var(--wood);box-shadow:0 0 0 2px var(--a-out);border-radius:10px}
#stage.lookA .side-head .netbar{padding:.3em .7em;border:1px solid var(--rim)}
/* the bottom: the hand, or one bar */
#stage.lookA .side{position:absolute;z-index:3;left:max(.8em,var(--sa-l,0px));right:max(.8em,var(--sa-r,0px));bottom:max(.55em,var(--sa-b,0px));
  max-height:calc(100% - var(--topR,3.8em) - 1em);display:flex;flex-direction:column;justify-content:flex-end;gap:0;pointer-events:none;background:none}
#stage.lookA .side-body{flex:0 1 auto;min-height:0;display:flex;flex-direction:column;align-items:center;gap:0}
#stage.lookA .side-body>*{pointer-events:auto}
#stage.lookA.btlbar-on .side{opacity:0;transition:opacity .3s}#stage.lookA.btlbar-on .side *{pointer-events:none!important}   /* the battle bar takes the hand's place */
#stage.lookA .hand-a{pointer-events:none;width:100%;display:grid;grid-template-columns:minmax(0,1fr) auto minmax(0,1fr);grid-template-areas:". cards pile";align-items:end;gap:.35em .8em}
#stage.lookA .hand-a>*{pointer-events:auto}
.hand-say{grid-area:say;justify-self:center;margin:0;padding:.25em 1em;border-radius:999px;background:rgba(10,8,6,.72);border:1px solid var(--rim);font-family:var(--cz);font-weight:600;font-size:.82em;letter-spacing:.06em;color:#e7dcc0}
.hand-say b{color:var(--gold)}
#stage.lookA .handlist{grid-area:cards;flex:none;display:flex;flex-direction:row;align-items:flex-end;justify-content:center;gap:.8em;min-height:0}
.hcard{position:relative;display:flex;flex-direction:column;align-items:stretch;flex:0 1 14.5em;min-width:0;transition:translate .2s ease}
.hcard.up{translate:0 -.7em}
#stage.lookA .handlist .gcard{flex:none;display:grid;grid-template-columns:3em minmax(0,1fr);grid-template-areas:"art name" "acts acts";align-items:center;gap:.45em .55em;
  padding:.6em .65em .65em;border-radius:12px;border:1px solid var(--rim)!important;box-shadow:0 0 0 2px var(--a-out),0 .7em 1.4em rgba(0,0,0,.5);background:var(--wood);color:#ece4cf;text-align:left;min-height:0;overflow:visible}
#stage.lookA .handlist .gcard:not(.has-art){grid-template-areas:"name name" "acts acts"}
#stage.lookA .handlist .gcard:hover:not(:disabled){background:linear-gradient(180deg,rgba(60,47,32,.97),rgba(30,23,15,.97))}
#stage.lookA .handlist .gcard.picked{border-color:var(--gold)!important;box-shadow:0 0 0 2px var(--a-out),0 0 1.4em rgba(239,193,90,.42),0 .7em 1.4em rgba(0,0,0,.5)}
#stage.lookA .handlist .gcard .fav{display:none}
#stage.lookA .handlist .gcard .gc-body{display:contents}
#stage.lookA .handlist .gcard .cart{grid-area:art;width:3em;height:3em;max-width:none;margin:0;padding:.1em;box-sizing:border-box;border-radius:50%;object-fit:contain;
  background:radial-gradient(circle at 50% 40%,#31507f,#182a47);border:2px solid #c9952f;box-shadow:0 0 0 2px var(--a-out);filter:none}
#stage.lookA .handlist .gcard .cname{grid-area:name;margin:0;font-size:1.02em;line-height:1.1;text-shadow:1px 1px 0 var(--a-out)}
#stage.lookA .handlist .acts{grid-area:acts;display:flex;flex-direction:column;gap:.3em}
#stage.lookA .handlist .gcard .act{display:flex;align-items:center;gap:.5em;padding:.22em .5em;border-radius:8px;background:rgba(255,255,255,.04);border:1px solid rgba(255,255,255,.06);font-family:var(--font-display);font-size:.9em;font-weight:500}
#stage.lookA .handlist .gcard .act .num{display:none}
#stage.lookA .handlist .gcard .act .px{width:1.55em!important;height:1.55em!important;vertical-align:middle}
.hplay{margin-top:.45em;min-height:2.3em;border-radius:10px;font-size:.95em}
#stage.lookA .hpile{grid-area:pile;justify-self:end;display:flex;flex-direction:column;align-items:center;gap:.45em}
.hp-stack{position:relative;width:4.4em;height:5.4em;border-radius:10px;background:var(--wood);border:1px solid var(--rim);box-shadow:0 0 0 2px var(--a-out),.3em -.3em 0 -.05em #2a2016,.3em -.3em 0 .1em var(--a-out);
  display:flex;flex-direction:column;align-items:center;justify-content:center;gap:.1em}
.hp-stack b{font-weight:600;font-size:1.6em;line-height:1}
.hp-stack small{font-size:.68em;color:#a5b49e;text-align:center;line-height:1.1}
#stage.lookA .hpile .swapbtn{margin:0;font-size:.78em;padding:.35em .7em;border-radius:8px;white-space:nowrap}
/* a card being played, the rival's card, the start of a turn, the end of the game: one bar along the bottom */
#stage.lookA .side-body>.bigcard{flex:0 1 auto;width:min(100%,64em);min-height:0;max-height:100%;display:flex;border-radius:14px;border:1px solid var(--rim)!important;
  box-shadow:0 0 0 2px var(--a-out),0 .9em 2em rgba(0,0,0,.55);background:var(--wood);overflow:hidden}
#stage.lookA .side-body>.bigcard.theirs{border-color:color-mix(in srgb,var(--fc) 70%,#000)!important;background:linear-gradient(180deg,color-mix(in srgb,var(--fc) 14%,rgba(30,20,14,.97)),rgba(18,12,9,.97))}
#stage.lookA .bigcard .fav{display:none}
#stage.lookA .bigcard:not(.uinfo) .bc-main{display:grid;grid-template-columns:minmax(9em,auto) minmax(0,1fr) auto;grid-template-areas:"head acts foot" "step step step";align-items:center;gap:.45em 1em;padding:.65em .85em;min-height:0;overflow:auto}
#stage.lookA .bigcard .bc-head{grid-area:head;display:grid;grid-template-columns:auto minmax(0,1fr);grid-template-areas:"art tag" "art name";align-items:center;column-gap:.6em;row-gap:.05em;margin:0}
#stage.lookA .bigcard .bc-head:not(:has(.bc-art)){grid-template-areas:"tag" "name";grid-template-columns:minmax(0,1fr)}
#stage.lookA .bigcard .bc-art{grid-area:art;width:2.9em;height:2.9em;padding:.1em;box-sizing:border-box;border-radius:50%;object-fit:contain;background:radial-gradient(circle at 50% 40%,#31507f,#182a47);border:2px solid #c9952f;box-shadow:0 0 0 2px var(--a-out);filter:none}
#stage.lookA .bigcard.theirs .bc-art{background:radial-gradient(circle at 50% 40%,color-mix(in srgb,var(--fc) 60%,#000),color-mix(in srgb,var(--fc) 25%,#000))}
#stage.lookA .bigcard .bc-name{grid-area:name;font-size:1.08em;line-height:1.1;white-space:nowrap}
#stage.lookA .bigcard .bc-tag{grid-area:tag;font-size:.7em;letter-spacing:.14em;text-transform:uppercase;color:var(--gold)}
#stage.lookA .bigcard.theirs .bc-tag{color:color-mix(in srgb,var(--fc) 55%,#fff)}
#stage.lookA .bigcard .bc-acts{grid-area:acts;flex-direction:row;margin:0;gap:.5em;min-width:0}
#stage.lookA .bigcard .bc-acts li{flex:1 1 0;min-width:0;gap:.45em;padding:.3em .55em;border-radius:10px;border:2px solid rgba(255,255,255,.07);background:rgba(255,255,255,.03);color:#c8c2ad}
#stage.lookA .bigcard .bc-acts li .num{display:none}
#stage.lookA .bigcard .bc-acts li b{font-size:.95em;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;display:block}
#stage.lookA .bigcard .bc-acts li>div{min-width:0}
#stage.lookA .bigcard .bc-acts li .px{width:1.7em!important;height:1.7em!important;vertical-align:middle}
#stage.lookA .bigcard .bc-acts li.on{border-color:var(--gold);background:rgba(239,193,90,.13);color:#ece4cf}
#stage.lookA .bigcard.theirs .bc-acts li.on{border-color:var(--fc);background:color-mix(in srgb,var(--fc) 18%,transparent)}
#stage.lookA .bigcard .bc-acts li.done{opacity:.55}
#stage.lookA .bigcard .bc-acts li.done b{text-decoration:none}
#stage.lookA .bigcard .bc-step{grid-area:step;max-height:min(11em,30vh);overflow:auto;font-size:.9em;padding:0}
#stage.lookA .bigcard .bc-step:empty,#stage.lookA .bigcard .bc-step:not(:has(> :not(.hint):not(.bkey))){display:none}
#stage.lookA .bigcard:not(.playing) .bc-step:not(:has(> :not(.bkey))){display:none}
#stage.lookA .bigcard:not(.playing) .bc-step:has(> .hint){display:block}
#stage.lookA .bigcard .bc-step .note{margin-bottom:.35em}
#stage.lookA .bigcard .bc-foot{grid-area:foot;margin:0;padding:0;display:flex;gap:.45em;align-items:center}
#stage.lookA .bigcard .bc-foot button{flex:none;min-height:2.6em;border-radius:10px;padding:.3em 1.1em;white-space:nowrap}
#stage.lookA .bigcard.over{display:block;padding:.8em 1.1em;width:min(100%,46em);overflow:auto}
#stage.lookA .bigcard.over .bc-foot{margin-top:.6em;justify-content:flex-end}
/* a unit's card while recruiting */
#stage.lookA .bigcard.uinfo{width:min(100%,52em)}
#stage.lookA .bigcard.uinfo .bc-main{display:grid;grid-template-columns:minmax(0,auto) minmax(0,1fr) minmax(0,15em);grid-template-areas:"head stats buy" "ab ab have" "ab ab foot";align-items:center;gap:.45em .9em;padding:.65em .85em;overflow:auto}
#stage.lookA .uinfo .ui-head{grid-area:head}#stage.lookA .uinfo .ui-stats{grid-area:stats;grid-template-columns:repeat(4,minmax(0,1fr))}
#stage.lookA .uinfo .ui-buy{grid-area:buy}#stage.lookA .uinfo .ui-ab{grid-area:ab;align-self:start}#stage.lookA .uinfo .ui-have{grid-area:have}
#stage.lookA .uinfo .bc-foot{grid-area:foot;margin:0;justify-content:flex-end}#stage.lookA .uinfo .bc-foot button{flex:none}
/* a narrower screen (an iPad held upright): the top bar keeps just the numbers */
@media (max-width:980px){
  #stage.lookA .tb-units,#stage.lookA .tb-res small,#stage.lookA .tb-rival small,#stage.lookA .tb-rival b em{display:none}
  #stage.lookA #topbar{gap:.8em;padding-right:.9em}
  #stage.lookA .tb-who small{display:block}
  #stage.lookA .tb-res b em{font-size:.8em}
  #stage.lookA .handlist .gcard .act{font-size:.84em}
}
'''
i=s.index('#fightWait:empty{display:none}'); j=s.index('</style>',i)
s=s[:j]+css+s[j:]
open(p,'w').write(s); print('ok')
