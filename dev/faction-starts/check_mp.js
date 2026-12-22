// Not shipped: checks of the Robots' Max Power (2026-12-21). node check_mp.js index.html arena.html
const {chromium}=require('playwright'); const path=require('path');
(async()=>{ const b=await chromium.launch(); const pg=await b.newPage(); const errs=[]; pg.on('pageerror',e=>errs.push(e.message));
  await pg.goto('file://'+path.resolve(process.argv[2])); await pg.waitForTimeout(1000);
  const r=await pg.evaluate(()=>{ const out=[]; const ok=(n,c,x)=>out.push((c?'PASS ':'FAIL ')+n+(x!==undefined?'  '+JSON.stringify(x):''));
    const cardWith=(pid,a)=>facOf(pid).cards.find(c=>c.actions.includes(a));
    const playAt=(pid,a)=>{ const c=cardWith(pid,a); S.current=pid; S.play={card:c.id,step:c.actions.indexOf(a)}; if(a==='fortify') S.play.fx={ph:'regroup',n:1,done:[],cur:null}; };
    newGame('robots',{opp:'mammals',quiet:true}); S.players.forEach(p=>p.ai=true); const p=S.players[0]; p.gold=40;
    S.play=null; ok('cannot unlock outside an action',!mpCanBuy(0));
    playAt(0,'move'); ok('cannot unlock in a Move',!mpCanBuy(0));
    playAt(0,'build'); ok('unlock in a Build for 20 gold',mpBuy(0)&&p.mpOn&&p.gold===20,p.gold);
    const H=S.tiles[S.homes[0]]; H.army={brawler:20,rarch:10}; H.ready={...H.army}; syncT(H);
    ok('cannot power an army outside a Fortify',!mpCanUse(0,H.id));
    playAt(0,'fortify'); ok('power an army in a Fortify for 10 gold',mpUse(0,H.id)&&p.gold===10&&p.mp.n===30,p.mp);
    const F=S.tiles.find(t=>t.owner===0&&t.id!==H.id); F.army={brawler:5}; F.ready={brawler:5}; syncT(F); p.gold=50;
    ok('only one army at a time',!mpCanUse(0,F.id));
    // the board battle is stronger with it
    const foe={ape:12,porc:4}, base={map:'open'};
    const w0=winOdds({brawler:20,rarch:10},foe,base,400), w1=winOdds({brawler:20,rarch:10},foe,mpOpts(base,1,0,{brawler:20,rarch:10},foe),400);
    ok('Max Power wins far more often on the board',w1>w0+0.2,{without:w0,with:w1});
    // a split leaves it with the units that stay; the whole army moving takes it along
    S.current=0; S.play={card:cardWith(0,'fortify').id,step:cardWith(0,'fortify').actions.indexOf('fortify'),fx:{ph:'regroup',n:1,done:[],cur:null},moves:0};
    const to=nbrs(H.id).map(j=>S.tiles[j]).find(t=>t.owner===0||t.owner===-1&&t.terrain==='plain'&&!t.castle&&!(t.troops>0));
    to.owner=0; to.bounty=false; to.crate=false; syncT(to);
    executeMove(H.id,to.id,{brawler:5},0); ok('a split: the power stays, on the units left',p.mp&&p.mp.hex===H.id&&p.mp.n===25,p.mp);
    executeMove(H.id,to.id,{brawler:15,rarch:10},0); ok('the whole army moves: the power goes with it',p.mp&&p.mp.hex===to.id&&p.mp.n===25,p.mp);
    // a battle spends it, and the army rests its next turn
    const E=nbrs(to.id).map(j=>S.tiles[j]).find(t=>t.id!==H.id&&t.terrain==='plain'&&!t.castle&&t.owner!==0);
    E.owner=1; E.army={ape:2}; E.ready={}; E.bounty=false; E.crate=false; syncT(E);
    S.play.fx.ph='act'; S.play.fx.cur='move'; to.ready={...to.army};
    const res=executeMove(to.id,E.id,{brawler:20,rarch:10},0);
    ok('the attack won and the power is spent',res.won&&!p.mp&&res.mpA,{won:res.won,mpA:res.mpA});
    ok('the army that won rests',E.rest===1&&E.owner===0,E.rest);
    S.play=null; S.current=0; beginTurn(); ok('it cannot move on its next turn',cnt(E.ready||{})===0&&E.troops>0,E.ready);
    S.current=0; beginTurn(); ok('and can move again after that',cnt(E.ready||{})>0,E.ready);
    // defending spends it too
    newGame('mammals',{opp:'robots',quiet:true}); S.players.forEach(q=>q.ai=true); const R=S.players[1], RH=S.tiles[S.homes[1]];
    const D=nbrs(RH.id).map(j=>S.tiles[j]).find(t=>t.owner===1); D.army={brawler:30}; D.ready={}; syncT(D); R.mpOn=true; R.mp={hex:D.id,n:30};
    const MA=nbrs(D.id).map(j=>S.tiles[j]).find(t=>t.terrain==='plain'&&!t.castle&&t.owner<0); MA.owner=0; MA.army={ape:3}; MA.ready={ape:3}; syncT(MA);
    S.current=0; S.play={card:cardWith(0,'move').id,step:cardWith(0,'move').actions.indexOf('move'),moves:0};
    const r2=executeMove(MA.id,D.id,{ape:3},0); ok('a defended battle spends it and the defenders rest',!r2.won&&!R.mp&&D.rest===1,{won:r2.won,rest:D.rest});
    // the computer unlocks and uses it
    newGame('robots',{opp:'dinos',quiet:true}); S.players.forEach(q=>q.ai=true); const C=S.players[0]; C.gold=60; S.turn=4;
    const fr=nbrs(S.tiles[S.homes[0]].id).map(j=>S.tiles[j]).find(t=>t.owner===0); const en=nbrs(fr.id).map(j=>S.tiles[j]).find(t=>t.id!==S.homes[0]&&t.terrain==='plain'&&t.owner<0&&!t.castle);
    fr.army={brawler:12}; syncT(fr); en.owner=1; en.army={galli:2}; syncT(en);
    playAt(0,'fortify'); const ids=aiMp(0); ok('the computer unlocks it and powers its front-line army',C.mpOn&&C.mp&&C.mp.hex===fr.id&&C.gold===30,{mp:C.mp,gold:C.gold});
    // the arena gets it
    const f=beginFight(fr.id,en.id,{brawler:12},0); ok('the arena fight carries it',f.mods.mpA===1,f.mods); S.fight=null;
    // texts
    render(); ok('Max Power in the rules text',/Max Power/.test(MP_TXT()));
    return out; });
  r.forEach(x=>console.log(x)); console.log('page errors',errs.length,errs.slice(0,3));
  const p2=await b.newPage(); p2.on('pageerror',e=>errs.push('arena: '+e.message)); await p2.goto('file://'+path.resolve(process.argv[3])); await p2.waitForTimeout(1200);
  const hp=await p2.evaluate(()=>{ const k=Object.keys(TYPES).find(x=>/brawl/i.test(x+TYPES[x].label))||Object.keys(TYPES)[0]; MOD_ADD=[5,0]; const a=unitHp(0,k), b0=unitHp(1,k); MOD_ADD=[0,0]; return [a,b0,TYPES[k].hp,k]; });
  console.log((hp[0]===hp[2]+5&&hp[1]===hp[2]?'PASS ':'FAIL ')+'arena: +5 health per unit on the powered side '+JSON.stringify(hp));
  console.log('errors',errs.length,errs.slice(0,3)); await b.close(); })();
