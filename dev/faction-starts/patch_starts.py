# Each faction's own start, way of earning and bonus win (Ethan, 2026-12-21). python3 patch_starts.py index.html
#  Starts: Dinosaurs a Megaraptor and 2 Pachycephalosaurus, and the home castle hatches 2 Pachycephalosaurus every turn;
#          Robots a Drone, 2 Brawlers and a factory (a market) on a hex beside the home castle;
#          Mammals 3 Gorillas, a Porcupine and every hex round the home castle;
#          Mythical a Mage, 2 Minotaurs and 3 Minions.
#  Earning: the Dinosaurs and Mammals build no markets. The Dinosaurs hunt (gold for battles won and enemy units killed);
#           the Mammals live off the land (gold for every hex).
#  Bonus wins, alongside the castle win: Dinosaurs 12 battles won, Robots 5 fully upgraded factories, Mammals 60% of the
#  land, Mythical 8 Dragons.
import sys
p = sys.argv[1]
s = open(p, encoding='utf8').read()

def rep(old, new, n=1):
    global s
    c = s.count(old)
    assert c == n, (c, old[:90])
    s = s.replace(old, new)

# ---- the new rules, after the faction tests ----
rep("const isMamm=pid=>!!(S&&S.players&&S.players[pid]&&S.players[pid].faction==='mammals');\n",
"""const isMamm=pid=>!!(S&&S.players&&S.players[pid]&&S.players[pid].faction==='mammals');
// ---- Each faction's own start, way of earning and bonus win (Ethan, 2026-12-21) ----
// The Dinosaurs and Mammals build no markets (captured ones pay them nothing); their home castle still sells them materials.
// The Dinosaurs earn by the hunt: gold for every battle they win (attacking or defending) and every enemy unit they kill.
// The Mammals earn by the land: gold for every hex they hold.
const NO_MKT=['dinos','mammals'];
const noMkt=pid=>!!(S&&S.players&&S.players[pid]&&NO_MKT.includes(S.players[pid].faction));
const HUNT={win:5, kill:1};    // the Dinosaurs' hunt: gold for each battle won, and for each enemy unit killed in battle
const LAND_GOLD=1;             // the Mammals: gold for every hex they hold (everyone else: 1 for every 2)
const HOME_HATCH=2;            // the Dinosaurs' home castle hatches 2 Pachycephalosaurus every turn, from their second turn
// bonus wins: alongside taking the home castle, holding the castles or wiping them out, reach your faction's goal and you win
const GOAL={dinos:12, robots:5, mammals:60, mythical:8};
const GOAL_TXT={dinos:`Win ${GOAL.dinos} battles`, robots:`Own ${GOAL.robots} fully upgraded factories`, mammals:`Hold ${GOAL.mammals}% of the land`, mythical:`Have ${GOAL.mythical} Dragons`};
const GOAL_MORE={dinos:'attacking or defending', robots:'a factory with its barracks and fortress', mammals:'mountains and lakes don\\'t count', mythical:'on the board at the same time'};
const GOAL_WON={dinos:`won ${GOAL.dinos} battles`, robots:`built ${GOAL.robots} fully upgraded factories`, mammals:`hold ${GOAL.mammals}% of the land`, mythical:`raised ${GOAL.mythical} Dragons`};
const lc1=x=>x.charAt(0).toLowerCase()+x.slice(1);
const goalWin=pid=>GOAL_WON[S.players[pid].faction]||'reached their goal';
const EARN_TXT={dinos:()=>`The hunt: +${HUNT.win} gold for every battle you win and +${HUNT.kill} for every enemy unit you kill, on top of your castles and land. No markets.`,
  robots:()=>'Industry: your markets and factories bring in gold and sell you materials.',
  mammals:()=>`The land: +${LAND_GOLD} gold for every hex you hold, on top of your castles. No markets.`,
  mythical:()=>'Magic: from your Floating Castle and your Life Trees (more with 5 Minions on a tree).'};
const START_TXT={dinos:()=>`A Megaraptor and 2 Pachycephalosaurus. Your home castle hatches ${HOME_HATCH} more Pachycephalosaurus every turn, from your second turn.`,
  robots:()=>'A Drone and 2 Brawlers, and a factory (a market) on a hex beside your home castle.',
  mammals:()=>'3 Gorillas and a Porcupine, and every hex around your home castle is already yours.',
  mythical:()=>`A Mage, 2 Minotaurs, 3 Minions and ${MYTH.startMagic} magic.`};
const landHexes=()=>S.tiles.filter(t=>t.terrain==='plain').length;
const fullFactories=pid=>S.tiles.filter(t=>t.owner===pid&&!t.castle&&roboLv(t)===3).length;
const dragonsOf=pid=>S.tiles.reduce((n,t)=>n+(t.owner===pid?((t.army&&t.army.dragon)|0):0),0);
function goalOf(pid){
  const p=S&&S.players[pid]; if(!p) return null; const f=p.faction, n=GOAL[f]; if(n==null) return null;
  if(f==='dinos') return {have:p.bwon|0, need:n, unit:'battles won'};
  if(f==='robots') return {have:fullFactories(pid), need:n, unit:'full factories'};
  if(f==='mammals'){ const all=landHexes()||1, have=S.tiles.filter(t=>t.owner===pid&&t.terrain==='plain').length;
    return {have, need:Math.ceil(all*n/100), pct:Math.floor(100*have/all), unit:'of the land'}; }
  if(f==='mythical') return {have:dragonsOf(pid), need:n, unit:'Dragons'};
  return null;
}
// the bonus-win counter: the top bar (or 'short' for the rivals' line)
function goalHtml(pid,mode){ const g=goalOf(pid); if(!g) return '';
  const f=S.players[pid].faction, have=g.pct!=null?g.pct+'%':g.have, need=g.pct!=null?GOAL.mammals+'%':g.need;
  if(mode==='short') return `${have}/${need} ${g.unit}`;
  if(mode==='old') return `<span class="st" title="Bonus win: ${GOAL_TXT[f]} (${GOAL_MORE[f]})"><span class="px px-crown" aria-hidden="true"></span><b>${have}</b> <small>of ${need} ${g.unit}</small></span>`;
  return `<span class="tb-res tb-goal" title="Bonus win: ${GOAL_TXT[f]} (${GOAL_MORE[f]})"><span class="px px-crown" aria-hidden="true"></span><span><b>${have}<em> / ${need}</em></b><small>${g.unit}</small></span></span>`; }
// after every move and at the end of every turn: has a side reached its goal? (the side whose turn it is first)
function checkGoals(){
  if(!S||S.over) return; const n=S.players.length;
  for(let k=0;k<n;k++){ const q=S.players[(S.current+k)%n]; if(q.out) continue; const g=goalOf(q.id);
    if(g&&g.have>=g.need){ addLog(`${q.id===0?'You':'The '+q.name} ${goalWin(q.id)}${q.id===0?' and win':' and win'}!`,q.id); endGame(q.id,'goal'); return; } }
}
// the hunt, after every battle: pid won it (or not) and killed these enemy units
function hunt(pid,won,killed){
  if(pid==null||pid<0||!S.players[pid]) return; const p=S.players[pid];
  if(won) p.bwon=(p.bwon|0)+1;   // battles won, for every side (the Dinosaurs' bonus win)
  if(!isDino(pid)) return;
  const k=cnt(killed||{}), g=(won?HUNT.win:0)+k*HUNT.kill; if(g<=0) return;
  p.gold+=g; p.hunted=(p.hunted|0)+g;
  addLog(`${p.id===0?'Your':'The '+p.name+'\\''} hunt pays ${g} gold (${[won?'a battle won':'',k?`${k} enem${k===1?'y':'ies'} killed`:''].filter(Boolean).join(', ')}).`,pid);
}
// the Dinosaurs' home castle hatches Pachycephalosaurus every turn (from their second turn)
function homeHatch(p){ const h=S.tiles[S.homes[p.id]];
  if(p.hatch&&h&&h.owner===p.id){ addUnits(h,'galli',HOME_HATCH,true); addLog(`${poss(p.id)} home castle hatches ${HOME_HATCH} Pachycephalosaurus.`,p.id); }
  p.hatch=true; }
// a coin or materials cache on a hex that's already yours (the Mammals start owning the hexes round their castle)
// is taken when your units step onto it
function ownLoot(B,p,res){ if(isMyth(p.id)) return;
  if(B.crate){ B.crate=false; p.mat=matOf(p.id)+MAT_BONUS; res.crate=MAT_BONUS; addLog(`${p.name} take a materials cache: +${MAT_BONUS} materials.`,p.id); }
  if(B.bounty){ B.bounty=false; p.gold+=COIN_GOLD; res.coin=COIN_GOLD; addLog(`${p.name} take a bonus coin: +${COIN_GOLD} gold.`,p.id); } }
// each faction's own start (the Mythical: mythSetup)
function facStart(p,i,m){
  const h=S.tiles[HOMES[i]], add=(k,n)=>addUnits(h,k,n,true);
  if(p.faction==='dinos'){ add('mega',1); add('galli',2); return; }
  if(p.faction==='robots'){ add('drone',1); add('brawler',2);
    // the factory: on a free hex beside the home castle, on the side away from the enemy
    const foe=HOMES.filter((x,j)=>j!==i), far=t=>Math.min(...foe.map(x=>man(t.id,x)));
    const f=nbrs(h.id).map(j=>S.tiles[j]).filter(t=>t.terrain==='plain'&&!t.castle&&t.owner<0&&!t.bounty&&!t.crate&&!(t.troops>0)).sort((a,b)=>far(b)-far(a))[0];
    if(f){ f.owner=i; f.market=1; f.forest=false; f.fern=false; f.army={}; f.ready={}; syncT(f); }
    return; }
  if(p.faction==='mammals'){ add('ape',3); add('porc',1);
    nbrs(h.id).forEach(j=>{ const t=S.tiles[j]; if(t.terrain==='plain'&&!t.castle&&t.owner<0&&!(t.troops>0)){ t.owner=i; t.army={}; t.ready={}; syncT(t); } });
    return; }
  addBasic(h,i,m.startTroops,true);
}
""")

