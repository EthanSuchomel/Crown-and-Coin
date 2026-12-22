# Ethan, 2026-12-21 night. python3 patch_round3.py index.html (after patch_maxpower.py)
#  Dragons: a move can take them to any hex you hold, and they can always go onto mountains.
#  Robots: the factory's fortress costs 4 more materials and brings 3 Robot Knights.
#  Materials: no more buying every turn at markets. Harvest brings 1 material for every 4 gold it brings; during a
#  Fortify you can buy them, 2 gold each (as many as your gold covers).
import sys
p = sys.argv[1]
s = open(p, encoding='utf8').read()

def rep(old, new, n=1):
    global s
    c = s.count(old)
    assert c == n, (c, old[:90])
    s = s.replace(old, new)

# ---------- Dragons ----------
rep("const isFlyer=k=>!!(UNIT_STATS[k]&&UNIT_STATS[k].air);\n",
"""const isFlyer=k=>!!(UNIT_STATS[k]&&UNIT_STATS[k].air);
// the Mythical's Dragons (Ethan, 2026-12-21): a move (or a regroup) can take them to any hex you hold, however far, and
// they can always go onto a mountain next to them (no Climb needed)
function dragonTargets(from){ const t=S.tiles[from], pid=t.owner; if(!(pid>=0)||!isMyth(pid)||!(((t.ready||{}).dragon|0)>0)) return [];
  const out=new Set(S.tiles.filter(x=>x.owner===pid&&x.id!==from).map(x=>x.id));
  if(!regrouping()) for(const a of nbrs(from)) if(S.tiles[a].terrain==='mountain') out.add(a);
  return [...out]; }
""")
rep("""  const ext=isRobo(pid)?[...new Set(roboMoveExtra(from,lvl).flatMap(x=>[...x.set]))]:[];
  const near=far?new Set(moveTargetsCore(from,lvl,false)):null;
  return [...new Set(moveTargetsCore(from,lvl,far).concat(ext))].filter(i=>!co||(S.tiles[i].owner>=0&&S.tiles[i].owner!==pid)).filter(i=>!near||near.has(i)||S.tiles[i].owner===pid)""",
"""  const dt=new Set(dragonTargets(from)), ext=isRobo(pid)?[...new Set(roboMoveExtra(from,lvl).flatMap(x=>[...x.set]))]:[...dt];
  const near=far?new Set(moveTargetsCore(from,lvl,false)):null;
  return [...new Set(moveTargetsCore(from,lvl,far).concat(ext))].filter(i=>!co||(S.tiles[i].owner>=0&&S.tiles[i].owner!==pid)).filter(i=>!near||near.has(i)||S.tiles[i].owner===pid||dt.has(i))""")
rep("""  if(pid>=0&&isRobo(pid)){ const rf=roboMoveFilter(from,to,lvl); if(rf) return rf; }
""", """  if(pid>=0&&isRobo(pid)){ const rf=roboMoveFilter(from,to,lvl); if(rf) return rf; }
  if(pid>=0&&isMyth(pid)&&dragonTargets(from).includes(to)&&!moveTargetsCore(from,lvl||0,true).includes(to)) return k=>k==='dragon';   // only Dragons fly that far, or onto a mountain
""")
rep("  if(far) return fastUnit;\n", "  if(far) return isMyth(pid)&&B.owner===pid?(k=>fastUnit(k)||k==='dragon'):fastUnit;   // Dragons go anywhere in your land too\n")
rep("""function moveFilterNote(from,to){ const B=S.tiles[to];
""", """function moveFilterNote(from,to){ const B=S.tiles[to];
  if(isMyth(S.tiles[from].owner)&&dragonTargets(from).includes(to)&&!moveTargetsCore(from,curLvl(),true).includes(to)) return '<br>Only Dragons can go there: they fly to any hex you hold, and onto mountains.';
""")
rep("""      <li>A Move action has 3 moves. Mages move 1 hex; Minions move 2 but only onto your own land.</li>""",
    """      <li>A Move action has 3 moves. Mages move 1 hex; Minions move 2 but only onto your own land; Dragons fly to any hex you hold, however far, and can always go onto mountains.</li>""")
rep("""  dragon:'Flyer that hits flyers too.""", """  dragon:'Flies to any hex you hold in one move, and onto mountains. Flyer that hits flyers too.""")

# ---------- the Robots' fortress: 4 more materials, and 3 Robot Knights ----------
rep("function roboUpCost(pid,k,t){ let c=COSTS[k][0]; const rp=S.players[pid];",
    "const ROBO_FORT_EXTRA=4, ROBO_FORT_KNIGHTS=3;   // a factory's fortress: 4 more materials, and 3 Robot Knights come with it (Ethan, 2026-12-21)\nfunction roboUpCost(pid,k,t){ let c=COSTS[k][0]+(k==='fort'?ROBO_FORT_EXTRA:0); const rp=S.players[pid];")
