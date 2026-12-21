# Bug (Ethan, 2026-12-20): "the robots attacked a castle and I defeated them but I still lost that castle".
# Since the battle transition (commit 6bf7e4c) the arena puts the attacker on the side its hex is on, on the board
# (fightTeam), but the board read the arena's result with the old faction-based sides (arenaTeam). When the two
# differed, the survivors were swapped: the defenders' win counted as the attackers' win, and each side's losses
# were taken from the other. The board now reads the result with the same sides the arena was set up with.
import sys
p='index.html'; s=open(p).read()
def rep(a,b):
    global s
    if s.count(a)!=1: sys.exit('not found: '+a[:70])
    s=s.replace(a,b)
rep("""    const tA=arenaTeam(A.owner,prev), tD=1-tA, defStart=defArmy(B);""",
"""    const tA=ar.tA!=null?ar.tA:arenaTeam(A.owner,prev), tD=1-tA, defStart=defArmy(B);   // the attacker's side in the arena (the side it was set up on)""")
rep("""  const r=executeMove(f.from,f.to,f.sel,f.lvl,out);""",
"""  const r=executeMove(f.from,f.to,f.sel,f.lvl,out?{...out,tA:fightTeam(f)}:out);   // read the result with the sides the arena used""")
open(p,'w').write(s); print('ok')