# ---- starts ----
rep("""    if(p.faction==='mythical') mythSetup(p,i);   // 1 Mage, 4 Minions and 5 magic
    else addBasic(S.tiles[HOMES[i]],i,m.startTroops,true);""",
"""    if(p.faction==='mythical') mythSetup(p,i);   // 1 Mage, 2 Minotaurs, 3 Minions and 5 magic
    else facStart(p,i,m);   // each faction's own start (Ethan, 2026-12-21)""")
rep("addUnits(S.tiles[HOMES[i]],'mage0',1,true); addUnits(S.tiles[HOMES[i]],'minion',4,true);",
    "addUnits(S.tiles[HOMES[i]],'mage0',1,true); addUnits(S.tiles[HOMES[i]],'minotaur',2,true); addUnits(S.tiles[HOMES[i]],'minion',3,true);   // Ethan, 2026-12-21")
rep("""  S.tiles.forEach(t=>{if(t.owner===p.id){t.ready=Object.assign({},t.army||{}); delete t.ready.alamo; if(t.frz>0){ t.ready={}; t.frz--; } syncT(t); if(t.braced===p.id) t.braced=-1;}});   // a frozen army (Freeze) can't move
""", """  S.tiles.forEach(t=>{if(t.owner===p.id){t.ready=Object.assign({},t.army||{}); delete t.ready.alamo; if(t.frz>0){ t.ready={}; t.frz--; } syncT(t); if(t.braced===p.id) t.braced=-1;}});   // a frozen army (Freeze) can't move
  if(isDino(p.id)) homeHatch(p);   // the home castle hatches Pachycephalosaurus (Ethan, 2026-12-21)
""")
# the start of the game's log names your bonus win
rep("Win by taking their home castle, holding ${winCastles()} castles, or wiping them off the map.`);\n  if(!(opts&&opts.online)",
    "Win by taking their home castle, holding ${winCastles()} castles, wiping them off the map, or your bonus win: ${lc1(GOAL_TXT[facs[0]])}.`);\n  if(!(opts&&opts.online)")

