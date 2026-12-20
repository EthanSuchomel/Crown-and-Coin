# Battle transition, round 11 (Ethan, 2026-12-20): "thats better. Have the arena take over the screen a little more of a
# clean transition". The battlefield now opens out of the border itself: a soft-edged band, centred on the hexes' shared
# border, widens left and right until the arena covers the whole screen (the field first, the frame, bars and buttons
# fading in as the band passes the field's edges). Leaving, the band closes back onto the border as the board pulls out.
def rep(s,a,b,n=1):
    assert s.count(a)==n,(a[:90],s.count(a)); return s.replace(a,b)
s=open('index.html',encoding='utf-8').read()
k=s.index('</style>\n</head>') if '</style>\n</head>' in s else None
css="""/* the battle opening out of the hexes' shared border: a soft-edged band (half-width --wb) about the border's line (--bx) */
@property --wb{syntax:'<length>';inherits:false;initial-value:0px}
#arenaOv.warband{-webkit-mask-image:linear-gradient(to right,transparent calc(var(--bx,50%) - var(--wb) - 170px),#000 calc(var(--bx,50%) - var(--wb)),#000 calc(var(--bx,50%) + var(--wb)),transparent calc(var(--bx,50%) + var(--wb) + 170px));mask-image:linear-gradient(to right,transparent calc(var(--bx,50%) - var(--wb) - 170px),#000 calc(var(--bx,50%) - var(--wb)),#000 calc(var(--bx,50%) + var(--wb)),transparent calc(var(--bx,50%) + var(--wb) + 170px))}
"""
i=s.index('</head>'); j=s.rindex('</style>',0,i); s=s[:j]+css+s[j:]
s=rep(s,"const WAR_T={in:4800, out:3300, hold:700, frame:850};",
        "const WAR_T={in:4800, out:3300, hold:700, frame:850, band:2450, open:2100, shut:1400};   // band: when (into the zoom) the arena starts to open out of the border; open/shut: how long the band takes")
s=rep(s,"""  ov.style.background='transparent'; arenaPost({cc:'intro',on:1});   // the battlefield alone at first, soft-edged, over the hexes
  // the arena rides the same zoom as the board and fades in over its last stretch, arriving at its own size as it stops
  const fade=W0.cam&&W0.cam.playState!=='finished';
  const run=warRun(ov,camKeys(W0.id,W0.full,u=>({opacity:fade?sstep(.8,.985,u):1}),WAR_ROT_IN),WAR_T.in,WAR_EASE_IN);
  if(fade){ try{ await W0.cam.ready; run.an.startTime=W0.cam.startTime; }catch(e){} }   // frame for frame with the board
  else run.an.currentTime=WAR_T.in-450;   // the camera got there first (the arena was slow to load): a short fade
  W0.open=true;
  // once the camera has all but settled (its last stretch is a long, near-still glide), the frame, bars and buttons fade in round the field
  const left=fade&&run.an.startTime!=null?run.an.startTime+WAR_T.in*.72-document.timeline.currentTime:0;
  await new Promise(r=>setTimeout(r,Math.max(0,left))); if(WAR!==W0) return;
  arenaPost({cc:'intro',on:0});
  await Promise.all([WAR_Z, run.done, new Promise(r=>setTimeout(r,WAR_T.frame))]); if(WAR!==W0) return;
  ov.style.transform=''; ov.style.opacity=''; ov.style.transformOrigin=''; ov.style.background=''; ov.classList.remove('arprep');
}""","""  ov.style.background='transparent'; arenaPost({cc:'intro',on:1});   // the battlefield alone at first, soft-edged, over the hexes
  ov.style.setProperty('--bx',fx+'px'); ov.classList.add('warband');   // and only along the border, to begin with
  // the arena rides the same zoom as the board; over its last stretch it opens out of the border to fill the screen
  const fade=W0.cam&&W0.cam.playState!=='finished', Wb=W0.W+200;
  const run=warRun(ov,camKeys(W0.id,W0.full,u=>({opacity:fade?sstep(.76,.84,u):1}),WAR_ROT_IN),WAR_T.in,WAR_EASE_IN);
  const band=ov.animate([{'--wb':'0px'},{'--wb':Wb+'px'}],{duration:WAR_T.open,easing:'cubic-bezier(.45,0,.3,1)',fill:'forwards'}); W0.anims.push(band);
  if(fade){ try{ await W0.cam.ready; run.an.startTime=W0.cam.startTime; band.startTime=W0.cam.startTime+WAR_T.band; }catch(e){} }   // frame for frame with the board
  else { run.an.currentTime=WAR_T.in-450; band.currentTime=WAR_T.open*.4; }   // the camera got there first (the arena was slow to load): quicker
  W0.open=true;
  // as the band passes the field's edges, the frame, bars and buttons fade in round it
  const left=band.startTime!=null?band.startTime+WAR_T.open*.5-document.timeline.currentTime:0;
  await new Promise(r=>setTimeout(r,Math.max(0,left))); if(WAR!==W0) return;
  arenaPost({cc:'intro',on:0});
  await Promise.all([WAR_Z, run.done, band.finished.catch(()=>{}), new Promise(r=>setTimeout(r,WAR_T.frame))]); if(WAR!==W0) return;
  band.cancel(); ov.classList.remove('warband');
  ov.style.transform=''; ov.style.opacity=''; ov.style.transformOrigin=''; ov.style.background=''; ov.classList.remove('arprep');
}""")
s=rep(s,"""  $('#app').classList.remove('warzoom'); WAR_HEX=null; try{ renderWarMarks(); }catch(e){}
  const d=warRun(ov,camKeys(W0.full,W0.id,u=>({opacity:1-sstep(.005,.17,u)}),WAR_ROT_OUT),WAR_T.out,WAR_EASE_OUT), e=warRun(m,camKeys(W0.full,W0.id,null,WAR_ROT_OUT),WAR_T.out,WAR_EASE_OUT);
  await Promise.all([d.done,e.done]);""","""  $('#app').classList.remove('warzoom'); WAR_HEX=null; try{ renderWarMarks(); }catch(e){}
  // the battlefield closes back onto the border as the board starts to pull out
  ov.style.setProperty('--bx',fx+'px'); ov.classList.add('warband');
  const band=ov.animate([{'--wb':(W0.W+200)+'px'},{'--wb':'0px'}],{duration:WAR_T.shut,easing:'cubic-bezier(.5,0,.7,1)',fill:'forwards'}); W0.anims.push(band);
  const d=warRun(ov,camKeys(W0.full,W0.id,u=>({opacity:1-sstep(.06,.16,u)}),WAR_ROT_OUT),WAR_T.out,WAR_EASE_OUT), e=warRun(m,camKeys(W0.full,W0.id,null,WAR_ROT_OUT),WAR_T.out,WAR_EASE_OUT);
  await Promise.all([d.done,e.done]); band.cancel(); ov.classList.remove('warband');""")
s=rep(s,"  warUiBack(); const ov=$('#arenaOv'); if(ov&&ov.style.background){ ov.style.background=''; arenaPost({cc:'intro',on:0}); }",
        "  warUiBack(); const ov=$('#arenaOv'); if(ov) ov.classList.remove('warband'); if(ov&&ov.style.background){ ov.style.background=''; arenaPost({cc:'intro',on:0}); }")
open('index.html','w',encoding='utf-8').write(s); print('ok')
