// Not shipped (2026-12-21): Crown & Coin computer games with the Mammals; every real board battle they fight is recorded,
// then each Mammal unit type in it is swapped for the same gold of each other Mammal unit to see which are worth their gold.
// node board_swap.js index.html GAMES OUT.json
const {chromium}=require('playwright'); const path=require('path'); const fs=require('fs');
(async()=>{ const [page,games,out]=process.argv.slice(2); const b=await chromium.launch(); const pg=await b.newPage(); await pg.goto('file://'+path.resolve(page)); await pg.waitForTimeout(1000);
  const res=await pg.evaluate((games)=>{
    const B=[]; const _fb=fightBattle;
    fightBattle=function(att,def,o){ const r=_fb.apply(this,arguments);
      if(S===window.__realS&&!(o&&o.avg)&&S.fightLog!==false){ const a=S.players[S.current]; const mi=isMamm(S.current)?0:null;
        // which side are the Mammals? the attacker is the side whose turn it is
        const am=isMamm(S.current), dm=!am&&Object.keys(def||{}).some(k=>UNIT_STATS[k]&&UNIT_STATS[k].mammal);
        if(am||dm) B.push({att:{...att},def:{...def},o:JSON.parse(JSON.stringify(o||{})),side:am?0:1,foe:S.players.find(p=>!isMamm(p.id)).faction,won:am?r.won:!r.won,turn:S.turn}); }
      return r; };
    for(const o of ['dinos','robots','mythical']) for(const seat of [0,1]) for(let g=0;g<games;g++){
      const facs=seat?[o,'mammals']:['mammals',o]; newGame(facs[0],{opp:facs[1],quiet:true}); window.__realS=S; S.players[0].ai=true; S.players.forEach(p=>p.diff='medium');
      while(!S.over&&S.turn<=40){ const pid=S.current, cid=aiChooseCard(pid); S.play={card:cid,step:0}; for(const ev of aiCardGen(pid,cid)){} if(S.over) break; rotateCards(pid); advanceTurn(); if(S.over) break; beginTurn(); } }
    fightBattle=_fb;
    // the swap test: the Mammal side's margin (its health left share minus the foe's) with the real army, then with one type swapped
    const M=['ape','porc','rhino','bat','gbat','eleph'], cost=k=>UNIT_STATS[k].cost;
    const margin=(bt,mine)=>{ const att=bt.side===0?mine:bt.att, def=bt.side===1?mine:bt.def; const r=_fb(att,def,{...bt.o,avg:true});
      const a=r.aHp/Math.max(1,r.aHp0), d=r.dHp/Math.max(1,r.dHp0); return bt.side===0?a-d:d-a; };
    const sw={}; const fielded={}, lostT={}; let nb=0;
    for(const bt of B){ const mine=bt.side===0?bt.att:bt.def; nb++;
      for(const k in mine) if(UNIT_STATS[k]&&UNIT_STATS[k].mammal) fielded[k]=(fielded[k]||0)+mine[k];
      const m0=margin(bt,mine);
      for(const k of M){ if(!(mine[k]>0)) continue; const gold=mine[k]*cost(k);
        for(const j of M){ if(j===k) continue; const n=Math.round(gold/cost(j)); if(n<1) continue; const alt={...mine}; delete alt[k]; alt[j]=(alt[j]||0)+n;
          const key=k+'>'+j; const d=margin(bt,alt)-m0; (sw[key]=sw[key]||[]).push(d); } } }
    const sum={}; for(const key in sw){ const a=sw[key]; sum[key]={n:a.length,avg:a.reduce((x,y)=>x+y,0)/a.length,better:a.filter(x=>x>0.02).length/a.length}; }
    const byFoe={}; for(const bt of B){ const f=bt.foe; byFoe[f]=byFoe[f]||{n:0,won:0}; byFoe[f].n++; if(bt.won) byFoe[f].won++; }
    return {battles:nb,byFoe,fielded,swap:sum,costs:Object.fromEntries(M.map(k=>[k,cost(k)]))}; },+games);
  fs.writeFileSync(out,JSON.stringify(res)); console.log('done',res.battles); await b.close(); })();
