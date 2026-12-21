# Palaeoloxodon 100 health (was 80), Ethan 2026-12-21. usage: patch_pala100.py arena.html index.html (then re-embed)
import sys
a, i = sys.argv[1], sys.argv[2]
def edit(p, pairs):
    s = open(p, encoding='utf8').read()
    for old, new in pairs:
        if s.count(old) != 1: raise SystemExit(f'{p}: found {s.count(old)}x: {old[:70]}')
        s = s.replace(old, new)
    open(p, 'w', encoding='utf8').write(s)
edit(a, [("eleph:{label:'Palaeoloxodon',faction:'Mammals',heavy:true,cost:50,hp:80,", "eleph:{label:'Palaeoloxodon',faction:'Mammals',heavy:true,cost:50,hp:100,"),
         ("<tr><td>Palaeoloxodon</td><td>50 gold</td><td>80</td>", "<tr><td>Palaeoloxodon</td><td>50 gold</td><td>100</td>")])
edit(i, [("eleph:  {name:'Palaeoloxodon',hp:80,", "eleph:  {name:'Palaeoloxodon',hp:100,")])
print('ok')
