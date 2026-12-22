// Not shipped: checks of the Mammals' Foraging Grounds and no trebuchets (2026-12-21 night). node check_forage.js index.html
const {chromium}=require('playwright'); const path=require('path');
(async()=>{ const b=await chromium.launch(); const ctx=await b.newContext({viewport:{width:1280,height:800}}); const pg=await ctx.newPage(); const errs=[]; pg.on('pageerror',e=>errs.push(e.message));
  await ctx.route(/fonts\.(googleapis|gstatic)\.com/,r=>r.abort());
  await pg.goto('file://'+path.resolve(process.argv[2])); await pg.waitForTimeout(1200);
  const r=await pg.evaluate(()=>{ const out=[]; const ok=(n,c,x)=>out.push((c?'PASS ':'FAIL ')+n+(x!==undefined?'  '+JSON.stringify(x):''));
    const cardWith=(pid,a)=>facOf(pid).cards.find(c=>c.actions.includes(a));
    newGame('mammals',{opp:'robots',quiet:true}); S.players[1].ai=true; const P=S.players[0]; P.ai=false;
    const F=S.tiles.find(t=>t.owner===0&&t.id!==S.homes[0]); F.fort=1; P.mat=50;
    ok('no trebuchet on a Mammal fort',!canTrebAt(F)&&!doStartTreb(0,F.id,0));
    ok('no trebuchet on the Mammal home castle',!canTrebAt(S.tiles[S.homes[0]]));
    ok('materials no longer list trebuchets for the Mammals',!/trebuchet/i.test(matUses('mammals'))&&/Watering/.test(matUses('mammals')),matUses('mammals'));
    P.gold=14; ok('Foraging Grounds need 15 gold',!doForage(0));
    P.gold=20; ok('Foraging Grounds: 15 gold, once',doForage(0)&&P.forage&&P.gold===5&&!doForage(0),P.gold);
    const hexes=S.tiles.filter(t=>t.owner===0).length, m0=matOf(0); S.current=0; beginTurn();
    ok('1 material a turn for every 3 hexes',matOf(0)-m0===Math.floor(hexes/3),{hexes,got:matOf(0)-m0});
    // a captured trebuchet is wrecked
    const E=S.tiles.find(t=>t.owner===1&&t.id!==S.homes[1]); const nb=nbrs(E.id).map(j=>S.tiles[j]).find(t=>t.terrain==='plain'&&!t.castle&&t.owner!==1);
    E.treb=2; E.army={}; syncT(E); nb.owner=0; nb.army={ape:3}; nb.ready={ape:3}; syncT(nb);
    S.play={card:cardWith(0,'move').id,step:cardWith(0,'move').actions.indexOf('move'),moves:0}; executeMove(nb.id,E.id,{ape:3},0);
    ok('the Mammals wreck a trebuchet they capture',E.owner===0&&!E.treb,{owner:E.owner,treb:E.treb});
    // the computer buys it
    newGame('mammals',{opp:'dinos',quiet:true}); S.players.forEach(q=>q.ai=true); const A=S.players[0]; A.gold=40;
    S.current=0; S.play={card:cardWith(0,'advance').id,step:cardWith(0,'advance').actions.indexOf('advance')}; aiAdvance(0,0);
    ok('the computer opens the Foraging Grounds',A.forage===true&&A.gold<=25,{forage:A.forage,gold:A.gold});
    // the round buttons at the home castle
    newGame('mammals',{opp:'dinos'}); closeModal(); const Q=S.players[0]; Q.gold=30; const c=cardWith(0,'advance'); if(!Q.hand.includes(c.id)) Q.hand[0]=c.id;
    S.play={card:c.id,step:c.actions.indexOf('advance')}; return out; });
  r.forEach(x=>console.log(x));
  await pg.evaluate(()=>{ onCell(S.homes[0]); }); await pg.waitForTimeout(900);
  const bub=await pg.evaluate(()=>[...document.querySelectorAll('#bldov button[data-av]')].map(x=>x.dataset.av));
  console.log((bub.includes('forage')&&!bub.includes('treb')?'PASS ':'FAIL ')+'home castle buttons: Foraging, no trebuchet  '+JSON.stringify(bub));
  await pg.screenshot({path:'/tmp/fsshots/forage.png'});
  await pg.evaluate(()=>{ onCell(S.homes[0]); const t=S.tiles.find(x=>x.owner===0&&x.id!==S.homes[0]); onCell(t.id); }); await pg.waitForTimeout(900);
  const bub2=await pg.evaluate(()=>[...document.querySelectorAll('#bldov button[data-av]')].map(x=>x.dataset.av));
  console.log((!bub2.includes('treb')&&!bub2.includes('forage')?'PASS ':'FAIL ')+'other hexes: no trebuchet  '+JSON.stringify(bub2));
  console.log('page errors',errs.length,errs.slice(0,3)); await b.close(); })();