rep("""  if(k==='barracks') roboMuster(pid,t);
  return true;""", """  if(k==='barracks') roboMuster(pid,t);
  if(k==='fort'){ addUnits(t,'rknight',ROBO_FORT_KNIGHTS,true); t.newT=S.turn; addLog(`${ROBO_FORT_KNIGHTS} Robot Knights roll out of the new fortress.`,pid); }
  return true;""")
rep("""  ['fort','added to a factory that has a barracks, from your home castle: +1 on the defenders\\' best die, trains fortress units and holds a trebuchet']]""",
    """  ['fort',`added to a factory that has a barracks, from your home castle: ${ROBO_FORT_KNIGHTS} Robot Knights come with it; +1 on the defenders\\' best die, trains fortress units and holds a trebuchet`]]""")
rep("""<b>${k==='market'?'Factory (market)':ROBO_NAME[k]}</b> ${priceTxt(k,costOf(k,lvl||0))}""",
    """<b>${k==='market'?'Factory (market)':ROBO_NAME[k]}</b> ${priceTxt(k,costOf(k,lvl||0)+(k==='fort'?ROBO_FORT_EXTRA:0))}""")

# ---------- materials: from Harvest, and bought in a Fortify ----------
rep("const matCap=pid=>usesMat(pid)?MAT_PER_MARKET*(marketsOf(pid)+(homeMarket(pid)?1:0)):0;",
    """// (Ethan, 2026-12-21) no more buying every turn: Harvest brings 1 material for every 4 gold it brings, and during a
// Fortify you can buy them, 2 gold each, as many as your gold covers
const HARV_MAT=4;
const matShop=pid=>!!(S&&S.play&&S.current===pid&&fxOn());
const matCap=pid=>usesMat(pid)&&matShop(pid)?9999:0;
const MAT_HOW='Materials come from Harvest (1 for every 4 gold it brings) and can be bought in a Fortify, 2 gold each';""")
rep("function resolveInstant(pid,a,lvl,raw){\n", """function resolveInstant(pid,a,lvl,raw){
  const p=S.players[pid], g0=p.gold; let out=resolveInstant0(pid,a,lvl,raw);
  if(a==='harvest'&&usesMat(pid)){ const m=Math.floor(Math.max(0,p.gold-g0)/HARV_MAT);   // 1 material for every 4 gold the Harvest brought
    if(m>0){ p.mat=matOf(pid)+m; addLog(`${p.name} also gather ${matTxt(m)} (1 for every ${HARV_MAT} gold harvested).`,pid); out=(out||'')+` · +${matTxt(m)}`; } }
  return out; }
function resolveInstant0(pid,a,lvl,raw){
""")
# the computer keeps a store of materials: it can only buy them in a Fortify now
rep("  if(S.play.fx.mvx&&!S.over){ const f=S.play.fx; f.ph='act'; f.cur='move'; S.play.moves=0; yield* aiMoveGen(pid,0); }   // Sortie (Siege Protocol)\n  S.play.fx=null;",
    "  if(!S.over) aiStock(pid);   // materials can only be bought in a Fortify: keep a store\n  if(S.play.fx.mvx&&!S.over){ const f=S.play.fx; f.ph='act'; f.cur='move'; S.play.moves=0; yield* aiMoveGen(pid,0); }   // Sortie (Siege Protocol)\n  S.play.fx=null;")
rep("// The markets only sell so many materials a turn, so the computer keeps a store of them for its next Build or Advancements",
    "// Materials can only be bought in a Fortify, so the computer keeps a store of them for its next Build or Advancements")
# texts
rep("desc:'+2 gold every turn, and sells you up to 3 materials a turn'}", "desc:'+2 gold every turn'}")
rep("return k==='market'?`+${m.marketGold} gold every turn, and sells you up to ${MAT_PER_MARKET} materials a turn (${MAT_PRICE} gold each)`:",
    "return k==='market'?`+${m.marketGold} gold every turn`:")
rep("  robots:()=>'Industry: your markets and factories bring in gold and sell you materials.',",
    "  robots:()=>'Industry: your markets and factories bring in gold.',")
