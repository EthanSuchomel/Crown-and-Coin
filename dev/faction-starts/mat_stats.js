const {chromium}=require('playwright'); const path=require('path'); const fs=require('fs');
(async()=>{ const [page,games,out]=process.argv.slice(2); const b=await chromium.launch(); const pg=await b.newPage(); await pg.goto('file://'+path.resolve(page)); await pg.waitForTimeout(1000);
  const F=['dinos','robots','mammals','mythical'], res=[];
  for(const a of F) for(const o of F){ if(a===o) continue;
    const r=await pg.evaluate(([a,o,games])=>{ const outp=[];
      for(let g=0;g<games;g++){ newGame(a,{opp:o,quiet:true}); S.players[0].ai=true; S.players.forEach(p=>p.diff='medium');
        while(!S.over&&S.turn<=40){ const pid=S.current, cid=aiChooseCard(pid); S.play={card:cid,step:0}; for(const ev of aiCardGen(pid,cid)){} if(S.over) break; rotateCards(pid); advanceTurn(); if(S.over) break; beginTurn(); }
        outp.push({turn:S.turn,win:S.over&&S.winner!=null?S.players[S.winner].faction:null,first:a,pl:S.players.map(p=>({f:p.faction,spent:p.mspent||{},buy:p.mbuy|0,harv:p.mharv|0,left:p.mat|0,
          bld:S.tiles.filter(t=>t.owner===p.id).reduce((x,t)=>{ x.bk+=(t.barracks|0); x.fort+=(t.fort|0); x.wh+=(t.wh|0); x.walls+=(t.walls||[]).filter(v=>v>0).length; x.treb+=(t.treb?1:0)+(t.treb2?1:0); x.bkl+=(t.barracks?(t.bk|0):0); return x; },{bk:0,fort:0,wh:0,walls:0,treb:0,bkl:0})}))}); }
      return outp; },[a,o,+games]);
    res.push(...r); fs.writeFileSync(out,JSON.stringify(res)); }
  console.log('done',res.length); await b.close(); })();
