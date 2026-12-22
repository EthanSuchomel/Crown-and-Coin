// Headless arena balance: node balance.js arena.html OUT.json [reps] [pairs]
// Each battle: both sides on the computer's orders (Medium), the game's own fixed 1/30 s steps, no drawing.
const {chromium}=require('playwright'); const path=require('path'); const fs=require('fs');
const FACS=['Dinosaurs','Robots','Mammals','Mythical'];
const MAPS=['open','mountain','trees','walls','fortress','castle','ferns'];
(async()=>{
  const reps=+(process.argv[4]||2); const only=process.argv[5]||'';
  const b=await chromium.launch(); const pg=await b.newPage({viewport:{width:1280,height:800}}); const errs=[]; pg.on('pageerror',e=>errs.push(e.message));
  await pg.goto('file://'+path.resolve(process.argv[2])); await pg.waitForTimeout(2500);
  const info=await pg.evaluate(()=>{ window.requestAnimationFrame=()=>0;   // stop the page's own loop: we step the battles ourselves
    const g={}; for(const f of Object.keys(DEFAULT_ARMY)){ const c=armyFor(f); g[f]={gold:armyGold(c,0),hp:ORDER.reduce((s,k)=>s+c[k]*TYPES[k].hp,0),n:ORDER.reduce((s,k)=>s+c[k],0)}; } return {g,maps:[...document.querySelectorAll('#maps [data-map]')].map(x=>x.dataset.map)}; });
  console.log(JSON.stringify(info));
  const maps=info.maps.length?info.maps:MAPS; const out=[];
  const pairs=[]; for(let i=0;i<4;i++) for(let j=i+1;j<4;j++) pairs.push([FACS[i],FACS[j]]);
  const sel=only?only.split(',').map(Number):null; const P2=sel?pairs.filter((p,i)=>sel.includes(i)):pairs; const t0=Date.now(); if(process.env.MLV) await pg.evaluate(v=>{window.__MLV=v;},+process.env.MLV);
  await pg.evaluate(()=>{ window.DMG={}; const _hit=hit; hit=function(t,att){ const b=t.hp, wb=(t.wallRef&&!t.wallRef.broken)?t.wallRef.hp:null; const r=_hit.apply(this,arguments);
    let d=0; if(wb!=null&&t.wallRef) d=Math.max(0,wb-Math.max(0,t.wallRef.hp)); else d=Math.max(0,Math.min(b,b-t.hp)); if(d>0&&att&&att.key){ const k=TEAM_FACTION[att.team]+'|'+att.key; DMG[k]=(DMG[k]||0)+d; } return r; }; });
  for(const [A,B] of P2) for(const map of maps) for(const flip of [0,1]) for(const hold of (['walls','fortress','castle','mountain','trees'].includes(map)?[0,1]:[0])) for(let r=0;r<reps;r++){
    const sides=flip?[B,A]:[A,B];
    const res=await pg.evaluate(([sides,map,hold])=>{
      TEAM_FACTION=sides.slice(); if(window.__MLV!=null){MLV[0]=MLV[1]=window.__MLV;} COUNTS[0]=armyFor(sides[0]); COUNTS[1]=armyFor(sides[1]); MAP=map; HOLD_SEL=hold; AI_TEAMS=[0,1]; AI_LV='medium'; ART_OK=true;
      if(typeof STANCE!=='undefined') STANCE=['attack','attack'];
      build(); STANCE=['attack','attack']; let n=0;
      while(!over&&clock<400&&n<20000){ aiOrders(); update(1/30); n++; }
      const t=tally(); const L=[0,1].map(s=>Object.values(t.left[s]).reduce((a,b)=>a+b,0));
      let w=-1; if(t.stalemate||!over) w=-1; else if(t.fled!=null) w=1-t.fled; else w=L[0]>0&&L[1]===0?0:L[1]>0&&L[0]===0?1:-1;
      return {w,clock:t.clock,left:L,fled:t.fled,stale:t.stalemate};
    },[sides,map,hold]);
    out.push({a:sides[0],b:sides[1],map,hold,winner:res.w<0?null:sides[res.w],...res});
    if(out.length%10===0) process.stdout.write(`${out.length} battles, ${((Date.now()-t0)/1000).toFixed(0)} s\n`);
  }
  const dmg=await pg.evaluate(()=>DMG); const types=await pg.evaluate(()=>{const o={}; for(const k of ORDER) o[k]={cost:TYPES[k].cost,hp:TYPES[k].hp,label:TYPES[k].label,faction:TYPES[k].faction}; return o;});
  fs.writeFileSync(process.argv[3],JSON.stringify({info,out,dmg,types,errs:errs.slice(0,5)}));
  console.log('done',out.length,'errors',errs.length); await b.close(); })();