rep("'Economy: stack markets into resource hexes for more gold and materials'", "'Economy: stack markets into resource hexes for more gold'")
rep("Barracks (${matTxt(costOf('barracks',lvl))}). Buy materials at your home castle`;", "Barracks (${matTxt(costOf('barracks',lvl))}). ${MAT_HOW}`;")
rep("and Barracks (${matTxt(costOf('barracks',lvl))}). Buy materials at your markets`;", "and Barracks (${matTxt(costOf('barracks',lvl))}). ${MAT_HOW}`;")
s = s.replace("a Barracks, then a Fortress (${matTxt(costOf('barracks',lvl))} each). Buy materials at your markets`", "a Barracks, then a Fortress (${matTxt(costOf('barracks',lvl))} each). ${MAT_HOW}`")
rep("""title="Materials: tap to buy more at your ${noMkt(0)?'home castle':'markets'}" aria-label="Materials: ${matOf(0)}. Buy more at your ${noMkt(0)?'home castle':'markets'}">""",
    """title="Materials: from Harvest; tap to buy more in a Fortify" aria-label="Materials: ${matOf(0)}. ${MAT_HOW}">""")
rep("""title="Materials: tap to buy more at your ${noMkt(0)?'home castle':'markets'}"><span class="px px-mat" aria-hidden="true"></span>""",
    """title="Materials: from Harvest; tap to buy more in a Fortify (2 gold each)"><span class="px px-mat" aria-hidden="true"></span>""")
rep("""  return `<div class="row-label matrow">${MAT_IC} <b>${matTxt(matOf(0))}</b> · <span class="px px-coin" aria-hidden="true"></span> ${me.gold} gold <button class="ghost" data-act="trade" ${left>0&&me.gold>=MAT_PRICE?'':'disabled'}>Buy materials${left>0?` (${left} left)`:''}</button></div>`;""",
    """  return `<div class="row-label matrow">${MAT_IC} <b>${matTxt(matOf(0))}</b> · <span class="px px-coin" aria-hidden="true"></span> ${me.gold} gold ${matShop(0)?`<button class="ghost" data-act="trade" ${me.gold>=MAT_PRICE?'':'disabled'}>Buy materials (${MAT_PRICE} gold each)</button>`:''}</div>`;""")
rep("""${noMkt(0)?'Buildings cost materials, which your home castle sells you.':'Markets cost gold; everything else costs materials, which your markets sell you.'}""",
    """${noMkt(0)?'Buildings cost materials.':'Markets cost gold; everything else costs materials.'} ${MAT_HOW}.""")
rep("""    <p class="hint">${noMkt(0)?`Your home castle sells up to ${MAT_PER_MARKET} a turn`:`Each market sells up to ${MAT_PER_MARKET} a turn, and your home castle counts as one`}, at ${MAT_PRICE} gold each.${src?` With ${src} you can buy <b>${matCap(0)}</b> a turn; <b>${left}</b> left this turn.`:' You have no markets and no home castle to buy from.'}</p>""",
    """    <p class="hint">${MAT_HOW}.${matShop(0)?' You are in a Fortify: buy as many as your gold covers.':' Buy them in your next Fortify.'}</p>""")
rep(""":`<p class="hint">${left<=0?(noMkt(0)?'Your home castle has sold all it can this turn.':'Your markets have sold all they can this turn. More markets sell more.'):`You need ${MAT_PRICE} gold for each material.`}</p>`}""",
    """:`<p class="hint">${left<=0?'':`You need ${MAT_PRICE} gold for each material.`}</p>`}""")
rep("""${noMkt(0)?`Your home castle sells them: up to ${MAT_PER_MARKET} a turn, at ${MAT_PRICE} gold each, any time on your turn.`:`Your markets sell them: each <span class="px px-market" aria-hidden="true"></span> Market sells up to ${MAT_PER_MARKET} a turn and your home castle counts as one, at ${MAT_PRICE} gold each, any time on your turn.`}""",
    """Every Harvest brings 1 material for every ${HARV_MAT} gold it brings, and during a Fortify you can buy them, ${MAT_PRICE} gold each, as many as your gold covers.""")
rep("""which your home castle sells you: up to ${MAT_PER_MARKET} a turn, ${MAT_PRICE} gold each.`:`Gold pays for units and markets. ${(s=>s.charAt(0).toUpperCase()+s.slice(1))(matUses(fid))} cost <b>materials</b>, which your markets sell you: up to ${MAT_PER_MARKET} a turn from each market and from your home castle, ${MAT_PRICE} gold each.`}""",
    """: ${MAT_HOW}.`:`Gold pays for units and markets. ${(s=>s.charAt(0).toUpperCase()+s.slice(1))(matUses(fid))} cost <b>materials</b>: ${MAT_HOW}.`}""")
rep("// The Dinosaurs and Mammals build no markets (captured ones pay them nothing); their home castle still sells them materials.",
    "// The Dinosaurs and Mammals build no markets (captured ones pay them nothing).")
open(p, 'w', encoding='utf8').write(s)
print('ok')
