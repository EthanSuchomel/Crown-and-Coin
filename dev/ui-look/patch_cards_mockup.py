# The hand of cards made like the mockup (Ethan, 2026-12-21: "the cards arent looking like the example you gave me",
# with a picture of the "Crown & Coin — new look" canvas, Main.dc.html). From the mockup's own numbers (236 px card at 16 px):
#  - each card: round picture, name in Cinzel, and under it the star meter (stars toward the next upgrade, "1 more to upgrade")
#  - each action row: icon, name, and three diamond level pips on the right (gold = reached), in place of the trophies
#  - the picked card lifts with a gold edge and glow, its "Play this card" button inside the card (Oswald, not capitals)
#  - the reserve pile: the count in gold Cinzel on the stack, "in reserve" under it, then Swap a card
#  - a "Choose a card to play" banner at the top middle of the map while the hand is up
# Only the new look (LOOK_A) changes; the old cards column is untouched. usage: patch_cards_mockup.py index.html
import sys
p = sys.argv[1]; s = open(p, encoding='utf8').read()
def rep(a, b, n=1):
    global s
    if s.count(a) != n: raise SystemExit(f'found {s.count(a)}x (want {n}): ' + a[:80])
    s = s.replace(a, b)

# 1) the card's markup in the new look
old_hand = s[s.index("function handCard(cid){"):s.index("\n}\n", s.index("function handCard(cid){")) + 3]
new_hand = '''function handCard(cid){
  const c=cardOf(0,cid);
  const art=CARD_ART[cid]&&cardUps(0);   // Robot and Dinosaur cards: the picture on the left, no name (Ethan, 2026-11-12); the new look shows both
  const pk=ui.pick===cid, A=lookA();
  if(A){   // the new look, as the mockup (Ethan, 2026-12-21): picture, name, star meter; actions with level pips; Play inside the card
    const acts=c.actions.map((a,i)=>`<span class="act">${actIcon(0,cid,i,a)}<span class="aname">${actName(a,S.players[0].faction)}</span>${lvDiamonds(lvlOf(0,cid,i))}</span>`).join('');
    const card=`<button class="gcard${pk?' picked':''}${art?' has-art':''}" data-act="pick" data-cid="${cid}" style="--fc:${S.players[0].color}" aria-label="${escH(c.name)}" aria-pressed="${pk}">${art?`<img class="cart" src="${CARD_ART[cid]}" alt="">`:''}<span class="cname">${c.name}</span>${starMeter(0,cid)}<span class="acts">${acts}</span></button>`;
    return `<div class="hcard${pk?' up':''}">${card}${pk?`<button class="hplay" data-act="play" data-cid="${cid}">Play this card</button>`:''}</div>`;
  }
  return `<button class="gcard${pk?' picked':''}${art?' has-art':''}" data-act="pick" data-cid="${cid}" style="--fc:${S.players[0].color}"${art?` aria-label="${c.name}"`:''}>${favStrip(0,cid)}${art?`<img class="cart" src="${CARD_ART[cid]}" alt="">`:''}<span class="gc-body">
    ${art?'':`<span class="cname">${c.name}</span>`}
    <span class="acts">${c.actions.map((a,i)=>{const l=lvlOf(0,cid,i);
      return `<span class="act"><span class="num">${i+1}</span>${actIcon(0,cid,i,a)} ${actName(a,S.players[0].faction)}${l?trophies(l):''}</span>`;}).join('')}</span></span></button>`;
}
// the mockup's level pips: three diamonds, gold up to the action's level
const lvDiamonds=l=>`<span class="lvp" role="img" aria-label="level ${l} of ${MAX_UP}">${[0,1,2].map(i=>`<i${i<l?' class="on"':''}></i>`).join('')}</span>`;
// the card's star meter: a star for each play toward its next upgrade (every FAVORS_PER_UP plays), and how many plays are left
function starMeter(pid,cid){
  if(!CARD_UPS_ON) return '';
  const done=upsOf(pid,cid).every(v=>v>=MAX_UP), have=done?FAVORS_PER_UP:favorOf(pid,cid)%FAVORS_PER_UP, left=FAVORS_PER_UP-have;
  const note=done?'Mastered':left===1?'1 more to upgrade':`${left} to upgrade`;
  return `<span class="cstars${done?' done':left===1?' near':''}" aria-label="${have} of ${FAVORS_PER_UP} stars: ${note}"><span aria-hidden="true">${'★'.repeat(have)}${'☆'.repeat(FAVORS_PER_UP-have)}</span><em>${note}</em></span>`;
}
'''
s = s.replace(old_hand, new_hand, 1)

# 2) the reserve pile as in the mockup, and the banner while the hand is up
rep('''<div class="hpile"><div class="hp-stack" title="In reserve: ${escH(me.reserve.map(c=>cardOf(0,c).name).join(', '))}"><b>${nr}</b><small>in reserve</small></div>''',
    '''<div class="hpile"><div class="hp-stack" title="In reserve: ${escH(me.reserve.map(c=>cardOf(0,c).name).join(', '))}"><b>${nr}</b></div><small class="hp-note">in reserve</small>''')
rep('''    return;
  }
  P.innerHTML=`<div class="handlist">${me.hand.map(handCard).join('')}</div><p class="reserve">''',
    '''    handSay(true);
    return;
  }
  P.innerHTML=`<div class="handlist">${me.hand.map(handCard).join('')}</div><p class="reserve">''')
