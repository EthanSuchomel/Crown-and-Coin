"""Ethan, 2026-12-05: online games are made with just the players and map; then everyone picks their own faction
and color in a lobby. Usage: python3 patch_lobby.py index.html"""
import sys, os
p=sys.argv[1]; D=os.path.dirname(os.path.abspath(__file__))
s=open(p,encoding='utf8').read()
def rep(a,b,n=1):
    global s
    c=s.count(a); assert c==n,(c,a[:120]); s=s.replace(a,b)
JS=open(D+'/lobby.js',encoding='utf8').read()
rep("async function netCreate(){\n", JS+"async function netCreate(){\n")
# the setup screen online: players and map only
rep("function renderFactionScreen(){\n  const {facs,cols}=fsSides(), lv=prefLevel;",
    "function renderFactionScreen(){\n  if(fsOnline) return renderOnlineSetup();\n  const {facs,cols}=fsSides(), lv=prefLevel;")
rep("    else if(k==='create'){ NETX.map=(mapById(fsMap)||{}).players===fsNP?fsMap:''; NETX.cols=fsSides().cols; fsLeaveOnline(); openOnline(); netCreate(); }",
    "    else if(k==='create'){ NETX.map=(mapById(fsMap)||{}).players===fsNP?fsMap:''; fsLeaveOnline(); openOnline(); netCreate(); }")
rep("    else if(k==='back'){ if(fsTab) {", "    else if(k==='back'){ if(fsTab&&!fsOnline) {")
# making the game: a lobby, no board yet
a=s.index("    const keep=S, np=NETX.np===3?3:2, kinds=['me',...NETX.kinds];")
b=s.index("    NETX.view=friends?'wait':'menu'; netOpen(code,0);")
s=s[:a]+"""    const np=NETX.np===3?3:2, kinds=np===3?['me',...NETX.kinds.slice(0,2).map(k=>k==='cpu'?'cpu':'friend')]:['me','friend'];
    const map=NETX.map&&(mapById(NETX.map)||{}).players===np?NETX.map:'', now=Date.now();
    const doc={code,host:NETX.uid,hostDev:DEVICE,guest:null,guestDev:null,lobby:1,np,kinds,map,status:'waiting',rev:1,state:null,cur:0,turn:0,winner:null,created:now,updated:now};
    if(np===3) Object.assign(doc,{guest2:null,guest2Dev:null});
    doc.pick0=lobbyPrefill(doc,0,NETX.pick,false);
    for(let i=1;i<np;i++) if(kinds[i]==='cpu') doc['pick'+i]=lobbyPrefill(doc,i,null,true);
    await ref.set(doc);
    NETX.view='wait'; netOpen(code,0);"""+s[b+len("    NETX.view=friends?'wait':'menu'; netOpen(code,0);"):]
# joining a lobby (2 players): take the seat, the game starts from the lobby
rep("""          if(d.guest) NETX.msg=`Game ${code} already has two players.`;
          else{""","""          if(d.guest) NETX.msg=`Game ${code} already has two players.`;
          else if(d.lobby){ const up={guest:NETX.uid,guestDev:DEVICE,updated:Date.now()}; up.pick1=lobbyPrefill({...d,pick1:null},1,NETX.pick,false);
            await ref.update(up); NETX.code=''; NETX.view='wait'; netOpen(code,1); }
          else{""")
rep("""  if(open.length===1){ up.status='playing'; up.rev=(d.rev||1)+1; }   // the last seat filled: the game starts on everyone's screen
  await ref.update(up); NETX.code=''; netOpen(code,i);""","""  if(d.lobby) up['pick'+i]=lobbyPrefill({...d,['pick'+i]:null},i,NETX.pick,false);   // a lobby: pick your side there
  else if(open.length===1){ up.status='playing'; up.rev=(d.rev||1)+1; }   // the last seat filled: the game starts on everyone's screen
  await ref.update(up); NETX.code=''; if(d.lobby) NETX.view='wait'; netOpen(code,i);""")
# the lobby on the waiting screen; whoever sees everyone ready starts it
rep("  if(d.status==='waiting'){ NETX.view='wait'; renderOnline(); return; }",
    "  if(d.status==='waiting'){ NETX.view='wait'; renderOnline(); if(d.lobby) netLobbyTry(); return; }")
rep("""  if(NETX.view==='wait'&&NET){
    const code=NET.code;""","""  if(NETX.view==='wait'&&NET&&NET.doc&&NET.doc.lobby){ B.innerHTML=head+msg+lobbyHtml(NET.doc); return; }
  if(NETX.view==='wait'&&NET){
    const code=NET.code;""")
rep("""function gameLine(g){
  if(g.np===3) return gameLine3(g);""","""function gameLine(g){
  if(g.lobby&&g.status==='waiting') return lobbyLine(g);
  if(g.np===3) return gameLine3(g);""")
rep("""  const fh=FACTIONS[g.hostFaction], fg=FACTIONS[guestFac(g)];""","""  if(g.lobby&&g.status==='waiting'){ openInfo('Which side is this device?',`<p>Both seats of game ${escH(g.code)} are played from your account. Pick the seat you play on this device.</p>`,
    [{label:'Seat 1 (made the game)',fn:()=>{ NETX.view='wait'; netOpen(g.code,0); renderOnline(); }},{label:'Seat 2',primary:true,fn:()=>{ NETX.view='wait'; netOpen(g.code,1); renderOnline(); }}]); return; }
  const fh=FACTIONS[g.hostFaction], fg=FACTIONS[guestFac(g)];""")
