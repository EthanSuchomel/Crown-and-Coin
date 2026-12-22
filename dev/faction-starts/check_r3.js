// Not shipped: checks of Dragon moves, the Robots' fortress and the new materials (2026-12-21 night). node check_r3.js index.html
const {chromium}=require('playwright'); const path=require('path');
(async()=>{ const b=await chromium.launch(); const pg=await b.newPage(); const errs=[]; pg.on('pageerror',e=>errs.push(e.message));
  await pg.goto('file://'+path.resolve(process.argv[2])); await pg.waitForTimeout(1000);
  const r=await pg.evaluate(()=>{ const out=[]; const ok=(n,c,x)=>out.push((c?'PASS ':'FAIL ')+n+(x!==undefined?'  '+JSON.stringify(x):''));
    const cardWith=(pid,a)=>facOf(pid).cards.find(c=>c.actions.includes(a));
    const playAt=(pid,a,fx)=>{ const c=cardWith(pid,a); S.current=pid; S.play={card:c.id,step:c.actions.indexOf(a),moves:0}; if(fx) S.play.fx={ph:fx,n:1,done:[],cur:null}; };
    // ---- Dragons ----
    newGame('mythical',{opp:'dinos',quiet:true}); S.players.forEach(p=>p.ai=true);
    const H=S.tiles[S.homes[0]], far=S.tiles.filter(t=>t.terrain==='plain'&&!t.castle&&t.owner<0&&man(t.id,H.id)>=5)[0];
    far.owner=0; far.bounty=false; far.crate=false; syncT(far);
    H.army={...H.army,dragon:2}; H.ready={...H.army}; syncT(H); playAt(0,'move');
    const tg=moveTargets(H.id,0); ok('a Dragon can fly to a far hex you hold',tg.includes(far.id),{dist:man(far.id,H.id)});
    const f=moveFilter(H.id,far.id,0); ok('only the Dragons can go that far',!!f&&f('dragon')&&!f('minotaur')&&!f('minion'));
    const res=executeMove(H.id,far.id,{dragon:2,minotaur:2},0); ok('the move sends only the Dragons',far.army.dragon===2&&!far.army.minotaur,far.army);
    // a mountain next to them
    const mt=S.tiles.find(t=>t.terrain==='mountain'&&nbrs(t.id).some(j=>S.tiles[j].terrain==='plain'&&!S.tiles[j].castle));
    const nb=S.tiles[nbrs(mt.id).find(j=>S.tiles[j].terrain==='plain'&&!S.tiles[j].castle)]; nb.owner=0; nb.army={dragon:1,minotaur:1}; nb.ready={dragon:1,minotaur:1}; syncT(nb); mt.owner=-1; mt.army={}; syncT(mt);
    ok('a Dragon can go onto a mountain next to it',moveTargets(nb.id,0).includes(mt.id));
    const mf=moveFilter(nb.id,mt.id,0); ok('only the Dragon (no Climb)',!!mf&&mf('dragon')&&!mf('minotaur'));
    executeMove(nb.id,mt.id,{dragon:1,minotaur:1},0); ok('the Dragon claims the mountain',mt.owner===0&&mt.army.dragon===1&&!mt.army.minotaur,mt.army);
    // a regroup goes anywhere in your land too
    const far2=S.tiles.filter(t=>t.owner<0&&t.terrain==='plain'&&!t.castle&&man(t.id,H.id)>=4&&t.id!==far.id)[0]; far2.owner=0; far2.bounty=false; far2.crate=false; syncT(far2);
    H.army.dragon=1; H.ready={...H.army}; syncT(H); playAt(0,'fortify','regroup');
    ok('in a regroup too',moveTargets(H.id,0).includes(far2.id));
    S.play=null;
    // ---- the Robots' fortress ----
    newGame('robots',{opp:'dinos',quiet:true}); S.players.forEach(p=>p.ai=true);
    const fac=S.tiles.find(t=>t.owner===0&&t.market&&t.barracks); ok('the fortress costs 4 more materials',roboUpCost(0,'fort',fac)===COSTS.fort[0]+4,roboUpCost(0,'fort',fac));
    S.players[0].mat=20; playAt(0,'advance'); const kn=(fac.army.rknight|0);
    ok('the fortress brings 3 Robot Knights',doRoboUp(0,fac.id,0)&&fac.fort===1&&(fac.army.rknight|0)===kn+3&&S.players[0].mat===20-roboUpCost(0,'fort',null),{army:fac.army,mat:S.players[0].mat});
    // ---- materials ----
    newGame('mammals',{opp:'dinos',quiet:true}); S.players.forEach(p=>p.ai=true); const P=S.players[0]; P.gold=30; P.mat=0;
    playAt(0,'build'); ok('no buying outside a Fortify',matLeft(0)===0&&buyMat(0,3)===0&&P.mat===0);
    playAt(0,'fortify','regroup'); ok('buy in a Fortify, 2 gold each, as many as the gold covers',buyMat(0,12)===12&&P.mat===12&&P.gold===6,{mat:P.mat,gold:P.gold});
    P.gold=0; P.mat=0; const c=cardWith(0,'harvest'); S.current=0; S.play={card:c.id,step:c.actions.indexOf('harvest')};
    resolveInstant(0,'harvest',0,0); ok('Harvest brings 1 material for every 4 gold',P.mat===Math.floor(P.gold/4)&&P.gold>0,{gold:P.gold,mat:P.mat});
    newGame('mythical',{opp:'dinos',quiet:true}); const M=S.players[0], m0=matOf(0); const c2=cardWith(0,'harvest');
    if(c2){ S.current=0; S.play={card:c2.id,step:c2.actions.indexOf('harvest')}; resolveInstant(0,'harvest',0,0); ok('the Mythical get no materials',matOf(0)===m0); }
    // the computer stocks up in a Fortify
    newGame('robots',{opp:'dinos',quiet:true}); S.players.forEach(p=>p.ai=true); const A=S.players[0]; A.gold=60; A.mat=0;
    const fc=cardWith(0,'fortify'); S.current=0; S.play={card:fc.id,step:fc.actions.indexOf('fortify'),moves:0}; for(const ev of aiFortifyGen(0,0,[])){}
    ok('the computer buys a store of materials in a Fortify',A.mat>0,{mat:A.mat,gold:A.gold});
    return out; });
  r.forEach(x=>console.log(x)); console.log('page errors',errs.length,errs.slice(0,3)); await b.close(); })();
