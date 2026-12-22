# Ethan, 2026-12-21: more gold for the side that moves second (2 players). Tested 12, 16 and 20 (dev/faction-starts/README):
# 12 gold (5 magic for the Mythical) evens the first and second seat. 3 players keep their 6/12 gold (2/5 magic).
import sys
p=sys.argv[1]; s=open(p,encoding='utf8').read()
def rep(a,b):
    global s; assert s.count(a)==1,a[:80]; s=s.replace(a,b)
rep("const SECOND_PLAYER_GOLD=8;      // offsets the first-move advantage (computer vs computer with card upgrades: about 50/50)",
    "const SECOND_PLAYER_GOLD=12;     // offsets the first-move advantage (Ethan, 2026-12-21: 12, was 8; computer vs computer about 50/50 again)")
rep("const catchUp=(i,base,np)=>np>2?Math.round(base*.75*i):(i===1?base:0);",
    "const catchUp=(i,base,np)=>np>2?Math.round((base===SECOND_PLAYER_GOLD?8:base===MYTH.secondMagic?3:base)*.75*i):(i===1?base:0);   // 3 players keep 6/12 gold (2/5 magic)")
rep("minionPack:2, secondMagic:3, guards:1", "minionPack:2, secondMagic:5, guards:1")
open(p,'w',encoding='utf8').write(s); print('ok')
