const {chromium}=require('playwright'); const path=require('path');
(async()=>{ const b=await chromium.launch(); const pg=await b.newPage(); await pg.goto('file://'+path.resolve(process.argv[2])); await pg.waitForTimeout(1000);
  const r=await pg.evaluate(()=>{ let uses=0, wins=0, spent=0, unl=0, games=0, unlockTurn=[]; const _u=mpUse, _e=mpEnd, _b=mpBuy;
    mpUse=(pid,id)=>{ const ok=_u(pid,id); if(ok) S.players[pid].mpN=(S.players[pid].mpN|0)+1; return ok; }; mpBuy=pid=>{ const ok=_b(pid); if(ok) S.players[pid].mpT=S.turn; return ok; };
    mpEnd=res=>{ const q=r=>S.players[r]; if(res.mpA&&isRobo(res.att)){ q(res.att).mpB=(q(res.att).mpB|0)+1; if(res.won) q(res.att).mpW=(q(res.att).mpW|0)+1; } if(res.mpD&&isRobo(res.defOwner)){ q(res.defOwner).mpB=(q(res.defOwner).mpB|0)+1; if(!res.won) q(res.defOwner).mpW=(q(res.defOwner).mpW|0)+1; } return _e(res); };
    for(const o of ['dinos','mammals','mythical']) for(const seat of [0,1]) for(let g=0;g<10;g++){ games++;
      const facs=seat?[o,'robots']:['robots',o]; newGame(facs[0],{opp:facs[1],quiet:true}); S.players[0].ai=true; S.players.forEach(p=>p.diff='medium');
      while(!S.over&&S.turn<=40){ const pid=S.current, cid=aiChooseCard(pid); S.play={card:cid,step:0}; for(const ev of aiCardGen(pid,cid)){} if(S.over) break; rotateCards(pid); advanceTurn(); if(S.over) break; beginTurn(); }
      const R=S.players.find(p=>p.faction==='robots'); if(R.mpT){ unl++; unlockTurn.push(R.mpT); } uses+=R.mpN|0; spent+=R.mpB|0; wins+=R.mpW|0; }
    return {games,unlocked:unl,avgUnlockRound:unlockTurn.reduce((a,b)=>a+b,0)/Math.max(1,unlockTurn.length),uses,battlesWithPower:spent,wonWithPower:wins}; });
  console.log(JSON.stringify(r)); await b.close(); })();
