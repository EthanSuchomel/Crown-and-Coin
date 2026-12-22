# Mage lightning hits more enemies as the Mages level up (Ethan, 2026-12-21: "make the mages damage radius also upgrade with
# the upgrades? Start it out at 10 then 15 than 20"): up to 10 enemies at level 0, 15 at level 1, 20 at level 2, 20 at level 3.
# The texts also get the damage the code really does (2, 3, 4, 5 by level; they said 5 to 7).
# usage: patch_mage_chain.py arena.html index.html (then re-embed)
import sys
a, i = sys.argv[1], sys.argv[2]
def edit(p, pairs):
    s = open(p, encoding='utf8').read()
    for old, new in pairs:
        if s.count(old) != 1: raise SystemExit(f'{p}: found {s.count(old)}x: {old[:70]}')
        s = s.replace(old, new)
    open(p, 'w', encoding='utf8').write(s)
edit(a, [
 ("[['mage0',30,2,.2],['mage1',45,3,.3],['mage2',60,4,.4],['mage3',90,5,.5]].forEach(([k,r,d,c])=>{ TYPES[k]={...TYPES.mage,label:'Mage',range:r,dmg:d,morph:{...TYPES.mage.morph,chance:c},hidden:true,maxN:3}; ORDER.push(k); });",
  "[['mage0',30,2,.2,10],['mage1',45,3,.3,15],['mage2',60,4,.4,20],['mage3',90,5,.5,20]].forEach(([k,r,d,c,n])=>{ TYPES[k]={...TYPES.mage,label:'Mage',range:r,dmg:d,morph:{...TYPES.mage.morph,chance:c},lightning:{...TYPES.mage.lightning,n},hidden:true,maxN:3}; ORDER.push(k); });   // n: enemies one bolt can hit, by level (Ethan, 2026-12-21: 10, 15, 20)"),
 ("const MLV=[2,2], MLV_NOTE=['Lightning: a quarter of the field, 5 damage · Minotaurs 20%','Half the field, 6 damage · Minotaurs 30%','Three quarters, 7 damage · Minotaurs 40%','Whole field, 7 damage · Minotaurs 50%'];",
  "const MLV=[2,2], MLV_NOTE=['Lightning: a quarter of the field, 2 damage, up to 10 enemies · Minotaurs 20%','Half the field, 3 damage, up to 15 enemies · Minotaurs 30%','Three quarters, 4 damage, up to 20 enemies · Minotaurs 40%','Whole field, 5 damage, up to 20 enemies · Minotaurs 50%'];"),
 ("<td>Chain lightning: 5 to 7 (by Mage level) to up to 20 enemies at once.", "<td>Chain lightning: 2 to 5 damage (by Mage level) to up to 10, 15 or 20 enemies at once (10 at level 0, 15 at level 1, 20 at levels 2 and 3)."),
 ("By Mage level: a quarter of the field (5 damage), half (6), three quarters (7), the whole field (7).", "By Mage level: a quarter of the field (2 damage), half (3), three quarters (4), the whole field (5)."),
])
edit(i, [
 ("mage0:   {name:'Mage',hp:15,dmg:2,rate:3,cost:15,rank:2,rng:true,aa:true,multi:8,", "mage0:   {name:'Mage',hp:15,dmg:2,rate:3,cost:15,rank:2,rng:true,aa:true,multi:4,"),
 ("mage1:   {name:'Mage (level 1)',hp:15,dmg:3,rate:3,cost:17,rank:2,rng:true,aa:true,multi:8,", "mage1:   {name:'Mage (level 1)',hp:15,dmg:3,rate:3,cost:17,rank:2,rng:true,aa:true,multi:6,"),
 ("mage0:'Chain lightning: 5 damage to up to 20 enemies, ground or air, jumping from one to the next; reaches a quarter of the field.",
  "mage0:'Chain lightning: 2 damage to up to 10 enemies, ground or air, jumping from one to the next; reaches a quarter of the field."),
 ("mage1:'Level 1: lightning reaches half the field and does 6',", "mage1:'Level 1: lightning reaches half the field, does 3 and hits up to 15 enemies',"),
 ("mage2:'Level 2: lightning reaches three quarters of the field and does 7',", "mage2:'Level 2: lightning reaches three quarters of the field, does 4 and hits up to 20 enemies',"),
 ("mage3:'Level 3: lightning reaches the whole field and does 7',", "mage3:'Level 3: lightning reaches the whole field, does 5 and hits up to 20 enemies',"),
 ("const MAGE_LV_NOTE=['Griffins, longer lightning, +1 damage','longer lightning, +1 damage',",
  "const MAGE_LV_NOTE=['Griffins, longer lightning that hits up to 15, +1 damage','longer lightning that hits up to 20, +1 damage',"),
 ("Each level also lengthens the Mage's lightning; a Mage keeps the level it was made at.",
  "Each level also lengthens the Mage's lightning and lets it hit more enemies (10, then 15, then 20); a Mage keeps the level it was made at."),
])
print('ok')
