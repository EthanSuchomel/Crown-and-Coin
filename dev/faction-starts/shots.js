// Not shipped: screenshots of each faction's start. node shots.js page.html outprefix
const {chromium}=require('playwright'); const path=require('path');
(async()=>{ const b=await chromium.launch(); const ctx=await b.newContext({viewport:{width:1280,height:800},deviceScaleFactor:1}); const pg=await ctx.newPage(); const errs=[]; pg.on('pageerror',e=>errs.push(e.message));
  await ctx.route(/fonts\.(googleapis|gstatic)\.com/,r=>r.abort());
  await pg.goto('file://'+path.resolve(process.argv[2])); await pg.waitForTimeout(1500); const O=process.argv[3];
  for(const [f,o] of [['dinos','robots'],['robots','mammals'],['mammals','mythical'],['mythical','dinos']]){
    await pg.evaluate(([f,o])=>{ showScreen(null); newGame(f,{np:2,opp:o}); const m=document.getElementById('modal'); if(m) m.classList.add('hidden'); render(); },[f,o]);
    await pg.waitForTimeout(900); await pg.evaluate(()=>closeModal()); await pg.waitForTimeout(300);
    const info=await pg.evaluate(()=>({tb:(document.getElementById('topbar')||{}).innerText, home:S.tiles[S.homes[0]].army, owned:S.tiles.filter(t=>t.owner===0).map(t=>({id:t.id,m:t.market|0,army:t.army})), log:S.log.slice(-3).map(x=>x.t||x.text||JSON.stringify(x).slice(0,200))}));
    console.log(f, JSON.stringify(info));
    await pg.screenshot({path:O+f+'.png'});
  }
  // the briefing and the rules for the Dinosaurs
  await pg.evaluate(()=>{ newGame('dinos',{np:2,opp:'mammals'}); render(); showBriefing(); }); await pg.waitForTimeout(500); await pg.screenshot({path:O+'brief.png'});
  await pg.evaluate(()=>{ const m=document.getElementById('modal'); if(m) m.classList.add('hidden'); showRules(); }); await pg.waitForTimeout(500); await pg.screenshot({path:O+'rules.png'});
  console.log('errors',errs); await b.close(); })();
