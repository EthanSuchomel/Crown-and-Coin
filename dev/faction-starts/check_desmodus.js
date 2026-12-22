// Not shipped: the Desmodus dives at shooters and heals 5 for every kill (arena). node check_desmodus.js arena.html
const {chromium}=require('playwright'); const path=require('path');
(async()=>{ const b=await chromium.launch(); const pg=await b.newPage(); const errs=[]; pg.on('pageerror',e=>errs.push(e.message));
  await pg.goto('file://'+path.resolve(process.argv[2])); await pg.waitForTimeout(2500);
  const r=await pg.evaluate(()=>{ window.requestAnimationFrame=()=>0;
    TEAM_FACTION=['Mammals','Robots']; COUNTS[0]=armyFor('Mammals'); COUNTS[1]=armyFor('Robots'); Object.keys(COUNTS[0]).forEach(k=>COUNTS[0][k]=0); Object.keys(COUNTS[1]).forEach(k=>COUNTS[1][k]=0);
    COUNTS[0].gbat=2; COUNTS[0].ape=10; COUNTS[1].robot=10; COUNTS[1].rarch=4; MAP='open'; HOLD_SEL=0; AI_TEAMS=[0,1]; AI_LV='medium'; ART_OK=true; build(); STANCE=['attack','attack'];
    const g=F.find(f=>f.key==='gbat'); const firstT=[]; const heals=[]; let n=0;
    const _hit=hit; hit=function(t,att){ const hb=att&&att.key==='gbat'?att.hp:null, was=t.dead; const res=_hit.apply(this,arguments);
      if(att&&att.key==='gbat'){ if(firstT.length<3) firstT.push(t.key); if(!was&&t.dead) heals.push([hb,att.hp]); } return res; };
    g.hp=25;
    while(!over&&clock<120&&n<6000){ aiOrders(); update(1/30); n++; }
    return {firstTargets:firstT,heals,max:unitHp(0,'gbat')}; });
  const dive=r.firstTargets.length&&r.firstTargets.every(k=>k==='rarch'), heal=r.heals.length&&r.heals.every(([a,b])=>b===Math.min(r.max,a+5)||a<=0);
  console.log((dive?'PASS ':'FAIL ')+'the Desmodus goes for the Robot Archers (shooters) first  '+JSON.stringify(r.firstTargets));
  console.log((heal?'PASS ':'FAIL ')+'it heals 5 (up to its full health) for every kill  '+JSON.stringify(r.heals));
  console.log('errors',errs.length,errs.slice(0,2)); await b.close(); })();
