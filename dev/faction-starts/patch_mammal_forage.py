# Ethan, 2026-12-21 night. python3 patch_mammal_forage.py index.html (after patch_second12.py)
#  The Mammals build no trebuchets (captured ones are wrecked, like the Dinosaurs').
#  A new upgrade at their home castle (Advancements, 15 gold, once): 1 material every turn for every 3 hexes they hold.
#  Its name, "Foraging Grounds", is Claude's placeholder.
import sys
p = sys.argv[1]
s = open(p, encoding='utf8').read()

def rep(old, new, n=1):
    global s
    c = s.count(old)
    assert c == n, (c, old[:90])
    s = s.replace(old, new)

# ---- no trebuchets ----
rep("const canTrebAt=t=>(t.owner>=0&&isDino(t.owner))?false:",
    "const canTrebAt=t=>(t.owner>=0&&(isDino(t.owner)||isMamm(t.owner)))?false:")
rep("const readyTrebs=pid=>(isMyth(pid)||isDino(pid))?[]:", "const readyTrebs=pid=>(isMyth(pid)||isDino(pid)||isMamm(pid))?[]:")
rep("  if(isDino(p.id)&&(B.treb||B.treb2)){ B.treb=0; B.trebDue=0; B.treb2=0; B.trebDue2=0; addLog('The Dinosaurs wreck the trebuchets they captured.',p.id); }",
    "  if((isDino(p.id)||isMamm(p.id))&&(B.treb||B.treb2)){ B.treb=0; B.trebDue=0; B.treb2=0; B.trebDue2=0; addLog(`The ${FACTIONS[p.faction].name} wreck the trebuchets they captured.`,p.id); }")
rep("const matUses=fid=>listAnd(fid==='dinos'?['barracks','barracks upgrades','walls']:['forts','barracks','barracks upgrades','walls','trebuchets'].concat(fid==='mammals'?['Watering Holes']:[]));",
    "const matUses=fid=>listAnd(fid==='dinos'?['barracks','barracks upgrades','walls']:fid==='mammals'?['forts','barracks','barracks upgrades','walls','Watering Holes']:['forts','barracks','barracks upgrades','walls','trebuchets']);")
# the computer: no forts built just to hold a trebuchet
rep("  if(opts&&opts.treb&&aiTrebSite(pid)==null&&matReach(pid,0)>=costOf('fort',opts.lvl)+TREB_COST){",
    "  if(opts&&opts.treb&&!isMamm(pid)&&aiTrebSite(pid)==null&&matReach(pid,0)>=costOf('fort',opts.lvl)+TREB_COST){")
rep("  if(opts.treb&&aiTrebSite(pid)==null&&matReach(pid,opts.keep||0)>=costOf('fort',lvl)+TREB_COST){",
    "  if(opts.treb&&!isMamm(pid)&&aiTrebSite(pid)==null&&matReach(pid,opts.keep||0)>=costOf('fort',lvl)+TREB_COST){")

# ---- Foraging Grounds ----
rep("const canTrebAt=t=>", """// the Mammals' Foraging Grounds (Ethan, 2026-12-21): bought once at the home castle in Advancements for 15 gold; then
// 1 material at the start of every turn for every 3 hexes they hold (the name is Claude's placeholder)
const FORAGE_COST=15, FORAGE_PER=3;
const forageMat=pid=>(isMamm(pid)&&S.players[pid].forage)?Math.floor(S.tiles.filter(t=>t.owner===pid).length/FORAGE_PER):0;
function doForage(pid){ const p=S.players[pid], h=S.tiles[S.homes[pid]];
  if(!isMamm(pid)||p.forage||!h||h.owner!==pid||p.gold<FORAGE_COST) return false;
  p.gold-=FORAGE_COST; p.forage=true; addLog(`${poss(pid)} Foraging Grounds are open: 1 material every turn for every ${FORAGE_PER} hexes ${pid===0?'you hold':'they hold'}.`,pid); return true; }
const canTrebAt=t=>""")
rep("  const tm=inc.castles*TUSK_M[tuskLv(p.id)]; if(tm) p.mat=matOf(p.id)+tm;",
    "  const tm=inc.castles*TUSK_M[tuskLv(p.id)]+forageMat(p.id); if(tm) p.mat=matOf(p.id)+tm;   // + Foraging Grounds (Mammals)")
rep("  else if(kind==='volc') doVolcano(0);\n", "  else if(kind==='volc') doVolcano(0);\n  else if(kind==='forage') doForage(0);\n")
# the round buttons in Advancements: at the Mammals' home castle the trebuchet's place goes to Foraging Grounds; elsewhere it goes
rep("""    if(isDino(0)&&isHomeCastle(t)&&t.owner===0&&dk(0,'hunt','advance')>=3) opts.push({k:'armor',""",
    """    if(isMamm(0)){ if(isHomeCastle(t)&&t.owner===0) opts[1]={k:'forage', img:ART.castle_mammals.uri, sm:true, name:'Foraging', can:!me.forage&&me.gold>=FORAGE_COST, note:me.forage?'Open':`${FORAGE_COST} gold`,
        label:me.forage?'Foraging Grounds: already open':`Foraging Grounds for ${FORAGE_COST} gold: 1 material every turn for every ${FORAGE_PER} hexes you hold`};
      else opts.splice(1,1); }   // the Mammals build no trebuchets
    if(isDino(0)&&isHomeCastle(t)&&t.owner===0&&dk(0,'hunt','advance')>=3) opts.push({k:'armor',""")
