# Rhino 30 health (was 28), Ethan 2026-12-21. usage: patch_rhino30.py arena.html index.html (then re-embed)
import sys
a, i = sys.argv[1], sys.argv[2]
def edit(p, pairs):
    s = open(p, encoding='utf8').read()
    for old, new in pairs:
        if s.count(old) != 1: raise SystemExit(f'{p}: found {s.count(old)}x: {old[:70]}')
        s = s.replace(old, new)
    open(p, 'w', encoding='utf8').write(s)
edit(a, [("fieldFirst:true,cost:15,hp:28,dmg:12,rate:1.2,", "fieldFirst:true,cost:15,hp:30,dmg:12,rate:1.2,"),
         ("<tr><td>Rhino</td><td>15 gold</td><td>28</td>", "<tr><td>Rhino</td><td>15 gold</td><td>30</td>")])
edit(i, [("rhino:  {name:'Rhino',hp:28,", "rhino:  {name:'Rhino',hp:30,")])
print('ok')
