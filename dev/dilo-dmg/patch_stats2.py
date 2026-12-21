# Ethan, 2026-12-21 (after Dilophosaurus 5): "Actually no to 3 please" (Dilophosaurus damage 3),
# "Can you change the robot archer to 1 damage per lazer", "Can you change the price of the robot longbow to 28 gold".
# usage: patch_stats2.py arena.html index.html   (then re-embed the arena into index.html)
import sys
a, i = sys.argv[1], sys.argv[2]
def edit(p, pairs):
    s = open(p, encoding='utf8').read()
    for old, new in pairs:
        if s.count(old) != 1: raise SystemExit(f'{p}: found {s.count(old)}x: {old[:70]}')
        s = s.replace(old, new)
    open(p, 'w', encoding='utf8').write(s)
edit(a, [("dilo:{label:'Dilophosaurus',cost:8,hp:15,dmg:5,rate:0.6,", "dilo:{label:'Dilophosaurus',cost:8,hp:15,dmg:3,rate:0.6,"),
         ("<tr><td>Dilophosaurus</td><td>8 gold</td><td>15</td><td>5 (venom spit;", "<tr><td>Dilophosaurus</td><td>8 gold</td><td>15</td><td>3 (venom spit;"),
         ("rarch:{label:'Robot Archer',faction:'Robots',cost:4,hp:6,dmg:2,rate:1,", "rarch:{label:'Robot Archer',faction:'Robots',cost:4,hp:6,dmg:1,rate:1,"),
         ("<tr><td>Robot Archer</td><td>4 gold</td><td>6</td><td>2 per laser, 2 lasers per shot</td>", "<tr><td>Robot Archer</td><td>4 gold</td><td>6</td><td>1 per laser, 2 lasers per shot</td>"),
         ("rlong:{label:'Robot Longbow',faction:'Robots',retargetNoDmg:true,cost:10,", "rlong:{label:'Robot Longbow',faction:'Robots',retargetNoDmg:true,cost:28,"),
         ("<tr><td>Robot Longbow</td><td>10 gold</td>", "<tr><td>Robot Longbow</td><td>28 gold</td>")])
edit(i, [("dilo:   {name:'Dilophosaurus',hp:15,dmg:5,rate:0.6,", "dilo:   {name:'Dilophosaurus',hp:15,dmg:3,rate:0.6,"),
         ("rarch:  {name:'Robot Archer',hp:6,dmg:2,rate:1.3,cost:4,", "rarch:  {name:'Robot Archer',hp:6,dmg:1,rate:1.3,cost:4,"),
         ("rlong:  {name:'Robot Longbow',hp:22,dmg:4,rate:2.2,cost:10,", "rlong:  {name:'Robot Longbow',hp:22,dmg:4,rate:2.2,cost:28,")])
print('ok')
