// Not shipped: checks of the faction starts, earning and bonus wins (2026-12-21). node check.js page.html
const {chromium}=require('playwright'); const path=require('path');
(async()=>{ const b=await chromium.launch(); const pg=await b.newPage(); const errs=[]; pg.on('pageerror',e=>errs.push(e.message));
  await pg.goto('file://'+path.resolve(process.argv[2])); await pg.waitForTimeout(1000);
  const r=await pg.evaluate(()=>{ const out=[]; const ok=(n,c,x)=>out.push((c?'PASS ':'FAIL ')+n+(x!==undefined?'  '+JSON.stringify(x):''));
    const fresh=(f,o)=>{ newGame(f,{opp:o,quiet:true}); S.players.forEach(p=>p.ai=true); };
    // starts
    fresh('dinos','robots'); let h=S.tiles[S.homes[0]]; ok('Dinosaurs start: Megaraptor + 2 Pachys (+1 hatched on turn 1)',h.army.mega===1&&h.army.galli===3&&cnt(h.army)===4,h.army);
    ok('turn 1 hatches 1 Pachy (newGame has begun it)',h.army.galli===3,h.army.galli);
    S.current=0; beginTurn(); ok('only once a round',h.army.galli===3,h.army.galli);
    for(let k=2;k<=7;k++){ S.turn=k; S.current=0; beginTurn(); }
    ok('1 Pachy on each of the first 5 turns, then none',h.army.galli===7,h.army.galli);
    let rh=S.tiles[S.homes[1]], rf=S.tiles.filter(t=>t.owner===1&&t.id!==S.homes[1]);
    ok('Robots start: Drone + 2 Brawlers',rh.army.drone===1&&rh.army.brawler===2&&cnt(rh.army)===3,rh.army);
    ok('Robots start: one factory with its barracks beside the castle',rf.length===1&&rf[0].market===1&&rf[0].barracks===1&&roboLv(rf[0])===2&&nbrs(rh.id).includes(rf[0].id),rf.map(t=>[t.id,t.market,t.barracks]));
    ok('the Robots\' home castle can train barracks units',unlockOf(1).bk>=0,unlockOf(1));
    fresh('mammals','mythical'); h=S.tiles[S.homes[0]];
    ok('Mammals start: 3 Gorillas + a Porcupine',h.army.ape===3&&h.army.porc===1&&cnt(h.army)===4,h.army);
    const ring=nbrs(h.id).map(j=>S.tiles[j]).filter(t=>t.terrain==='plain'&&!t.castle);
    ok('Mammals own every hex round the home castle',ring.every(t=>t.owner===0)&&ring.length>=3,ring.length);
    const mh=S.tiles[S.homes[1]]; ok('Mythical start: Mage, 2 Minotaurs, 3 Minions',mh.army.mage0===1&&mh.army.minotaur===2&&mh.army.minion===3,mh.army);
    const tr=S.tiles.filter(t=>t.owner===1&&t.tree); ok('Mythical start: a Life Tree beside the castle',tr.length===1&&nbrs(mh.id).includes(tr[0].id)&&!tr[0].root,tr.map(t=>t.id));
    ok('the tree makes magic',mythIncome(1).treeM===MYTH.treeMagic,mythIncome(1));
    // income
    const inc=incomeOf(0); ok('Mammals: 1 gold for every 2 hexes + 3 a castle',inc.total===Math.floor(inc.tiles/2)+3,inc);
    // no markets
    fresh('dinos','mammals'); S.current=0; S.players[0].ai=false; S.players[0].gold=50; const own=S.tiles.find(t=>t.owner===-1&&t.terrain==='plain'&&!t.castle);
    own.owner=0; S.play={card:facOf(0).cards.find(c=>c.actions.includes('build')).id,step:0}; S.play.step=facOf(0).cards.find(c=>c.id===S.play.card).actions.indexOf('build');
    build(own.id,'market'); ok('Dinosaurs cannot build a market',!(own.market|0));
    ok('Mammals cannot pay for a market',!canB(1,'market',1)&&!canPayB(1,'market',1));
    own.market=2; ok('a captured market pays the Dinosaurs nothing',incomeOf(0).markets===0);
    ok('Dinosaurs buy materials only at the home castle',matCap(0)===MAT_PER_MARKET,matCap(0));
    own.market=0;
    // the hunt
    fresh('dinos','robots'); S.current=0; const H=S.tiles[S.homes[0]], T=S.tiles[nbrs(H.id).find(j=>S.tiles[j].terrain==='plain'&&!S.tiles[j].castle)];
    T.owner=1; T.bounty=false; T.crate=false; T.army={brawler:2}; T.ready={}; syncT(T); H.army.mega=20; H.ready.mega=20; syncT(H);
    const gb=S.players[0].gold; const res=executeMove(H.id,T.id,{mega:20},0);
    ok('the hunt pays 5 for the win and 1 for each kill',res.won&&S.players[0].gold===gb+HUNT.win+2*HUNT.kill,{won:res.won,gold:S.players[0].gold-gb});
    ok('battles won counted',S.players[0].bwon===1,S.players[0].bwon);
    // bonus wins
    fresh('dinos','robots'); S.players[0].bwon=11; checkGoals(); ok('11 battles: no win yet',!S.over);
    S.players[0].bwon=12; checkGoals(); ok('12 battles: Dinosaurs win',S.over==='win'&&S.overWhy==='goal'&&S.winner===0);
    fresh('robots','dinos'); let fs=S.tiles.filter(t=>t.terrain==='plain'&&!t.castle&&t.owner<0).slice(0,5); fs.slice(0,4).forEach(t=>{t.owner=0;t.market=1;t.barracks=1;t.fort=1;});
    checkGoals(); ok('4 full factories: no win',!S.over,fullFactories(0)); fs[4].owner=0; fs[4].market=1; fs[4].barracks=1; checkGoals(); ok('a factory without its fortress does not count',!S.over);
    fs[4].fort=1; checkGoals(); ok('5 full factories: Robots win',S.over==='win'&&S.overWhy==='goal');
    fresh('mammals','robots'); const land=S.tiles.filter(t=>t.terrain==='plain'), need=Math.ceil(land.length*0.6);
    land.filter(t=>t.owner<0).slice(0,need-1-land.filter(t=>t.owner===0).length).forEach(t=>t.owner=0); checkGoals(); ok('Mammals one hex short of 60%: no win',!S.over,goalOf(0));
    land.find(t=>t.owner<0).owner=0; checkGoals(); ok('Mammals at 60% of the land win',S.over==='win'&&S.overWhy==='goal',goalOf(0));
    fresh('robots','mythical'); S.tiles[S.homes[1]].army.dragon=7; syncT(S.tiles[S.homes[1]]); checkGoals(); ok('7 Dragons: no win',!S.over);
    S.tiles[S.homes[1]].army.dragon=8; syncT(S.tiles[S.homes[1]]); advanceTurn(); ok('8 Dragons: Mythical win (checked at the end of a turn)',S.over==='lose'&&S.overWhy==='goal'&&S.winner===1);
    render(); const txt=document.getElementById('panel').innerText; ok('game over says why',/raised 8 Dragons/.test(txt),txt.slice(0,120));
    // a coin on your own hex
    fresh('mammals','robots'); const hm=S.tiles[S.homes[0]], cn=nbrs(hm.id).map(j=>S.tiles[j]).find(t=>t.owner===0); cn.bounty=true; const g1=S.players[0].gold; S.current=0;
    executeMove(hm.id,cn.id,{ape:1},0); ok('a coin on your own hex is taken when your units step on it',!cn.bounty&&S.players[0].gold===g1+COIN_GOLD);
    // 3 players
    newGame('mammals',{np:3,quiet:true}); ok('3 players start fine',S.players.length===3&&S.players.every(p=>S.tiles.some(t=>t.owner===p.id)));
    S.players[1].faction==='dinos'?S.players[1].bwon=12:0; return out; });
  r.forEach(x=>console.log(x)); console.log('page errors',errs.length,errs.slice(0,3)); await b.close(); })();
