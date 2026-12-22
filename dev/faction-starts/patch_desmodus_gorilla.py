# Ethan, 2026-12-21 night. python3 patch_desmodus_gorilla.py index.html arena.html (then dev/arena-preload/embed.py)
#  Desmodus: dives at the enemy's shooters first (it went after melee units first), and heals 5 health for every unit it
#  kills, up to its full health ("a little bit of health"; 5 is Claude's pick).
#  Gorilla: 3 gold, the same as a Pachycephalosaurus (was 4).
import sys
p, ap = sys.argv[1], sys.argv[2]
s = open(p, encoding='utf8').read()
a = open(ap, encoding='utf8').read()

def rep(old, new, n=1, which='s'):
    global s, a
    t = s if which == 's' else a
    c = t.count(old)
    assert c == n, (which, c, old[:90])
    t = t.replace(old, new)
    if which == 's': s = t
    else: a = t

DRAIN = 5
# ---- the arena ----
rep("hitKey:'air',armor:{},\n        flying:true,antiAir:true,rank:1,preferMelee:true,lungeDur:.6,strikeAt:.3,flap:2.1,flapN:16,",
    f"hitKey:'air',armor:{{}},\n        flying:true,antiAir:true,rank:1,preferRanged:true,drain:{DRAIN},lungeDur:.6,strikeAt:.3,flap:2.1,flapN:16,", which='a')
rep("  if(f.T.preferMelee) return (!o.T.ranged&&!o.T.flying)?1:0;          // ground melee units first\n",
    "  if(f.T.preferRanged) return o.T.ranged?1:0;                         // Desmodus: dives at the shooters first (Ethan, 2026-12-21)\n"
    "  if(f.T.preferMelee) return (!o.T.ranged&&!o.T.flying)?1:0;          // ground melee units first\n", which='a')
rep("  if(t.hp===0){ t.dead=true; t.el.classList.add('down'); t.target=null; if(t.beamOn) clearBeam(t); }\n",
    "  if(t.hp===0){ t.dead=true; t.el.classList.add('down'); t.target=null; if(t.beamOn) clearBeam(t);\n"
    "    if(att&&att.T&&att.T.drain&&!att.dead&&att.hp>0) att.hp=Math.min(unitHp(att.team,att.key),att.hp+att.T.drain); }   // Desmodus: drinks 5 health back from every unit it kills\n", which='a')
rep("ape:{label:'Gorilla',faction:'Mammals',cost:4,", "ape:{label:'Gorilla',faction:'Mammals',cost:3,", which='a')
rep("<tr><td>Gorilla</td><td>4 gold</td>", "<tr><td>Gorilla</td><td>3 gold</td>", which='a')
rep("<tr><td>Desmodus</td><td>20 gold</td><td>35</td><td>15</td><td>1.0s</td><td>115%</td><td>Melee, flying</td><td>Yes</td></tr>",
    f"<tr><td>Desmodus</td><td>20 gold</td><td>35 (+{DRAIN} for every unit it kills, up to 35)</td><td>15</td><td>1.0s</td><td>115%</td><td>Melee, flying</td><td>Yes</td></tr>", which='a')
rep("The Desmodus goes after melee units first.", f"The Desmodus dives at the enemy's shooters first, and drinks {DRAIN} health back from every unit it kills (up to its full health).", which='a')

# ---- Crown & Coin's board ----
rep("  ape:    {name:'Gorilla',hp:14,dmg:3,rate:1.0,cost:4,", "  ape:    {name:'Gorilla',hp:14,dmg:3,rate:1.0,cost:3,")
rep("  gbat:   {name:'Desmodus',hp:35,dmg:15,rate:1.0,cost:20,rank:1,air:true,aa:true,hk:'air',mammal:true},",
    f"  gbat:   {{name:'Desmodus',hp:35,dmg:15,rate:1.0,cost:20,rank:1,air:true,aa:true,hk:'air',mammal:true,dive:true,drain:{DRAIN}}},   // dives at shooters first; heals per kill (2026-12-21)")
rep("  gbat:'Giant vampire bat. Flyer that hits flyers too. Goes after melee units first',",
    f"  gbat:'Giant vampire bat. Flyer that hits flyers too. Dives at the enemy\\'s shooters first, and drinks {DRAIN} health back from every unit it kills',")
# board battles: the Desmodus hits shooters first, and heals for what it kills
rep("  const out={dmg:{},wall:0,any:false,recoil:{}};   // recoil: damage back on this side's own units (Porcupine quills)",
    "  const out={dmg:{},wall:0,any:false,recoil:{},heal:{}};   // recoil: damage back on this side's own units (Porcupine quills); heal: the Desmodus' drink")
rep("    if(!melee&&wallLeft>0) order.push('wall');\n",
    "    if(!melee&&wallLeft>0) order.push('wall');\n"
    "    if(w.dive) order.sort((x,y)=>((x!=='wall'&&x!=='shield'&&UNIT_STATS[x].rng)?0:1)-((y!=='wall'&&y!=='shield'&&UNIT_STATS[y].rng)?0:1));   // Desmodus: shooters first\n")
rep("      out.dmg[tk]=(out.dmg[tk]||0)+dd; left[tk]-=dd; time-=use;\n",
    "      out.dmg[tk]=(out.dmg[tk]||0)+dd; left[tk]-=dd; time-=use;\n"
    "      if(w.drain&&dd>0) out.heal[w.key]=(out.heal[w.key]||0)+dd/T.hp*w.drain;   // Desmodus: health back for each unit it kills\n")
rep("    apply(D,hitsOnD.dmg); apply(A,hitsOnA.dmg);\n",
    "    apply(D,hitsOnD.dmg); apply(A,hitsOnA.dmg);\n"
    "    for(const [s1,h] of [[A,hitsOnD.heal],[D,hitsOnA.heal]]) for(const k in (h||{})) if(s1[k]&&s1[k].n>0) s1[k].w=Math.max(0,s1[k].w-h[k]);   // the Desmodus' drink\n")
open(p, 'w', encoding='utf8').write(s)
open(ap, 'w', encoding='utf8').write(a)
print('ok')
