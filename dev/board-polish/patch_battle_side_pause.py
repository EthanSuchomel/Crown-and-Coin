# Battle transition, round 4 (Ethan, 2026-12-20): "If the camera doesnt need to turn dont have it turn also there should be
# a little pause once the arena is in full view".
#  - The attacker stands on the arena side its hex is on, on the board (left hex = Blue/left). So two hexes side by side
#    need no turn at all, and a diagonal pair needs only a 60-degree turn (never 120 or 180).
#  - A local battle waits in formation until the arena has opened fully, holds for a moment, then starts ('wait' in setup,
#    then a 'go' message). Online, the host's 'go' waits for the same moment.
import sys
def rep(s,a,b,n=1):
    assert s.count(a)==n,(a[:90],s.count(a)); return s.replace(a,b)
A=open('arena.html',encoding='utf-8').read()
A=rep(A,"if(m.role==='local'||emb.goWait) embGo(); else overlay('embwait','Waiting for both armies…');",
        "if((m.role==='local'&&!m.wait)||emb.goWait) embGo(); else if(!m.wait) overlay('embwait','Waiting for both armies…');")
open('arena.html','w',encoding='utf-8').write(A)
s=open('index.html',encoding='utf-8').read()
s=rep(s,"const arenaMap=(t,w)=>","""// which side of the arena the attacker stands on in a fight: the side its hex is on, on the board, so the camera turns as
// little as it can on the way in (none for hexes side by side). The arena draws either side holding the field.
function fightTeam(f){
  if(f&&f.from!=null&&f.to!=null&&S.tiles[f.from]&&S.tiles[f.to]){ const a=hexCenter(f.from), b=hexCenter(f.to); if(Math.abs(b[0]-a[0])>.01) return b[0]>a[0]?0:1; }
  return f?arenaTeam(f.att,f.def):0; }
const arenaMap=(t,w)=>""")
s=rep(s,"const tA=arenaTeam(f.att,f.def), L=tA===0?f.from:f.to","const tA=fightTeam(f), L=tA===0?f.from:f.to")
s=rep(s,"const tA=arenaTeam(f.att,f.def), me=f.def===0?1-tA:tA, armies=[{},{}]","const tA=fightTeam(f), me=f.def===0?1-tA:tA, armies=[{},{}]")
s=rep(s,"const tA=arenaTeam(f.att,f.def), tD=1-tA, n=a=>cnt(a||{});","const tA=fightTeam(f), tD=1-tA, n=a=>cnt(a||{});")
s=rep(s,"const role=solo?'local':'host', tA=arenaTeam(f.att,f.def);","const role=solo?'local':'host', tA=fightTeam(f);")
s=rep(s,"team:S.fight?1-arenaTeam(S.fight.att,S.fight.def):1-arenaTeam(0)","team:S.fight?1-fightTeam(S.fight):1-arenaTeam(0)")
# the pause
s=rep(s,"const WAR_T={in:2300, dive:2000, open:1050, close:800, out:1900};",
        "const WAR_T={in:2300, dive:2000, open:1050, close:800, out:1900, hold:1000};   // hold: the arena in full view, armies still, before the battle starts\nlet WAR_GATE=Promise.resolve();")
s=rep(s,"""    arenaPost({cc:'setup',role,me,ai:hooks.ai||(role==='local'?[1-me]:[]),lvl:aiLv(aiSide!=null?aiSide:Math.max(0,S.players.findIndex(p=>p.ai))),map:f.map,hold:1-tA,seed:f.seed,armies,factions,title:MAP_TITLE[f.map]||'Battle',sub,cols,mods});
    if(hooks.started) hooks.started();
    warOpen(f);""","""    const wait=!!WAR&&!reducedMotion();   // the armies stand still until the arena has opened and held a moment
    arenaPost({cc:'setup',role,me,ai:hooks.ai||(role==='local'?[1-me]:[]),lvl:aiLv(aiSide!=null?aiSide:Math.max(0,S.players.findIndex(p=>p.ai))),map:f.map,hold:1-tA,seed:f.seed,armies,factions,title:MAP_TITLE[f.map]||'Battle',sub,cols,mods,wait:wait&&role==='local'});
    WAR_GATE=wait?warOpen(f).then(()=>new Promise(r=>setTimeout(r,WAR_T.hold))):(warOpen(f),Promise.resolve());
    if(wait&&role==='local') WAR_GATE.then(()=>{ if(AR.onMsg) arenaPost({cc:'go'}); });
    if(hooks.started) hooks.started();""")
s=rep(s,"function hostGo(){ if(NF.go||!NF.setup) return; NF.go=true; arenaPost({cc:'go'}); }",
        "function hostGo(){ if(NF.go||!NF.setup) return; NF.go=true; WAR_GATE.then(()=>{ if(AR.onMsg) arenaPost({cc:'go'}); }); }   // after the arena has opened and held")
open('index.html','w',encoding='utf-8').write(s)
print('ok')
