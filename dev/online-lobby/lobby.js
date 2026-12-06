// ---- the online lobby (Ethan, 2026-12-05: "you create the game/choose the map then you and the opponent choose
// factions and colors"). The game is made with just its players and map; everyone then picks their own side and
// color on the lobby screen (the creator also picks for any computer seats), and it starts once everyone's ready.
// Each seat's choice is its own field (pick0, pick1, pick2: {f, c, ready}) so two players picking at once can't
// overwrite each other.
const lobbyNP=d=>d.np===3?3:2;
const lobbyKind=(d,i)=>i===0?'me':lobbyNP(d)===3?((d.kinds||[])[i]==='cpu'?'cpu':'friend'):'friend';
const lobbyPick=(d,i)=>d['pick'+i]||null;
// a first suggestion for seat i: your usual faction and color, if nobody else has them
function lobbyPrefill(d,i,fav,cpu){
  const np=lobbyNP(d), others=[...Array(np).keys()].filter(j=>j!==i).map(j=>lobbyPick(d,j)).filter(Boolean);
  const tf=others.map(p=>p.f), tc=others.map(p=>p.c);
  const f=fav&&FACTIONS[fav]&&!tf.includes(fav)?fav:(FACTION_ORDER.find(x=>!tf.includes(x))||FACTION_ORDER[0]);
  const want=cpu?FAC_COLOR[f]:myColorFor(f), c=want&&COLORS[want]&&!tc.includes(want)?want:otherColor(tc,f);
  return {f,c,ready:!!cpu};
}
function lobbyReady(d){
  if(!d||!d.lobby||d.status!=='waiting') return false;
  const np=lobbyNP(d), P=[...Array(np).keys()].map(i=>lobbyPick(d,i)), ids=seatIds(d);
  for(let i=0;i<np;i++){ if(lobbyKind(d,i)!=='cpu'&&!ids[i]) return false; const p=P[i]; if(!p||!p.ready||!FACTIONS[p.f]||!COLORS[p.c]) return false; }
  return new Set(P.map(p=>p.f)).size===np&&new Set(P.map(p=>p.c)).size===np;
}
// everyone's ready: make the starting board (as the creator's side) and the update that starts the game
function lobbyStart(d){
  const np=lobbyNP(d), P=[...Array(np).keys()].map(i=>lobbyPick(d,i)), facs=P.map(p=>p.f), cols=P.map(p=>p.c);
  const kinds=[...Array(np).keys()].map(i=>lobbyKind(d,i)), map=d.map&&(mapById(d.map)||{}).players===np?d.map:'';
  const keep=S;
  if(np===3) newGame(facs[0],{online:true,np:3,opps:[facs[1],facs[2]],map,cols});
  else newGame(facs[0],{online:true,opp:facs[1],map,cols});
  S.players.forEach((q,i)=>applyColor(q,cols[i]));
  S.first=0; S.pendingBegin=true; S.log=[];
  if(np===3){
    S.players.forEach((q,i)=>{ if(i>0&&kinds[i]==='cpu'){ q.cpu=true; q.diff=prefLevel; } });
    const nm=i=>`the ${FACTIONS[S.players[i].faction].name}${kinds[i]==='cpu'?' (computer)':''}`;
    addLog(`A new age begins: the ${FACTIONS[S.players[0].faction].name}, ${nm(1)} and ${nm(2)}${S.mapName?' on '+S.mapName:''}. Take a side's home castle, or wipe them off the map, and they're out. The last side standing wins.`);
    for(let i=1;i<3;i++){ const q=S.players[i], my=q.faction==='mythical'; addLog(`The ${FACTIONS[q.faction].name} start with ${catchUp(i,my?MYTH.secondMagic:SECOND_PLAYER_GOLD,3)} extra ${my?'magic':'gold'} to offset moving ${i===1?'second':'third'}.`); }
  } else {
    addLog(`A new age begins: the ${FACTIONS[S.players[0].faction].name} against the ${FACTIONS[S.players[1].faction].name}${S.mapName?' on '+S.mapName:''}. Win by taking the enemy home castle, holding ${winCastles()} castles, or wiping them off the map.`);
    if(SECOND_PLAYER_GOLD) addLog(`The ${FACTIONS[S.players[1].faction].name} start with ${SECOND_PLAYER_GOLD} extra gold to offset moving second.`);
  }
  const canon=toCanon(S,0); S=keep; if(S){ useBoard(S.players.length); syncShape(true); }
  const up={state:JSON.stringify(canon),rev:(d.rev||1)+1,status:'playing',cur:0,turn:1,hostFaction:facs[0],guestFaction:facs[1],updated:Date.now()};
  if(np===3) up.factions=facs;
  return up;
}
// whoever sees everyone ready starts the game (a lease so only one device does)
async function netLobbyTry(){
  const net=NET; if(!net||net.starting||!lobbyReady(net.doc)) return;
  net.starting=true;
  try{
    const l=await net.ref.acquire({holder:NETX.uid+':'+DEVICE,ttlMs:8000});
    if(l&&l.acquired){ const snap=await net.ref.get(), d=snap.exists?snap.data():null; if(d&&lobbyReady(d)) await net.ref.update(lobbyStart(d)); }
  }catch(e){ if(NET===net){ NETX.msg='The game could not be started. Check your connection; it starts once everyone is ready.'; renderOnline(); } }
  net.starting=false;
}
// change a seat's choice (yours, or a computer seat if you made the game)
async function netLobbySet(i,ch){
  const net=NET; if(!net||!net.doc||!net.doc.lobby) return;
  const d=net.doc, cur=lobbyPick(d,i)||lobbyPrefill(d,i,null,lobbyKind(d,i)==='cpu'), p={...cur,...ch};
  if(lobbyKind(d,i)==='cpu') p.ready=true;
  d['pick'+i]=p; renderOnline();   // shown at once; the store catches up
  try{ await net.ref.update({['pick'+i]:p,updated:Date.now()}); }catch(e){ NETX.msg='That choice could not be saved. Check your connection and try again.'; renderOnline(); return; }
  netLobbyTry();
}
async function netLobbyLeave(){
  const net=NET; if(!net||!net.doc) return; const s=net.seat, k=s===1?'guest':'guest2';
  try{ await net.ref.update({[k]:null,[k+'Dev']:null,['pick'+s]:null,updated:Date.now()}); }catch(e){}
  netClose(); NETX.view='menu'; NETX.msg=''; renderOnline();
}
function lobbyHtml(d){
  const np=lobbyNP(d), me=NET.seat, ids=seatIds(d), P=[...Array(np).keys()].map(i=>lobbyPick(d,i));
  const mp=d.map?mapById(d.map):null, open=[...Array(np).keys()].filter(i=>lobbyKind(d,i)==='friend'&&!ids[i]).length;
  const who=i=>i===me?'You':lobbyKind(d,i)==='cpu'?'The computer':!ids[i]?'Waiting for a friend to join':(np===3?(NET.names&&NET.names[i]):NET.oppName)||'Your friend';
  const rows=P.map((p,i)=>{ const F=p&&FACTIONS[p.f], C=p&&COLORS[p.c], here=lobbyKind(d,i)==='cpu'||ids[i];
    return `<li class="lb-seat${i===me?' me':''}"><span class="fs-castle ${F?'px-c-'+p.f:''}" aria-hidden="true"></span><span class="lb-txt"><b>${escH(who(i))}</b>
      <small>${here&&F?`<span class="lb-dot" style="--sw:${C?C.color:'#888'}"></span><span style="color:${C?C.ink:'inherit'}">${F.name}</span>`:'—'}</small></span>
      <span class="lb-st ${p&&p.ready?'ok':''}">${!here?'':p&&p.ready?'✓ Ready':'Choosing…'}</span></li>`; }).join('');
  const picker=(i,label)=>{ const p=P[i]||lobbyPrefill(d,i,null,lobbyKind(d,i)==='cpu'), locked=i===me&&p.ready;
    const tf=P.filter((q,j)=>j!==i&&q).map(q=>q.f), tc=P.filter((q,j)=>j!==i&&q).map(q=>q.c);
    return `<div class="lb-pick"><div class="fsx-l">${label}</div>
      <div class="fsx-facs sm">${FACTION_ORDER.map(fid=>{ const F=FACTIONS[fid], t=tf.includes(fid);
        return `<button class="fsx-fac" data-ol="lf" data-seat="${i}" data-fid="${fid}" aria-pressed="${fid===p.f}" style="--pc:${F.ink}" ${t||locked?'disabled':''} title="${t?'Taken':F.name}"><span class="fs-castle px-c-${fid}" aria-hidden="true"></span><b>${F.name}</b></button>`; }).join('')}</div>
      <div class="fsx-cols" role="group" aria-label="Color">${COLOR_ORDER.map(c=>`<button class="cp-sw" data-ol="lc" data-seat="${i}" data-c="${c}" aria-pressed="${c===p.c}" aria-label="${COLORS[c].name}" title="${COLORS[c].name}" style="--sw:${COLORS[c].color}" ${tc.includes(c)||locked?'disabled':''}></button>`).join('')}<span class="cp-n">${COLORS[p.c]?COLORS[p.c].name:''}</span></div></div>`; };
  const mine=P[me], clash=mine&&P.some((q,j)=>j!==me&&q&&(q.f===mine.f||q.c===mine.c));
  const waitOn=[...Array(np).keys()].filter(i=>i!==me&&lobbyKind(d,i)!=='cpu'&&(!ids[i]||!(P[i]&&P[i].ready)));
  return `<div class="ol-lobby">
    <div class="lb-top"><div><p class="sub">Game code</p><p class="ol-bigcode" aria-label="Game code ${d.code.split('').join(' ')}">${escH(d.code)}</p></div>
      <div class="lb-info"><b>${np} players · ${mp?escH(mp.name):'Random map'}</b>
      <small>${open?`Send your friend${open>1?'s':''} the link to this game and this code. They tap <b>Play online</b> and enter it.`:'Everyone is here. Pick your side and color, then tap Ready.'}</small></div></div>
    <ul class="lb-seats">${rows}</ul>
    ${picker(me,'Your faction and color')}
    ${me===0?[1,2].filter(i=>i<np&&lobbyKind(d,i)==='cpu').map(i=>picker(i,`The computer's side <small>seat ${i+1}</small>`)).join(''):''}
    <div class="btns lb-btns">${mine&&mine.ready
      ?`<button data-ol="lunready">Change my picks</button><span class="hint">${waitOn.length?`Waiting for ${waitOn.length>1?'the others':'your friend'}… The game starts once everyone is ready.`:'Starting…'}</span>`
      :`<button class="primary" data-ol="lready" ${!mine||clash?'disabled':''}>Ready</button>${clash?'<span class="hint">Someone else has that faction or color. Pick another.</span>':''}`}</div>
    <div class="btns"><button data-ol="menu">Back to Play online</button>${me===0?`<button data-ol="del" data-code="${escH(d.code)}">Cancel this game</button>`:`<button data-ol="lleave">Leave this game</button>`}</div>
  </div>`;
}
// a lobby game in Your games
function lobbyLine(g){
  const np=lobbyNP(g), seat=seatOf(g)??0, ids=seatIds(g), mp=g.map?mapById(g.map):null;
  const open=[...Array(np).keys()].filter(i=>lobbyKind(g,i)==='friend'&&!ids[i]).length, mine=lobbyPick(g,seat);
  const st=open?`Waiting for ${open} more player${open>1?'s':''}`:mine&&mine.ready?'Waiting for the others to be ready':'Pick your side';
  return `<li class="ol-game${!open&&!(mine&&mine.ready)?' due':''}"><span class="ol-code">${escH(g.code)}</span>
    <span class="ol-gtxt"><b>New game · choosing sides</b><small>${np} players · ${mp?escH(mp.name):'Random map'} · <span class="ol-st">${st}</span></small></span>
    <span class="ol-gbtns"><button data-ol="open" data-code="${escH(g.code)}" class="${!open&&!(mine&&mine.ready)?'primary':''}">Open</button><button class="ghost" data-ol="del" data-code="${escH(g.code)}" aria-label="Remove game ${escH(g.code)}">Remove</button></span></li>`;
}
// the online setup screen: just the players and the map (sides and colors are picked in the lobby)
function renderOnlineSetup(){
  $('#fsxTabs').innerHTML=`<button class="fsx-tab" role="tab" aria-selected="true"><span class="n">1</span><span class="lg">Players &amp; map</span><span class="sm">Setup</span></button>`;
  const list=CUSTOM_MAPS.filter(m=>m.players===fsNP), sel=list.some(m=>m.id===fsMap)?fsMap:'', tc=['red','blue','green'];
  const win=m=>{ const n=winCastlesFor(fsNP,m?m.id:''); return n?`${n} castles to win`:'last side standing'; };
  const cpu=fsNP===3&&[0,1].some(k=>fsKind(k)==='cpu');
  $('#fsxBody').innerHTML=`<div class="fsx-sec"><div class="fsx-l">Players</div><div class="fsx-np">${[2,3].map(n=>`<button class="op-b" data-np="${n}" aria-pressed="${n===fsNP}" style="--pc:var(--bone)">${n}</button>`).join('')}<span class="hint">${fsNP===3?'You and two others':'You and a friend'}</span></div></div>
    ${fsNP===3?`<div class="fsx-sec"><div class="fsx-l">Who plays the other seats</div>${[0,1].map(k=>`<div class="opick fsx-kind" role="group" aria-label="Who plays seat ${k+2}"><span class="cp-l">Seat ${k+2}</span>${[['friend','A friend'],['cpu','The computer']].map(([kk,l])=>`<button class="op-b" data-okind="${k}:${kk}" aria-pressed="${fsKind(k)===kk}" style="--pc:var(--bone)">${l}</button>`).join('')}</div>`).join('')}
      ${cpu?`<button class="fsx-more" data-fsx="level"><span class="ic">!</span><span>Difficulty: ${AI_LEVEL_NAME[prefLevel]} <small>${AI_LEVEL_NOTE[prefLevel]}</small></span></button>`:''}</div>`:''}
    <div class="fsx-sec"><div class="fsx-l">Map <small>${fsNP} players</small></div><div class="fsx-maps">
      <button class="fsx-map" data-map="" aria-pressed="${!sel}"><span class="rnd" aria-hidden="true">?</span><b>Random</b><small>a new map each game</small></button>
      ${list.map(m=>`<button class="fsx-map" data-map="${m.id}" aria-pressed="${m.id===sel}">${mapThumb(m,tc)}<b>${escH(m.name)}</b><small>${win(m)}</small></button>`).join('')}</div></div>
    <p class="hint">Once the game is made, you${fsNP===3?' and the others':' and your friend'} each pick a faction and color before it starts.</p>`;
  $('#scrFaction').classList.add('online');
  $('#fsxFoot').innerHTML=`<button data-fsx="back">Online</button><span class="sum"><b class="ol-tag">Online</b> ${fsNP} players${cpu?' · '+AI_LEVEL_NAME[prefLevel]:''} · ${sel?escH(mapById(sel).name):'Random map'}</span>`
    +`<button class="primary fs-go" data-fsx="create" ${NETX.busy||NETX.canWrite===false?'disabled':''}>Create game</button>`;
}