# ---- income: no markets for the Dinosaurs and Mammals; the Mammals get gold for every hex ----
rep("""  S.tiles.forEach(t=>{if(t.owner===pid){tiles++;if(t.castle)castles++;markets+=t.market|0;}});
  const land=Math.floor(tiles/2), m=modsOf(pid);""",
"""  S.tiles.forEach(t=>{if(t.owner===pid){tiles++;if(t.castle)castles++;markets+=t.market|0;}});
  if(noMkt(pid)) markets=0;   // the Dinosaurs and Mammals have no markets: captured ones pay them nothing
  const land=isMamm(pid)?tiles*LAND_GOLD:Math.floor(tiles/2), m=modsOf(pid);   // the Mammals live off the land: gold for every hex""")
rep("const marketsOf=pid=>S.tiles.reduce((n,t)=>n+(t.owner===pid?(t.market|0):0),0);",
    "const marketsOf=pid=>noMkt(pid)?0:S.tiles.reduce((n,t)=>n+(t.owner===pid?(t.market|0):0),0);   // the Dinosaurs and Mammals: only the home castle sells materials")
rep("const canPayB=(pid,k,n)=>inMat(k)?matOf(pid)>=n:S.players[pid].gold>=n;",
    "const canPayB=(pid,k,n)=>(k==='market'&&noMkt(pid))?false:inMat(k)?matOf(pid)>=n:S.players[pid].gold>=n;")
