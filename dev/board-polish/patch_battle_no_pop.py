# Battle transition, round 12 (Ethan, 2026-12-20): "there is a slight glitch before the battle actually starts".
# About a second after the bars faded in (just before the armies move) the soft-edge mask on the battlefield was taken off,
# and when the zoom finished the band mask and the zoom's transform were taken off the battle screen. Taking a mask or a
# transform off makes the browser redraw that layer a different way, which can show as a one-frame jump or flash. Now
# nothing about how the battle screen is drawn changes while it's on screen: the masks (fully open by then) and the
# final transform stay until the battle screen is hidden again, and are cleared then, out of sight.
def rep(s,a,b,n=1):
    assert s.count(a)==n,(a[:90],s.count(a)); return s.replace(a,b)
A=open('arena.html',encoding='utf-8').read()
A=rep(A,"else if(m.cc==='intro'){ const r=document.documentElement; r.classList.add('cctr'); r.classList.toggle('ccintro',!!m.on); clearTimeout(window.__ccIntroT); window.__ccIntroT=setTimeout(()=>r.classList.remove('cctr'),1000); }",
        "else if(m.cc==='intro'){ const r=document.documentElement; clearTimeout(window.__ccIntroT);\n    if(m.reset){ r.classList.remove('cctr','ccintro','ccmask'); }   // (sent while the battle screen is hidden)\n    else { r.classList.add('cctr','ccmask'); r.classList.toggle('ccintro',!!m.on); window.__ccIntroT=setTimeout(()=>r.classList.remove('cctr'),1000); } }")
A=rep(A,"html.ccintro .arena,html.cctr .arena{-webkit-mask-image:","html.ccmask .arena{-webkit-mask-image:")
A=rep(A,"html.cctr .arena{transition:--ccfe .8s ease,border-color .8s ease}","html.ccmask .arena{transition:--ccfe .8s ease,border-color .8s ease}   /* (the mask stays on, fully open, until the battle screen is hidden: taking it off would redraw the field)*/")
open('arena.html','w',encoding='utf-8').write(A)
s=open('index.html',encoding='utf-8').read()
s=rep(s,"""  band.cancel(); ov.classList.remove('warband');
  ov.style.transform=''; ov.style.opacity=''; ov.style.transformOrigin=''; ov.style.background=''; ov.classList.remove('arprep');""",
"""  // (the band mask, now fully open, and the last frame's transform stay until the battle screen is hidden: taking them off
  // while it's on screen makes the browser redraw it another way, a visible blip)
  ov.style.setProperty('--wb',(W0.W+200)+'px'); band.cancel(); ov.style.background=''; ov.classList.remove('arprep');""")
s=rep(s,"""  ov.style.background='transparent'; arenaPost({cc:'intro',on:1});   // the bars and buttons fade away, leaving the field over the hexes""",
"""  ov.style.setProperty('--wb',(W0.W+200)+'px'); ov.classList.add('warband');
  ov.style.background='transparent'; arenaPost({cc:'intro',on:1});   // the bars and buttons fade away, leaving the field over the hexes""")
s=rep(s,"""  arenaPost({cc:'intro',on:0});   // (back to normal, unseen, for the next battle)""","""  ov.style.removeProperty('--wb'); ov.classList.remove('warband'); arenaPost({cc:'intro',reset:1});   // (back to normal, unseen, for the next battle)""")
s=rep(s,"  warUiBack(); const ov=$('#arenaOv'); if(ov) ov.classList.remove('warband'); if(ov&&ov.style.background){ ov.style.background=''; arenaPost({cc:'intro',on:0}); }",
        "  warUiBack(); const ov=$('#arenaOv'); if(ov){ ov.classList.remove('warband'); ov.style.removeProperty('--wb'); if(ov.hidden){ ov.style.transform=''; ov.style.transformOrigin=''; } arenaPost({cc:'intro',reset:1}); } if(ov&&ov.style.background) ov.style.background='';")
s=rep(s,"  if(reducedMotion()||!WAR){ arenaPost({cc:'intro',on:0}); showArena(true); return; }","  if(reducedMotion()||!WAR){ arenaPost({cc:'intro',reset:1}); ov.style.transform=''; ov.style.transformOrigin=''; ov.classList.remove('warband'); showArena(true); return; }")
open('index.html','w',encoding='utf-8').write(s); print('ok')