rep('''function renderPanel(){
  const P=$('#panel'), me=S.players[0];''', '''// "Choose a card to play" at the top middle of the map while your hand is up (the new look's mockup)
function handSay(on){ let el=document.getElementById('handsay');
  if(!el){ if(!on) return; el=document.createElement('div'); el.id='handsay'; el.className='hand-say'; el.setAttribute('role','status'); el.textContent='Choose a card to play'; $('#stage').appendChild(el); }
  el.hidden=!on; }
function renderPanel(){
  const P=$('#panel'), me=S.players[0];
  handSay(false);''')

# 3) the styles (after the new look's hand rules, so they win)
anchor = "#stage.lookA .handlist .gcard .act .px{width:1.75em!important;height:1.75em!important;vertical-align:middle}"
css = anchor + '''
/* the hand as the mockup (Ethan, 2026-12-21): the card frame is the .hcard, with Play inside it */
#stage.lookA .hcard{box-sizing:border-box;padding:.875em;gap:.75em;border-radius:14px;background:linear-gradient(180deg,#2c2218,#16110b);border:1px solid #5c4524;
  box-shadow:0 0 0 2px var(--a-out),0 .75em 1.6em rgba(0,0,0,.55);transition:translate .2s ease,box-shadow .2s ease,border-color .2s ease}
#stage.lookA .hcard:hover{border-color:#8a6a35}
#stage.lookA .hcard.up{translate:0 -1em;border-color:#efc15a;box-shadow:0 0 0 2px var(--a-out),0 0 1.6em rgba(239,193,90,.45),0 1em 1.9em rgba(0,0,0,.6)}
#stage.lookA .handlist .gcard,#stage.lookA .handlist .gcard:hover:not(:disabled),#stage.lookA .handlist .gcard.picked{padding:0;border:0!important;border-radius:0;box-shadow:none!important;background:none!important;
  grid-template-columns:3.4em minmax(0,1fr);grid-template-rows:auto auto auto;grid-template-areas:"art name" "art stars" "acts acts";gap:.19em .62em}
#stage.lookA .handlist .gcard:not(.has-art){grid-template-areas:"name name" "stars stars" "acts acts"}
#stage.lookA .handlist .gcard .cart{grid-row:1 / span 2}
#stage.lookA .handlist .gcard .cname{align-self:end;font-family:"Cinzel","Trajan Pro",Georgia,serif;font-weight:700;font-size:1.06em;line-height:1.1;color:#ece4cf;letter-spacing:.01em}
#stage.lookA .handlist .gcard .cstars{grid-area:stars;align-self:start;display:flex;align-items:center;white-space:nowrap;font-family:var(--font-body);font-size:.81em;line-height:1.2;color:#efc15a;letter-spacing:1px}
#stage.lookA .handlist .gcard .cstars em{font-style:normal;color:#a5b49e;letter-spacing:0;margin-left:.45em}
#stage.lookA .handlist .gcard .cstars.near em{color:#e7dcc0}
#stage.lookA .handlist .gcard .cstars.done em{color:#efc15a}
#stage.lookA .handlist .acts{margin-top:.56em;gap:.38em}
#stage.lookA .handlist .gcard .act{gap:.56em;padding:.31em .5em;font-size:1em;font-weight:500}
#stage.lookA .handlist .gcard .act .aname{flex:1;min-width:0;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
#stage.lookA .handlist .gcard .act .px{flex:none}
.lvp{display:flex;gap:.25em;flex:none;margin-left:auto;padding-right:.12em}
.lvp i{display:block;width:.69em;height:.69em;transform:rotate(45deg);background:rgba(0,0,0,.35);border:1px solid #8a6a35;box-sizing:border-box}
.lvp i.on{background:#efc15a;border-color:#060907;box-shadow:0 0 6px rgba(239,193,90,.6)}
#stage.lookA .hcard .hplay{margin:0;height:2.75em;min-height:0;border-radius:8px;border:2px solid #060907;background:#efc15a;color:#2a1d05;font-family:var(--font-display);font-weight:600;font-size:1.06em;
  letter-spacing:.4px;text-transform:none;box-shadow:inset 0 -3px 0 #c9952f,inset 0 2px 0 rgba(255,255,255,.35);cursor:pointer}
#stage.lookA .hcard .hplay:hover{background:#f6cd6c}
#stage.lookA .hcard .hplay:active{translate:0 1px}
#stage.lookA .hp-stack{width:4.15em;height:5.6em;border-radius:8px;background:linear-gradient(180deg,#2c2218,#17110b);border:1px solid #8a6a35}
#stage.lookA .hp-stack b{font-family:"Cinzel","Trajan Pro",Georgia,serif;font-weight:900;font-size:1.62em;color:#c9952f}
#stage.lookA .hp-note{font-size:.81em;color:#a5b49e;margin-top:-.15em}
#handsay{position:absolute;z-index:3;left:50%;top:calc(max(.55em,var(--sa-t,0px)) + 5.9em);transform:translateX(-50%);padding:.5em 1.4em;border-radius:999px;background:rgba(10,8,6,.72);
  border:1px solid rgba(201,149,47,.6);font-family:"Cinzel","Trajan Pro",Georgia,serif;font-weight:700;font-size:1em;letter-spacing:1px;color:#efc15a;white-space:nowrap;pointer-events:none}
#handsay[hidden],#stage:not(.lookA) #handsay,#stage.btlbar-on #handsay{display:none}'''
rep(anchor, css)
open(p, 'w', encoding='utf8').write(s); print('ok')