rep("const canB=(pid,k,n,keep)=>inMat(k)?matReach(pid,keep)>=n:S.players[pid].gold-(keep||0)>=n;",
    "const canB=(pid,k,n,keep)=>(k==='market'&&noMkt(pid))?false:inMat(k)?matReach(pid,keep)>=n:S.players[pid].gold-(keep||0)>=n;")
rep("  if(k==='fort'&&isDino(0)) return;   // the Dinosaurs build no forts\n",
    "  if(k==='fort'&&isDino(0)) return;   // the Dinosaurs build no forts\n  if(k==='market'&&noMkt(0)) return;   // the Dinosaurs and Mammals build no markets (2026-12-21)\n")
rep("    .filter(x=>!isRobo(0)||x[0]==='market');   // Robots: a market, and factory upgrades at the home castle",
    "    .filter(x=>!isRobo(0)||x[0]==='market').filter(x=>!(x[0]==='market'&&noMkt(0)));   // Robots: a market, and factory upgrades at the home castle; no markets for the Dinosaurs and Mammals")
rep("${BUILD_KINDS.filter(k=>!(k==='fort'&&isDino(0))).concat(",
    "${BUILD_KINDS.filter(k=>!(k==='fort'&&isDino(0))&&!(k==='market'&&noMkt(0))).concat(")
rep("  const markets=own.reduce((n,t)=>n+(t.market|0),0);\n  if(markets<1+Math.floor(own.length/10)){",
    "  const markets=own.reduce((n,t)=>n+(t.market|0),0);\n  if(!noMkt(pid)&&markets<1+Math.floor(own.length/10)){")
rep("  if(a==='build') return `Build as many as you can afford: Markets (",
    "  if(a==='build'&&noMkt(pid)) return `Build as many as you can afford, paid in materials: ${isDino(pid)?'':`Forts (${matTxt(costOf('fort',lvl))}) and `}Barracks (${matTxt(costOf('barracks',lvl))}). Buy materials at your home castle`;\n  if(a==='build') return `Build as many as you can afford: Markets (")

# ---- the hunt: after every battle ----
rep("    const aLn=cnt(attLost), dLn=cnt(dead), how=` ${MAP_AT[res.map]}`;\n",
    "    const aLn=cnt(attLost), dLn=cnt(dead), how=` ${MAP_AT[res.map]}`;\n    hunt(p.id,won,dead); hunt(prev,!won&&!ar.stalemate,attLost);   // the Dinosaurs' hunt; battles won\n")
rep("    const aLn=cnt(b.attLost), dLn=cnt(b.defLost);\n",
    "    const aLn=cnt(b.attLost), dLn=cnt(b.defLost);\n    hunt(p.id,b.won,realLosses(B,b.defLost)); hunt(prev,!b.won,b.attLost);   // the Dinosaurs' hunt; battles won\n")
# a coin on your own hex is taken when your units step onto it
rep("    addArmy(B,sel,regrouping()&&A.owner===S.current); return res; }",
    "    addArmy(B,sel,regrouping()&&A.owner===S.current); ownLoot(B,p,res); return res; }")

# ---- bonus wins ----
rep("function checkCastles(){\n  if(S.over) return;\n", "function checkCastles(){\n  if(S.over) return;\n  checkGoals(); if(S.over) return;   // a faction's bonus win (2026-12-21)\n")
rep("function advanceTurn(){\n  const done=S.current;\n", "function advanceTurn(){\n  checkGoals(); if(S.over) return;   // a bonus win reached during the turn (a factory, a Dragon...)\n  const done=S.current;\n")

