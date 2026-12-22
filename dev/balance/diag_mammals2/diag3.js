// node diag3.js arena.html OUT.json REPS : ME (default Mammals) vs FOES, with who hurts whom, per battle, plus each side's army and unit costs (2026-12-21)
const {chromium}=require('playwright'); const path=require('path'); const fs=require('fs');
(async()=>{ const reps=+(process.argv[4]||3);
  const b=await chromium.launch(); const pg=await b.newPage({viewport:{width:1280,height:800}}); const errs=[]; pg.on('pageerror',e=>errs.push(e.message));
  await pg.goto('file://'+path.resolve(process.argv[2])); await pg.waitForTimeout(2500);
  await pg.evaluate(()=>{ window.requestAnimationFrame=()=>0;
    const _hit=hit; hit=function(t,att){ const b=t.hp, wb=(t.wallRef&&!t.wallRef.broken)?t.wallRef.hp:null, wasDead=t.dead; const r=_hit.apply(this,arguments);
      let d=0, wall=false; if(wb!=null&&t.wallRef){ d=Math.max(0,wb-Math.max(0,t.wallRef.hp)); wall=true; } else d=Math.max(0,Math.min(b,b-t.hp));
      if(att&&att.key&&d>0){ const ak=TEAM_FACTION[att.team]+'|'+att.key, tk=TEAM_FACTION[t.team]+'|'+(wall?'shieldwall':t.key);
        DG.dealt[ak]=(DG.dealt[ak]||0)+d; DG.taken[tk]=(DG.taken[tk]||0)+d; const pk=ak+'>'+tk; DG.pair[pk]=(DG.pair[pk]||0)+d; }
      if(!wasDead&&t.dead&&att&&att.key){ const kk=TEAM_FACTION[att.team]+'|'+att.key+'>'+TEAM_FACTION[t.team]+'|'+t.key; DG.kills[kk]=(DG.kills[kk]||0)+1;
        if(t.key==='eleph') DG.elephDeath=clock; }
      return r; }; });
  const out=[];
  for(const foe of (process.env.FOES||'Dinosaurs,Robots').split(',')) for(const map of ['open','trees','mountain','castle','ferns']) for(const flip of [0,1]) for(const hold of ((map==='open'||map==='ferns')?[0]:[0,1])) for(let r=0;r<reps;r++){
    const ME=process.env.ME||'Mammals'; const sides=flip?[foe,ME]:[ME,foe];
    const res=await pg.evaluate(([sides,map,hold])=>{
      window.DG={dealt:{},taken:{},pair:{},kills:{},elephDeath:null};
      TEAM_FACTION=sides.slice(); COUNTS[0]=armyFor(sides[0]); COUNTS[1]=armyFor(sides[1]); MAP=map; HOLD_SEL=hold; AI_TEAMS=[0,1]; AI_LV='medium'; ART_OK=true;
      build(); STANCE=['attack','attack']; let n=0, trumpet=null;
      while(!over&&clock<400&&n<20000){ aiOrders(); update(1/30); n++; if(trumpet==null&&RALLY.some(x=>x)) trumpet=clock; }
      const t=tally(); const L=[0,1].map(s=>Object.values(t.left[s]).reduce((a,b)=>a+b,0));
      let w=-1; if(t.stalemate||!over) w=-1; else if(t.fled!=null) w=1-t.fled; else w=L[0]>0&&L[1]===0?0:L[1]>0&&L[0]===0?1:-1;
      return {w,clock:t.clock,fled:t.fled,left:t.left,DG,trumpet,army:[{...COUNTS[0]},{...COUNTS[1]}],types:Object.fromEntries(Object.keys(TYPES).map(k=>[k,{cost:TYPES[k].cost,hp:TYPES[k].hp,label:TYPES[k].label}]))};
    },[sides,map,hold]);
    const mi=sides.indexOf(process.env.ME||'Mammals');
    out.push({foe,map,hold,mammalsDefend:(map!=='open'&&hold===mi),win:res.w===mi,fled:res.fled===mi,clock:res.clock,mleft:res.left[mi],DG:res.DG,trumpet:res.trumpet,marmy:res.army[mi],farmy:res.army[1-mi],types:out.length?undefined:res.types});
  }
  fs.writeFileSync(process.argv[3],JSON.stringify({out,errs:errs.slice(0,5)})); console.log('done',out.length,errs.length); await b.close(); })();