# the lobby's buttons
rep("""  else if(k==='del') netDelete(b.dataset.code);
});""","""  else if(k==='del') netDelete(b.dataset.code);
  else if(k==='lf'||k==='lc'){ const i=+b.dataset.seat; if(!NET||!NET.doc) return; if(i!==NET.seat&&!(NET.seat===0&&lobbyKind(NET.doc,i)==='cpu')) return;
    netLobbySet(i,k==='lf'?{f:b.dataset.fid,ready:false}:{c:b.dataset.c,ready:false}); }
  else if(k==='lready'&&NET) netLobbySet(NET.seat,{ready:true});
  else if(k==='lunready'&&NET) netLobbySet(NET.seat,{ready:false});
  else if(k==='lleave') netLobbyLeave();
});""")
rep("""<section class="ol-box"><h3>New game</h3><p class="hint">Set it up like a game against the computer: your side and color, who your friend plays, then the map.</p>
      <div class="ol-last"><span class="fs-castle px-c-${pick}" aria-hidden="true"></span><span><b style="color:${FACTIONS[pick].ink}">${FACTIONS[pick].name}</b><small>${NETX.np===3?'3 players':'2 players'}</small></span></div>""",
"""<section class="ol-box"><h3>New game</h3><p class="hint">Pick the number of players and the map. Then you and your friend each choose your own faction and color.</p>""")
CSS="""
#scrOnline .ol-lobby{display:flex;flex-direction:column;gap:.8em}
#scrOnline .lb-top{display:flex;align-items:center;gap:1.2em;flex-wrap:wrap}
#scrOnline .lb-top .sub{margin:0}
#scrOnline .lb-top .ol-bigcode{margin:0}
#scrOnline .lb-info{display:flex;flex-direction:column;gap:.2em;flex:1;min-width:14em}
#scrOnline .lb-info b{font-family:var(--cz);letter-spacing:.03em}
#scrOnline .lb-info small{color:#bfae88}
#scrOnline .lb-seats{list-style:none;margin:0;padding:0;display:flex;flex-direction:column;gap:.35em}
#scrOnline .lb-seat{display:flex;align-items:center;gap:.7em;background:rgba(12,9,6,.6);border:1px solid #6b4d1c;border-radius:4px;padding:.3em .7em}
#scrOnline .lb-seat.me{border-color:#d9b25a}
#scrOnline .lb-seat .fs-castle{width:3.4em;height:2.4em;background-size:contain;background-repeat:no-repeat;background-position:center bottom;flex:none}
#scrOnline .lb-txt{display:flex;flex-direction:column;flex:1;min-width:0}
#scrOnline .lb-txt small{display:flex;align-items:center;gap:.4em;color:#bfae88}
#scrOnline .lb-dot{width:.8em;height:.8em;border-radius:50%;background:var(--sw);display:inline-block;box-shadow:0 0 0 1px #000}
#scrOnline .lb-st{font-size:.9em;color:#bfae88;white-space:nowrap}
#scrOnline .lb-st.ok{color:#9fe07a;font-weight:700}
#scrOnline .lb-pick{display:flex;flex-direction:column;gap:.45em}
#scrOnline .lb-pick .fsx-facs{grid-template-columns:repeat(4,minmax(0,1fr))}
#scrOnline .lb-pick button.fsx-fac{flex-direction:column;gap:.2em;padding:.4em .3em}
#scrOnline .lb-pick button.fsx-fac[aria-pressed="true"]{border-color:#e9c46a;box-shadow:0 0 0 2px #120c06,0 0 0 4px #e9c46a}
#scrOnline .lb-pick .fsx-fac .fs-castle{width:100%;height:2.8em;background-size:contain;background-repeat:no-repeat;background-position:center bottom}
#scrOnline .lb-pick .fsx-fac b{font-size:.95em;color:var(--pc)}
#scrOnline .lb-pick button.cp-sw{width:2.1em;height:2.1em;padding:0;border-radius:50%;background:var(--sw);border:2px solid #120c06;box-shadow:0 0 0 2px #6b4d1c}
#scrOnline .lb-pick button.cp-sw:hover:not(:disabled){background:var(--sw)}
#scrOnline .lb-pick button.cp-sw[aria-pressed="true"]{box-shadow:0 0 0 2px #120c06,0 0 0 4px #e4d6b4}
#scrOnline .lb-pick button:disabled{opacity:.35}
#scrOnline .lb-btns{align-items:center;gap:.8em;flex-wrap:wrap}
#scrOnline .lb-btns .hint{margin:0}
@media (max-width:600px){ #scrOnline .lb-pick .fsx-facs{grid-template-columns:repeat(2,minmax(0,1fr))} }
"""
rep("#scrOnline .ol-last{display:flex;align-items:center;gap:.7em}", "#scrOnline .ol-last{display:flex;align-items:center;gap:.7em}"+CSS)
open(p,'w',encoding='utf8').write(s); print('lobby ok')