# game over: 2 players
rep("?`<p class=\"big\">You rule the land <span class=\"px px-crown\" aria-hidden=\"true\"></span></p><p class=\"hint\">${why==='home'?",
    "?`<p class=\"big\">You rule the land <span class=\"px px-crown\" aria-hidden=\"true\"></span></p><p class=\"hint\">${why==='goal'?`You ${goalWin(0)}.`:why==='home'?")
rep(":`<p class=\"big\">The ${op} rule the land</p><p class=\"hint\">${why==='home'?",
    ":`<p class=\"big\">The ${op} rule the land</p><p class=\"hint\">${why==='goal'?`They ${goalWin(1)}.`:why==='home'?")
# game over: 3 players
rep("${S.overWhy==='hold'?`You held ${winCastles()} castles and no rival took one back.`:`You're the last side standing.`} ${S.overWhy==='hold'?'':",
    "${S.overWhy==='hold'?`You held ${winCastles()} castles and no rival took one back.`:S.overWhy==='goal'?`You ${goalWin(0)}.`:`You're the last side standing.`} ${S.overWhy==='hold'||S.overWhy==='goal'?'':")
rep("${!me.out&&S.overWhy==='hold'?'':me.outWhy==='home'&&by?",
    "${!me.out&&(S.overWhy==='hold'||S.overWhy==='goal')?'':me.outWhy==='home'&&by?")
rep("${w?(S.overWhy==='hold'?` The ${w.name} held ${winCastles()} castles.`:",
    "${w?(S.overWhy==='hold'?` The ${w.name} held ${winCastles()} castles.`:S.overWhy==='goal'?` The ${w.name} ${goalWin(w.id)}.`:")

# ---- the top bar, the old stats line and the rivals show the bonus win ----
rep("""    <span class="tb-res tb-units" title="Your units on the board"><span><b>${units}</b><small>unit${units===1?'':'s'}</small></span></span>`;""",
    """    ${goalHtml(0)}
    <span class="tb-res tb-units" title="Your units on the board"><span><b>${units}</b><small>unit${units===1?'':'s'}</small></span></span>`;""")
rep("""<span class="px px-c-neutral" aria-hidden="true"></span>${cas}${!winCastles()?'':` <small>of ${winCastles()}</small>`}</span>`;""",
    """<span class="px px-c-neutral" aria-hidden="true"></span>${cas}${!winCastles()?'':` <small>of ${winCastles()}</small>`}</span>
    ${goalHtml(0,'old')}`;""")
rep("<small>${p.out?'out':`${cs}${W?' / '+W+' castles':` castle${cs===1?'':'s'}`} · ${u} unit${u===1?'':'s'}`}</small>",
    "<small>${p.out?'out':`${cs}${W?' / '+W+' castles':` castle${cs===1?'':'s'}`} · ${goalHtml(p.id,'short')} · ${u} unit${u===1?'':'s'}`}</small>")

# ---- materials come from the home castle alone for the Dinosaurs and Mammals ----
rep("""${usesMat(0)?`<button class="st" data-head="trade" title="Materials: tap to buy more at your markets" aria-label="Materials: ${matOf(0)}. Buy more at your markets">""",
    """${usesMat(0)?`<button class="st" data-head="trade" title="Materials: tap to buy more at your ${noMkt(0)?'home castle':'markets'}" aria-label="Materials: ${matOf(0)}. Buy more at your ${noMkt(0)?'home castle':'markets'}">""")
rep("""${usesMat(0)?`<button class="tb-res" data-head="trade" title="Materials: tap to buy more at your markets">""",
    """${usesMat(0)?`<button class="tb-res" data-head="trade" title="Materials: tap to buy more at your ${noMkt(0)?'home castle':'markets'}">""")
rep("""} else h+=matRow()+`<p class="hint">Tap one of your hexes on the map to build there. Markets cost gold; everything else costs materials, which your markets sell you.</p>`;""",
    """} else h+=matRow()+`<p class="hint">Tap one of your hexes on the map to build there. ${noMkt(0)?'Buildings cost materials, which your home castle sells you.':'Markets cost gold; everything else costs materials, which your markets sell you.'}</p>`;""")
rep("""h+=matRow()+`<p class="hint">${room>0?`Tap a building around the hex on the map to build it. ${room} of ${cap} spaces free.${sel.castle?' Castles take markets only.':''}`""",
    """h+=matRow()+`<p class="hint">${room>0?`Tap a building around the hex on the map to build it. ${room} of ${cap} spaces free.${sel.castle?(isDino(0)?' Castles take no buildings.':isMamm(0)?' Castles take only a Watering Hole.':' Castles take markets only.'):''}`""")
