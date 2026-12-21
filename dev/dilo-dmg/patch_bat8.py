# Bat 8 health (was 5), Ethan 2026-12-21. usage: patch_bat8.py arena.html index.html (then re-embed)
import sys
a, i = sys.argv[1], sys.argv[2]
def edit(p, pairs):
    s = open(p, encoding='utf8').read()
    for old, new in pairs:
        if s.count(old) != 1: raise SystemExit(f'{p}: found {s.count(old)}x: {old[:70]}')
        s = s.replace(old, new)
    open(p, 'w', encoding='utf8').write(s)
edit(a, [("bat:{label:'Bat',faction:'Mammals',cost:2,slot:0.5,hp:5,", "bat:{label:'Bat',faction:'Mammals',cost:2,slot:0.5,hp:8,"),
         ("<tr><td>Bat</td><td>2 gold</td><td>5</td>", "<tr><td>Bat</td><td>2 gold</td><td>8</td>")])
edit(i, [("bat:    {name:'Bat',hp:5,", "bat:    {name:'Bat',hp:8,")])
print('ok')