# the computer buys it in Advancements
rep("  const ts=aiTrebSite(pid); if(ts!=null&&aiMat(pid,trebPrice(S.tiles[ts]))&&doStartTreb(pid,ts,lvl)) ids.push(ts);",
    "  if(isMamm(pid)&&!p.forage&&p.gold>=FORAGE_COST+(aiSmart(pid)?4:10)&&doForage(pid)) ids.push(S.homes[pid]);   // Foraging Grounds\n"
    "  const ts=aiTrebSite(pid); if(ts!=null&&aiMat(pid,trebPrice(S.tiles[ts]))&&doStartTreb(pid,ts,lvl)) ids.push(ts);")
# the top bar shows the materials a turn
rep("""<span class="px px-mat" aria-hidden="true"></span><span><b>${matOf(0)}</b><small>materials</small></span></button>""",
    """<span class="px px-mat" aria-hidden="true"></span><span><b>${matOf(0)}</b><small>materials${forageMat(0)?` · +${forageMat(0)} a turn`:''}</small></span></button>""")

# ---- texts ----
rep("  if(a==='advance') return `Do as many as you can afford, all paid in materials:",
    "  if(a==='advance'&&isMamm(pid)) return `Do as many as you can afford: upgrade a barracks (${BARRACKS_UP.join(', ')} materials for levels 1 to 3${lvl>=1?', your first level 1 free':''})${WALLS_ON?', build walls (materials)':''}, and once, at your home castle, open the Foraging Grounds (${FORAGE_COST} gold): 1 material every turn for every ${FORAGE_PER} hexes you hold`;\n"
    "  if(a==='advance') return `Do as many as you can afford, all paid in materials:")
rep("""    else h+=matRow()+`<p class="hint">Tap one of your hexes to upgrade a barracks <span class="px px-barracks" aria-hidden="true"></span> (${BARRACKS_UP.join(' / ')} materials), start a trebuchet""",
    """    else if(isMamm(0)) h+=matRow()+`<p class="hint">Tap one of your hexes to upgrade a barracks <span class="px px-barracks" aria-hidden="true"></span> (${BARRACKS_UP.join(' / ')} materials)${WALLS_ON?` or build walls (${matTxt(wc)} each)`:''}. ${S.players[0].forage?`Your Foraging Grounds bring ${matTxt(forageMat(0))} a turn.`:`Tap your home castle to open the Foraging Grounds (${FORAGE_COST} gold): 1 material every turn for every ${FORAGE_PER} hexes you hold.`}</p>`;
    else h+=matRow()+`<p class="hint">Tap one of your hexes to upgrade a barracks <span class="px px-barracks" aria-hidden="true"></span> (${BARRACKS_UP.join(' / ')} materials), start a trebuchet""")
rep("""        +(isDino(0)?'':`<li><span class="px px-${trebIc(0)}" aria-hidden="t""", """        +(isDino(0)||isMamm(0)?'':`<li><span class="px px-${trebIc(0)}" aria-hidden="t""")
rep(":k==='advance'?(isDino(0)?'Barracks, guards, volcano, walls':'Barracks, trebuchets, walls'):'Train units';",
    ":k==='advance'?(isDino(0)?'Barracks, guards, volcano, walls':isMamm(0)?'Barracks, walls, foraging':'Barracks, trebuchets, walls'):'Train units';")
rep("""    <li><b>Advancements.</b> ${isDino(0)?dinoSpecialsHtml()+'\\n      ':''}${isDino(0)?'':`""",
    """    <li><b>Advancements.</b> ${isDino(0)?dinoSpecialsHtml()+'\\n      ':''}${isMamm(0)?`<b>Foraging Grounds</b>: once, at your home castle, for ${FORAGE_COST} gold; then 1 material at the start of every turn for every ${FORAGE_PER} hexes you hold. The Mammals build no trebuchets.\\n      `:''}${isDino(0)||isMamm(0)?'':`""")
rep("""    lack:'No markets, and single units are weaker than the Dinosaurs\\' giants.',""",
    """    lack:'No markets or trebuchets, and single units are weaker than the Dinosaurs\\' giants.',""")
rep("""  mammals:()=>'The land: +1 gold for every 2 hexes you hold, on top of your castles. No markets.',""",
    """  mammals:()=>`The land: +1 gold for every 2 hexes you hold, on top of your castles. No markets. Open the Foraging Grounds at your home castle (${FORAGE_COST} gold, once) for 1 material every turn for every ${FORAGE_PER} hexes you hold.`,""")
rep("""${fid==='mammals'?`<h3>Watering Hole</h3><p>${BUILD_INFO.wh.desc}. It costs ${matTxt(WH_COST)} and can go up in any Build.</p>`:''}""",
    """${fid==='mammals'?`<h3>Watering Hole</h3><p>${BUILD_INFO.wh.desc}. It costs ${matTxt(WH_COST)} and can go up in any Build.</p><h3>Foraging Grounds</h3><p>In Advancements, tap your home castle: ${FORAGE_COST} gold, once, then 1 material at the start of every turn for every ${FORAGE_PER} hexes you hold. The Mammals build no trebuchets.</p>`:''}""")
open(p, 'w', encoding='utf8').write(s)
print('ok')