rep("""    <p>You have <b>${matTxt(matOf(0))}</b> and <b>${me.gold} gold</b>. Materials pay for ${matUses(S.players[0].faction)}. Units and markets cost gold.</p>
    <p class="hint">Each market sells up to ${MAT_PER_MARKET} a turn, and your home castle counts as one, at ${MAT_PRICE} gold each.${src?""",
    """    <p>You have <b>${matTxt(matOf(0))}</b> and <b>${me.gold} gold</b>. Materials pay for ${matUses(S.players[0].faction)}. ${noMkt(0)?'Units':'Units and markets'} cost gold.</p>
    <p class="hint">${noMkt(0)?`Your home castle sells up to ${MAT_PER_MARKET} a turn`:`Each market sells up to ${MAT_PER_MARKET} a turn, and your home castle counts as one`}, at ${MAT_PRICE} gold each.${src?""")
rep(":`<p class=\"hint\">${left<=0?'Your markets have sold all they can this turn. More markets sell more.':",
    ":`<p class=\"hint\">${left<=0?(noMkt(0)?'Your home castle has sold all it can this turn.':'Your markets have sold all they can this turn. More markets sell more.'):")

# ---- How to play ----
rep("""<p${S.players.length>2?' hidden':''}>You start at the bottom-left castle. <b>There are three ways to win:</b></p>""",
    """<p${S.players.length>2?'':' hidden'}><b>Bonus win.</b> Each side can also win by reaching its own goal: the Dinosaurs win ${GOAL.dinos} battles, the Robots own ${GOAL.robots} fully upgraded factories, the Mammals hold ${GOAL.mammals}% of the land and the Mythical have ${GOAL.mythical} Dragons. Yours: <b>${lc1(GOAL_TXT[S.players[0].faction])}</b>.</p><p${S.players.length>2?' hidden':''}>You start at the bottom-left castle. <b>There are four ways to win:</b></p>""")
rep("""  <li><b>Wipe them out.</b> If the enemy has no hexes left, you win.</li></ol>""",
    """  <li><b>Wipe them out.</b> If the enemy has no hexes left, you win.</li>
  <li><b>Your bonus win: ${lc1(GOAL_TXT[S.players[0].faction])}</b> (${GOAL_MORE[S.players[0].faction]}). Each side has its own: the Dinosaurs win ${GOAL.dinos} battles, the Robots own ${GOAL.robots} fully upgraded factories, the Mammals hold ${GOAL.mammals}% of the land and the Mythical have ${GOAL.mythical} Dragons. The counter is in the top bar.</li></ol>""")
rep("""    <li><b>Gold.</b> At the start of every turn you collect +${m.castleGold} per castle, +1 per 2 hexes you own, and +${m.marketGold} per <span class="px px-market" aria-hidden="true"></span> Market. Harvest adds more on top. Gold pays for ${isDino(0)?'units, markets, Alamosaurus guards and the volcano':'units and markets'}.</li>""",
    """    <li><b>Gold.</b> At the start of every turn you collect +${m.castleGold} per castle${isMamm(0)?` and +${LAND_GOLD} per hex you own`:noMkt(0)?' and +1 per 2 hexes you own':`, +1 per 2 hexes you own, and +${m.marketGold} per <span class="px px-market" aria-hidden="true"></span> Market`}. ${isDino(0)?`The hunt pays too: +${HUNT.win} gold for every battle you win and +${HUNT.kill} for every enemy unit you kill in battle. `:''}Harvest adds more on top. Gold pays for ${isDino(0)?'units, Alamosaurus guards and the volcano':noMkt(0)?'units':'units and markets'}.</li>""")
rep("""cost materials, not gold. Your markets sell them: each <span class="px px-market" aria-hidden="true"></span> Market sells up to ${MAT_PER_MARKET} a turn and your home castle counts as one, at ${MAT_PRICE} gold each, any time on your turn.""",
    """cost materials, not gold. ${noMkt(0)?`Your home castle sells them: up to ${MAT_PER_MARKET} a turn, at ${MAT_PRICE} gold each, any time on your turn.`:`Your markets sell them: each <span class="px px-market" aria-hidden="true"></span> Market sells up to ${MAT_PER_MARKET} a turn and your home castle counts as one, at ${MAT_PRICE} gold each, any time on your turn.`}""")
