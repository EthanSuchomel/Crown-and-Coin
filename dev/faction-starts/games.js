// Not shipped: computer-vs-computer games with the faction starts, earning and bonus wins (2026-12-21).
// node games.js page.html GAMES LEVEL OUT.json [HUNT json] [pairs: comma list like dinos-robots,robots-dinos] [rounds]
// Every ordered pair of factions (first named moves first), GAMES games each; both sides played by the computer.
const {chromium}=require('playwright'); const path=require('path'); const fs=require('fs');
(async()=>{
  const [page,games,level,out,huntJ,pairsArg,roundsArg]=process.argv.slice(2);
  const b=await chromium.launch(); const pg=await b.newPage(); const errs=[]; pg.on('pageerror',e=>errs.push(e.message));
  await pg.goto('file://'+path.resolve(page)); await pg.waitForTimeout(1000);
  const F=['dinos','robots','mammals','mythical'];
  let pairs=[]; for(const a of F) for(const o of F) if(a!==o) pairs.push(a+'-'+o);
  if(pairsArg&&pairsArg!=='all') pairs=pairsArg.split(',');
  const res=[], t0=Date.now();
  for(const pr of pairs){
    const r=await pg.evaluate(([pr,games,level,huntJ,rounds])=>{
      if(huntJ&&huntJ!=='-'){ const h=JSON.parse(huntJ); for(const k in h){ if(k.startsWith('G_')) GOAL[k.slice(2)]=h[k]; else if(k==='LAND') window.__land=h[k]; else HUNT[k]=h[k]; } }
      const [a,o]=pr.split('-'), outp=[];
      for(let g=0;g<games;g++){
        try{
          newGame(a,{opp:o,quiet:true}); S.players[0].ai=true; S.players.forEach(p=>p.diff=level);
          while(!S.over&&S.turn<=rounds){ const pid=S.current, cid=aiChooseCard(pid); S.play={card:cid,step:0}; for(const ev of aiCardGen(pid,cid)){} if(S.over) break; rotateCards(pid); advanceTurn(); if(S.over) break; beginTurn(); }
          const gl=S.players.map(p=>{ const q=typeof goalOf==='function'?goalOf(p.id):null; return q?(q.pct!=null?q.pct+'%':q.have)+'/'+(q.pct!=null?GOAL.mammals+'%':q.need):''; });
          outp.push({a,o,win:S.over?(S.winner!=null?S.players[S.winner].faction:null):null,why:S.over?S.overWhy:'limit',turn:S.turn,
            goals:gl,hunted:S.players.map(p=>p.hunted|0),bwon:S.players.map(p=>p.bwon|0),
            hexes:S.players.map(p=>S.tiles.filter(t=>t.owner===p.id).length),castles:S.players.map(p=>castleCount(p.id)),
            units:S.players.map(p=>S.tiles.reduce((n,t)=>n+(t.owner===p.id?t.troops:0),0)),inc:S.players.map(p=>incomeOf(p.id).total),mp:S.players.map(p=>p.mpOn?1:0),mpUses:(S.log||[]).filter(x=>/an army of \d+ Max Power/.test(typeof x==='string'?x:(x.t||x.text||x.msg||''))).length});
        }catch(e){ outp.push({a,o,err:e.message+' '+(e.stack||'').split('\n').slice(1,3).join(' | ')}); }
      }
      return outp; },[pr,+games,level,huntJ||'-',+(roundsArg||40)]);
    res.push(...r);
    fs.writeFileSync(out,JSON.stringify({res,errs,secs:(Date.now()-t0)/1000}));
  }
  console.log('done',res.length,'errs',errs.length,errs.slice(0,3),'secs',(Date.now()-t0)/1000); await b.close(); })();
