# Smaller Mammal bats in the arena (Ethan, 2026-12-21: "Can you make the bats for the mammals a little smaller?").
# Only the picture shrinks (artW, and artDx with it so it stays centred); the unit's space, speed and stats are unchanged.
#   Bat 80% (artW 6.722 -> 5.378), Desmodus 88% (9.512 -> 8.371), so the giant one stays clearly bigger.
# usage: patch_bats.py arena.html
import sys
p = sys.argv[1]; s = open(p, encoding='utf8').read()
for old, new in [("artW:6.722,artDx:0.178,artAR:0.66204", "artW:5.378,artDx:0.142,artAR:0.66204"),
                 ("artW:9.512,artDx:0.5256,artAR:0.94737", "artW:8.371,artDx:0.4625,artAR:0.94737")]:
    assert s.count(old) == 1, old; s = s.replace(old, new)
open(p, 'w', encoding='utf8').write(s); print('ok')
