# Ethan's changes to the starts (2026-12-21 evening). python3 patch_starts2.py index.html (after patch_starts.py)
#  Mammals: 1 gold for every 2 hexes (back from 1 a hex). Dinosaurs: the home castle hatches 1 Pachycephalosaurus on each
#  of their first 5 turns (was 2 every turn). Robots: the starting factory has its barracks. Mythical: start with a Life Tree.
import sys
p = sys.argv[1]
s = open(p, encoding='utf8').read()

def rep(old, new, n=1):
    global s
    c = s.count(old)
    assert c == n, (c, old[:90])
    s = s.replace(old, new)

rep("// The Mammals earn by the land: gold for every hex they hold.\n",
    "// The Mammals earn by the land: 1 gold for every 2 hexes they hold (Ethan, 2026-12-21 evening: back from 1 a hex).\n")
rep("const LAND_GOLD=1;             // the Mammals: gold for every hex they hold (everyone else: 1 for every 2)\n", "")
rep("const HOME_HATCH=2;            // the Dinosaurs' home castle hatches 2 Pachycephalosaurus every turn, from their second turn\n",
    "const HOME_HATCH=1, HATCH_TURNS=5;   // the Dinosaurs' home castle hatches 1 Pachycephalosaurus on each of their first 5 turns (Ethan, 2026-12-21)\n")
rep("  mammals:()=>`The land: +${LAND_GOLD} gold for every hex you hold, on top of your castles. No markets.`,",
    "  mammals:()=>'The land: +1 gold for every 2 hexes you hold, on top of your castles. No markets.',")
rep("const START_TXT={dinos:()=>`A Megaraptor and 2 Pachycephalosaurus. Your home castle hatches ${HOME_HATCH} more Pachycephalosaurus every turn, from your second turn.`,",
    "const START_TXT={dinos:()=>`A Megaraptor and 2 Pachycephalosaurus. Your home castle hatches 1 more Pachycephalosaurus on each of your first ${HATCH_TURNS} turns.`,")
rep("  robots:()=>'A Drone and 2 Brawlers, and a factory (a market) on a hex beside your home castle.',",
    "  robots:()=>'A Drone and 2 Brawlers, and a factory with its barracks on a hex beside your home castle.',")
rep("  mythical:()=>`A Mage, 2 Minotaurs, 3 Minions and ${MYTH.startMagic} magic.`};",
    "  mythical:()=>`A Mage, 2 Minotaurs, 3 Minions, ${MYTH.startMagic} magic and a Life Tree on a hex beside your Floating Castle.`};")
# the hatching: rounds 1 to 5, once a round
rep("""function homeHatch(p){ const h=S.tiles[S.homes[p.id]];
  if(p.hatch&&h&&h.owner===p.id){ addUnits(h,'galli',HOME_HATCH,true); addLog(`${poss(p.id)} home castle hatches ${HOME_HATCH} Pachycephalosaurus.`,p.id); }
  p.hatch=true; }""",
"""function homeHatch(p){ const h=S.tiles[S.homes[p.id]];
  if(S.turn<=HATCH_TURNS&&p.hatchT!==S.turn&&h&&h.owner===p.id){ p.hatchT=S.turn; addUnits(h,'galli',HOME_HATCH,true);
    addLog(`${poss(p.id)} home castle hatches a Pachycephalosaurus (${S.turn} of ${HATCH_TURNS}).`,p.id); } }""")
# a free hex beside the home castle, away from the enemy (open land first): the Robots' factory, the Mythical's Life Tree
rep("""    // the factory: on a free hex beside the home castle, on the side away from the enemy
    const foe=HOMES.filter((x,j)=>j!==i), far=t=>Math.min(...foe.map(x=>man(t.id,x)));
    const f=nbrs(h.id).map(j=>S.tiles[j]).filter(t=>t.terrain==='plain'&&!t.castle&&t.owner<0&&!t.bounty&&!t.crate&&!(t.troops>0)).sort((a,b)=>far(b)-far(a))[0];
    if(f){ f.owner=i; f.market=1; f.forest=false; f.fern=false; f.army={}; f.ready={}; syncT(f); }""",
"""    // the factory, with its barracks (Ethan, 2026-12-21 evening): on a free hex beside the home castle, away from the enemy
    const f=startSite(i); if(f){ f.owner=i; f.market=1; f.barracks=1; f.bk=0; f.army={}; f.ready={}; syncT(f); noteUnlock(i,'barracks',f); }""")
rep("// each faction's own start (the Mythical: mythSetup)\n",
"""// a free hex beside a home castle, away from the enemy, open land first: the Robots' factory, the Mythical's Life Tree
function startSite(i){ const foe=HOMES.filter((x,j)=>j!==i), far=t=>Math.min(...foe.map(x=>man(t.id,x))), rough=t=>t.forest||t.fern?1:0;
  const t=nbrs(HOMES[i]).map(j=>S.tiles[j]).filter(t=>t.terrain==='plain'&&!t.castle&&t.owner<0&&!t.bounty&&!t.crate&&!(t.troops>0)).sort((a,b)=>rough(a)-rough(b)||far(b)-far(a))[0];
  if(t){ t.forest=false; t.fern=false; } return t||null; }
// each faction's own start (the Mythical: mythSetup)
""")
rep("addUnits(S.tiles[HOMES[i]],'mage0',1,true); addUnits(S.tiles[HOMES[i]],'minotaur',2,true); addUnits(S.tiles[HOMES[i]],'minion',3,true);   // Ethan, 2026-12-21",
    "addUnits(S.tiles[HOMES[i]],'mage0',1,true); addUnits(S.tiles[HOMES[i]],'minotaur',2,true); addUnits(S.tiles[HOMES[i]],'minion',3,true);   // Ethan, 2026-12-21\n"
    "  { const t=startSite(i); if(t){ t.owner=i; t.tree=1; t.root=0; t.army={}; t.ready={}; syncT(t); } }   // and a Life Tree beside the castle (Ethan, 2026-12-21 evening)")
# income: the Mammals back to 1 for every 2 hexes
rep("  const land=isMamm(pid)?tiles*LAND_GOLD:Math.floor(tiles/2), m=modsOf(pid);   // the Mammals live off the land: gold for every hex",
    "  const land=Math.floor(tiles/2), m=modsOf(pid);")
rep("+${m.castleGold} per castle${isMamm(0)?` and +${LAND_GOLD} per hex you own`:noMkt(0)?' and +1 per 2 hexes you own':",
    "+${m.castleGold} per castle${noMkt(0)?' and +1 per 2 hexes you own':")
rep("""      <li><b>Start</b> with a Mage, 2 Minotaurs, 3 Minions and ${MYTH.startMagic} magic; the Floating Castle's magic starts on your second turn.</li>""",
    """      <li><b>Start</b> with a Mage, 2 Minotaurs, 3 Minions, ${MYTH.startMagic} magic and a Life Tree beside the castle; the magic starts coming in on your second turn.</li>""")
assert 'LAND_GOLD' not in s
open(p, 'w', encoding='utf8').write(s)
print('ok')
