# Desmodus 35 health (was 20), Ethan 2026-12-21. usage: patch_gbat35.py arena.html index.html (then re-embed)
import sys
a, i = sys.argv[1], sys.argv[2]
def edit(p, pairs):
    s = open(p, encoding='utf8').read()
    for old, new in pairs:
        if s.count(old) != 1: raise SystemExit(f'{p}: found {s.count(old)}x: {old[:70]}')
        s = s.replace(old, new)
    open(p, 'w', encoding='utf8').write(s)
edit(a, [("gbat:{label:'Desmodus',large:true,faction:'Mammals',cost:20,hp:20,", "gbat:{label:'Desmodus',large:true,faction:'Mammals',cost:20,hp:35,"),
         ("<tr><td>Desmodus</td><td>20 gold</td><td>20</td>", "<tr><td>Desmodus</td><td>20 gold</td><td>35</td>")])
edit(i, [("gbat:   {name:'Desmodus',hp:20,", "gbat:   {name:'Desmodus',hp:35,")])
print('ok')