rep("""    <li><b>Buildings.</b> ${isRobo(0)?roboSpecialsHtml()+' ':''}<span class="px px-market" aria-hidden="true"></span> Markets for income and materials, """,
    """    <li><b>Buildings.</b> ${isRobo(0)?roboSpecialsHtml()+' ':''}${noMkt(0)?'':'<span class="px px-market" aria-hidden="true"></span> Markets for income and materials, '}""")

# ---- the faction screens and the win list ----
rep("const winListHtml=()=>{ const need=winCastlesFor(fsNP,fsMap); return fsNP===3?",
    "const goalLi=fid=>GOAL_TXT[fid]?`<li><b>Bonus win: ${lc1(GOAL_TXT[fid])}</b> (${GOAL_MORE[fid]}).</li>`:'';\nconst winListHtml=fid=>{ fid=fid||fsPick; const need=winCastlesFor(fsNP,fsMap); return fsNP===3?")
rep("""<li><b>Be the last side standing.</b></li></ul>`""", """${goalLi(fid)}<li><b>Be the last side standing.</b></li></ul>`""")
rep("""<li><b>Wipe them off the map.</b></li></ul>`; };""", """<li><b>Wipe them off the map.</b></li>${goalLi(fid)}</ul>`; };""")
rep("""    <h3>How to win</h3>
    ${winListHtml()}`;""", """    <h3>How to win</h3>
    ${winListHtml(fid)}`;""", 2)
rep("""    <h3>Gold and materials</h3>
    <p>Gold pays for units and markets${fid==='dinos'?', Alamosaurus guards and the volcano':''}. ${(s=>s.charAt(0).toUpperCase()+s.slice(1))(matUses(fid))} cost <b>materials</b>, which your markets sell you: up to ${MAT_PER_MARKET} a turn from each market and from your home castle, ${MAT_PRICE} gold each.</p>""",
    """    <h3>Your start</h3>
    <p>${START_TXT[fid]()}</p>
    <h3>How you earn</h3>
    <p>${EARN_TXT[fid]()}</p>
    <h3>Gold and materials</h3>
    <p>${NO_MKT.includes(fid)?`Gold pays for units${fid==='dinos'?', Alamosaurus guards and the volcano':''}. ${(s=>s.charAt(0).toUpperCase()+s.slice(1))(matUses(fid))} cost <b>materials</b>, which your home castle sells you: up to ${MAT_PER_MARKET} a turn, ${MAT_PRICE} gold each.`:`Gold pays for units and markets. ${(s=>s.charAt(0).toUpperCase()+s.slice(1))(matUses(fid))} cost <b>materials</b>, which your markets sell you: up to ${MAT_PER_MARKET} a turn from each market and from your home castle, ${MAT_PRICE} gold each.`}</p>""")
rep("""      <li><b>Start</b> with ${MYTH.startMagic} magic; the Floating Castle's magic starts on your second turn.</li>""",
    """      <li><b>Start</b> with a Mage, 2 Minotaurs, 3 Minions and ${MYTH.startMagic} magic; the Floating Castle's magic starts on your second turn.</li>""")

# ---- the briefing at the start of a game ----
rep("""    lack:'No forts or trebuchets: you break castles with brute force.',""",
    """    lack:'No forts, markets or trebuchets: you earn by hunting and break castles with brute force.',""")
rep("""    lack:'Single units are weaker than the Dinosaurs\\' giants.',""",
    """    lack:'No markets, and single units are weaker than the Dinosaurs\\' giants.',""")
rep("""    <p class="bf-h">Watch out</p><p>${b.lack}</p><p class="bf-h">How to play them</p><p>${b.plan}</p></div></div>`""",
    """    <p class="bf-h">Watch out</p><p>${b.lack}</p><p class="bf-h">How to play them</p><p>${b.plan}</p>
    <p class="bf-h">Your start</p><p>${START_TXT[f]()}</p><p class="bf-h">How you earn</p><p>${EARN_TXT[f]()}</p><p class="bf-h">Bonus win</p><p>${GOAL_TXT[f]} (${GOAL_MORE[f]}).</p></div></div>`""")

open(p, 'w', encoding='utf8').write(s)
print('ok')
