// Not shipped: a Mythical attack goes to the arena; its pictures are loaded before the battle starts. node check.js URL out.png
const {chromium}=require('playwright');
(async()=>{
  const b=await chromium.launch(); const pg=await b.newPage({viewport:{width:1400,height:900}}); const errs=[]; pg.on('pageerror',e=>errs.push(e.message));
  const slow=+process.argv[4]||0; let nreq=0; if(slow) await pg.context().route(u=>/\/(myth|dino|robot)\//.test(u.href),async r=>{ nreq++; await new Promise(z=>setTimeout(z,slow)); r.continue(); });
  await pg.goto(process.argv[2]); await pg.waitForTimeout(1500);
  await pg.evaluate(()=>{ newGame('robots',{opp:'dinos',quiet:true}); showScreen&&showScreen(null); document.querySelectorAll('.modal').forEach(x=>x.hidden=true);
    S.current=0; const h=S.homes[0], to=nbrs(h).find(j=>S.tiles[j].terrain==='plain'&&!S.tiles[j].castle); const A=S.tiles[h], B=S.tiles[to];
    A.army={brawler:6,rarch:6,rknight:3,rlong:2,ltank:1}; A.ready={...A.army}; syncT(A); B.owner=1; B.army={mega:4,dilo:4,bow:2}; B.ready={}; syncT(B); render();
    window.__t0=performance.now(); humanAttack(h,to,{...A.army},0); });
  await pg.waitForTimeout(600); await pg.evaluate(()=>{ const b=document.querySelector('#modal button.primary'); if(b) b.click(); });
  const t0=Date.now(); let seen=[];
  for(let k=0;k<60;k++){ await pg.waitForTimeout(250); const fr=pg.frames().find(f=>f!==pg.mainFrame()); if(!fr) continue;
    const st=await fr.evaluate(()=>typeof EMB!=='undefined'&&EMB?{go:EMB.go,art:EMB.art,clock:+clock.toFixed(2),wait:[...document.querySelectorAll('.embwait')].map(e=>e.textContent).join('|'),
      imgs:[...document.querySelectorAll('#arena img')].filter(i=>!i.complete||!i.naturalWidth).length, kept:Object.keys(ART_KEEP).length, done:Object.values(ART_KEEP).filter(x=>x.done).length}:null).catch(()=>null);
    if(st&&JSON.stringify(st)!==seen[seen.length-1]){ seen.push(JSON.stringify(st)); console.log(((Date.now()-t0)/1000).toFixed(2)+'s',JSON.stringify(st)); }
    if(st&&st.clock>1.5) break; }
  { const fr=pg.frames().find(f=>f!==pg.mainFrame()); console.log(await fr.evaluate(()=>JSON.stringify({vis:F.filter(f=>!f.dead).map(f=>{const r=f.el.getBoundingClientRect(), cs=getComputedStyle(f.el); return f.key+'@'+Math.round(r.x)+','+Math.round(r.y)+' '+Math.round(r.width)+'x'+Math.round(r.height)+(cs.visibility!=='visible'||cs.display==='none'||+cs.opacity<0.5?' HIDDEN':'');}).join(' | '),counts0:0,F:F.reduce((o,f)=>(o[f.team+':'+f.key]=(o[f.team+':'+f.key]||0)+1,o),{}),esc:ESC})).catch(e=>e.message)); }
  await pg.screenshot({path:process.argv[3]});
  console.log('delayed requests',typeof nreq!=='undefined'?nreq:'?'); console.log('page errors',errs.length,errs.slice(0,3)); await b.close(); })();
