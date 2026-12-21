# Put right the battles the side bug got wrong in a saved game (Ethan, 2026-12-20: "in the existing game I'm playing
# right now can you change that outcome to the proper one?"). The bug leaves a clear mark on the board: when the
# defenders won but the board gave the hex to the attackers, the defenders' survivors were moved onto the hex as the
# attackers' army (Pachycephalosaurus in a Robot castle). When a saved game is opened, any hex held by one side but
# garrisoned only by another side's units goes back to that side, the castle plunder is taken back, and a note says so.
import sys
p='index.html'; s=open(p).read()
def rep(a,b):
    global s
    if s.count(a)!=1: sys.exit('not found: '+a[:70])
    s=s.replace(a,b)
rep("""    S=s; _shapeKey=''; syncShape(true);
    if(S.play&&cardAction()==='fortify'&&!S.play.fx) S.play.fx={ph:'regroup',n:1,done:[],cur:null};   // saved before Fortify became a wild card
    return true;""","""    S=s; _shapeKey=''; syncShape(true);
    if(S.play&&cardAction()==='fortify'&&!S.play.fx) S.play.fx={ph:'regroup',n:1,done:[],cur:null};   // saved before Fortify became a wild card
    try{ REPAIRED=repairSideBug(); }catch(e){ REPAIRED=[]; }
    return true;""")
rep("""function load(){""","""// A battle the board read the wrong way round (fixed 2026-12-20, dev/fixes/fix_arena_sides.py) left the winners' survivors
// standing on the hex as the losers' army. Hexes like that go back to the side whose units are on them.
let REPAIRED=[];
function repairSideBug(){
  const fac={}; for(const f in UNITS) for(const g in UNITS[f]) for(const e of UNITS[f][g]) fac[e[0]]=f;
  fac.alamo='dinos'; for(const k of ['mage1','mage2','mage3']) fac[k]='mythical';
  const pidOf=f=>{ const ps=S.players.filter(p=>p.faction===f&&!p.out); return ps.length===1?ps[0].id:-1; };
  if(new Set(S.players.map(p=>p.faction)).size<S.players.length) return [];   // two sides of one faction: no way to tell
  const sides=t=>{ const o={}; for(const k in t.army||{}) if((t.army[k]|0)>0&&fac[k]) o[fac[k]]=(o[fac[k]]||0)+t.army[k]; return o; };
  const out=[];
  // 1) a hex the other side took in a battle, with only your units on it: the battle was yours, so it's yours
  S.tiles.forEach((t,i)=>{
    if(t.owner<0||!S.players[t.owner]||t.capBy!==t.owner) return;
    const sd=sides(t), fs=Object.keys(sd), own=S.players[t.owner].faction;
    if(fs.length!==1||fs[0]===own) return;
    const to=pidOf(fs[0]), was=t.owner; if(to<0) return;
    t.owner=to; t.ready={...t.army}; delete t.capT; delete t.capBy; t.braced=-1; syncT(t);
    let plunder=0; if(t.castle&&!isMyth(was)){ plunder=Math.min(CASTLE_PLUNDER,S.players[was].gold); S.players[was].gold-=plunder; }
    out.push({i,to,was,castle:!!t.castle,n:t.troops,plunder});
    const what=t.castle?'castle':'hex', u=`${t.troops} unit${t.troops===1?'':'s'}`;
    addLog(`Battle put right: ${to===0?`you won the battle for this ${what}, so it's yours again with your ${u}`:`the ${S.players[to].name} won the battle for this ${what}, so it's theirs again with their ${u}`}${plunder?` (the ${S.players[was].name} give back ${plunder} gold of plunder)`:''}.`,to);
  });
  // 2) a side's units that ended up in the other side's army (units that fled, read the wrong way round): back to their own hex next door
  S.tiles.forEach((t,i)=>{
    if(t.owner<0||!S.players[t.owner]) return;
    const own=S.players[t.owner].faction;
    for(const k of Object.keys(t.army||{})){ const f=fac[k]; if(!f||f===own||(t.army[k]|0)<=0) continue;
      const to=pidOf(f), back=to<0?null:nbrs(i).map(j=>S.tiles[j]).filter(x=>x.owner===to).sort((a,b)=>b.troops-a.troops)[0];
      const n=t.army[k]; delete t.army[k]; if(t.ready) delete t.ready[k]; syncT(t);
      if(back){ back.army[k]=(back.army[k]||0)+n; back.ready=back.ready||{}; back.ready[k]=(back.ready[k]||0)+n; syncT(back); }
      out.push({i,to,moved:n}); }
  });
  if(out.length) checkCastles();
  return out;
}
function load(){""")
rep("""  else if(k==='continue'){ showScreen(null); render(); if(cur().ai&&!S.over) runAI(); }""",
"""  else if(k==='continue'){ showScreen(null); render(); if(cur().ai&&!S.over) runAI();
    const fx=REPAIRED.filter(r=>r.n!=null); REPAIRED=[];
    if(fx.length){ ui.flash=fx.map(r=>r.i); render(); }   // ring the hex that was put right
    if(fx.length) openInfo('A battle put right',fx.map(r=>`<p>${r.to===0?`You won the battle for this ${r.castle?'castle':'hex'}, so it's yours again`:`The ${S.players[r.to].name} won the battle for this ${r.castle?'castle':'hex'}, so it's theirs again`} with ${r.to===0?'your':'their'} ${r.n} surviving unit${r.n===1?'':'s'}${r.plunder?`, and the ${S.players[r.was].name} give back the ${r.plunder} gold they plundered`:''}.</p>`).join('')+'<p class="hint">A bug read some arena results the wrong way round. It\\'s fixed.</p>',[{label:'OK',primary:true}]); }""")
open(p,'w').write(s); print('ok')
