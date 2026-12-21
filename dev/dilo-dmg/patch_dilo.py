# Dilophosaurus damage 5 (was 2), Ethan 2026-12-21: "Can you adjust the dilo damage to 5 please".
# usage: patch_dilo.py arena.html index.html   (index.html: the board's unit table; re-embed the arena afterwards)
import sys
a, i = sys.argv[1], sys.argv[2]
def edit(p, pairs):
    s = open(p, encoding='utf8').read()
    for old, new in pairs:
        if s.count(old) != 1: raise SystemExit(f'{p}: found {s.count(old)}x: {old[:70]}')
        s = s.replace(old, new)
    open(p, 'w', encoding='utf8').write(s)
edit(a, [("dilo:{label:'Dilophosaurus',cost:8,hp:15,dmg:2,rate:0.6,", "dilo:{label:'Dilophosaurus',cost:8,hp:15,dmg:5,rate:0.6,"),
         ("<tr><td>Dilophosaurus</td><td>8 gold</td><td>15</td><td>2 (venom spit;", "<tr><td>Dilophosaurus</td><td>8 gold</td><td>15</td><td>5 (venom spit;")])
edit(i, [("dilo:   {name:'Dilophosaurus',hp:15,dmg:2,rate:0.6,", "dilo:   {name:'Dilophosaurus',hp:15,dmg:5,rate:0.6,")])
print('ok')
