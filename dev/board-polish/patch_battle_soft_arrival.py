# Battle transition, round 10 (Ethan, 2026-12-20): "I like that transition but the going from hexes to the arena is sudden.
# I want it to be more of a natural clean transition".
# The whole battle screen (dark background, title, health bars, buttons) used to fade in at once over the hexes. Now it
# arrives in two steps: first only the battlefield's grass and armies fade in over the two hexes, with soft edges and no
# frame, so grass dissolves into grass; once the camera has stopped, the dark background, bars and buttons fade in around it
# and the field's edges firm up. Leaving the battle runs it backwards. Driven by a new 'intro' message to the arena.
def rep(s,a,b,n=1):
    assert s.count(a)==n,(a[:90],s.count(a)); return s.replace(a,b)
A=open('arena.html',encoding='utf-8').read()
A=rep(A,"else if(m.cc==='go') embGo();",
 "else if(m.cc==='go') embGo();\n  else if(m.cc==='intro'){ const r=document.documentElement; r.classList.add('cctr'); r.classList.toggle('ccintro',!!m.on); clearTimeout(window.__ccIntroT); window.__ccIntroT=setTimeout(()=>r.classList.remove('cctr'),1000); }   // Crown & Coin's way into a battle: the field alone first, then the rest")
k=A.index('</style>')
A=A[:k]+"""/* Crown & Coin's way into a battle (the 'intro' message): only the battlefield shows, on a see-through page, its edges
   feathered into the board's own hexes below; then the frame, bars and buttons fade in around it */
@property --ccfe{syntax:'<length>';inherits:true;initial-value:0px}
html.ccintro,html.ccintro body{background:transparent!important}
html.ccintro body :not(:has(.arena)):not(.arena):not(.arena *){opacity:0!important}
html.cctr body{transition:background-color .8s ease}
html.cctr body :not(:has(.arena)):not(.arena):not(.arena *){transition:opacity .8s ease!important}
html.ccintro .arena{border-color:transparent;--ccfe:70px}
html.ccintro .arena,html.cctr .arena{-webkit-mask-image:linear-gradient(to right,transparent,#000 var(--ccfe),#000 calc(100% - var(--ccfe)),transparent),linear-gradient(to bottom,transparent,#000 var(--ccfe),#000 calc(100% - var(--ccfe)),transparent);-webkit-mask-composite:source-in;mask-composite:intersect}
html.cctr .arena{transition:--ccfe .8s ease,border-color .8s ease}
"""+A[k:]
open('arena.html','w',encoding='utf-8').write(A)
s=open('index.html',encoding='utf-8').read()
s=rep(s,"const WAR_T={in:4800, out:3300, hold:700};","const WAR_T={in:4800, out:3300, hold:700, frame:850};   // frame: the arena's bars and buttons fading in round the field")
# in: the field alone, then the frame
s=rep(s,"""  ov.style.transition='none'; ov.style.clipPath=''; ov.style.transformOrigin=`${fx}px ${fy}px`; ov.style.opacity='0';
  // the arena rides the same zoom as the board and fades in over its last stretch, arriving at its own size as it stops""",
"""  ov.style.transition='none'; ov.style.clipPath=''; ov.style.transformOrigin=`${fx}px ${fy}px`; ov.style.opacity='0';
  ov.style.background='transparent'; arenaPost({cc:'intro',on:1});   // the battlefield alone at first, soft-edged, over the hexes
  // the arena rides the same zoom as the board and fades in over its last stretch, arriving at its own size as it stops""")
s=rep(s,"""  await Promise.all([WAR_Z, run.done]); if(WAR!==W0) return;
  ov.style.transform=''; ov.style.opacity=''; ov.style.transformOrigin=''; ov.classList.remove('arprep');
}""","""  await Promise.all([WAR_Z, run.done]); if(WAR!==W0) return;
  ov.style.transform=''; ov.style.opacity=''; ov.style.transformOrigin='';
  arenaPost({cc:'intro',on:0});   // then the frame, bars and buttons fade in around the field
  await new Promise(r=>setTimeout(r,WAR_T.frame)); if(WAR!==W0) return;
  ov.style.background=''; ov.classList.remove('arprep');
}""")
# out: the frame goes first, then the field fades as the board pulls out
s=rep(s,"""  ov.style.transition='none'; ov.style.clipPath=''; ov.style.transformOrigin=`${fx}px ${fy}px`; ov.style.opacity='1'; ov.style.transform=ovCss(W0.full);
  $('#app').classList.remove('warzoom');""","""  ov.style.transition='none'; ov.style.clipPath=''; ov.style.transformOrigin=`${fx}px ${fy}px`; ov.style.opacity='1'; ov.style.transform=ovCss(W0.full);
  ov.style.background='transparent'; arenaPost({cc:'intro',on:1});   // the bars and buttons fade away, leaving the field over the hexes
  await new Promise(r=>setTimeout(r,WAR_T.frame)); if(WAR!==W0) return;
  $('#app').classList.remove('warzoom');""")
s=rep(s,"""  ov.hidden=true; ov.style.transition=''; ov.style.clipPath=''; ov.style.transform=''; ov.style.opacity=''; ov.style.transformOrigin=''; ov.classList.remove('arprep');
  warReset();
}""","""  ov.hidden=true; ov.style.transition=''; ov.style.clipPath=''; ov.style.transform=''; ov.style.opacity=''; ov.style.transformOrigin=''; ov.style.background=''; ov.classList.remove('arprep');
  arenaPost({cc:'intro',on:0});   // (back to normal, unseen, for the next battle)
  warReset();
}""")
# any battle shown without the transition: make sure the arena isn't left in intro mode
s=rep(s,"  if(reducedMotion()||!WAR){ showArena(true); return; }","  if(reducedMotion()||!WAR){ arenaPost({cc:'intro',on:0}); showArena(true); return; }")
s=rep(s,"  warUiBack(); const m=$('#map'); if(m){","  warUiBack(); const ov=$('#arenaOv'); if(ov&&ov.style.background){ ov.style.background=''; arenaPost({cc:'intro',on:0}); }\n  const m=$('#map'); if(m){")
s=rep(s,"  await Promise.all([WAR_Z, run.done]); if(WAR!==W0) return;\n  ov.style.transform=''; ov.style.opacity=''; ov.style.transformOrigin='';\n  arenaPost({cc:'intro',on:0});   // then the frame, bars and buttons fade in around the field\n  await new Promise(r=>setTimeout(r,WAR_T.frame)); if(WAR!==W0) return;\n  ov.style.background=''; ov.classList.remove('arprep');","  // once the camera has all but settled (its last stretch is a long, near-still glide), the frame, bars and buttons fade in round the field\n  const left=fade&&run.an.startTime!=null?run.an.startTime+WAR_T.in*.72-document.timeline.currentTime:0;\n  await new Promise(r=>setTimeout(r,Math.max(0,left))); if(WAR!==W0) return;\n  arenaPost({cc:'intro',on:0});\n  await Promise.all([WAR_Z, run.done, new Promise(r=>setTimeout(r,WAR_T.frame))]); if(WAR!==W0) return;\n  ov.style.transform=''; ov.style.opacity=''; ov.style.transformOrigin=''; ov.style.background=''; ov.classList.remove('arprep');")
open('index.html','w',encoding='utf-8').write(s); print('ok')
