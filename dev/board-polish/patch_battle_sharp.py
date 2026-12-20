# Battle transition, round 7 (Ethan, 2026-12-20): "Is there a reason why its so blurry?"
# The board is moved as one GPU layer (will-change: transform). The browser paints that layer once, at the size it is when
# the move starts, and then only stretches the picture: zoomed 7x, the board was a 7x-stretched picture of the small board.
# Now the camera has the browser paint the board again each time the zoom has grown (or shrunk) by 1.6x since the last
# paint, and drops the layer whenever the camera stops, so the board is painted sharp at the size it is shown.
def rep(s,a,b,n=1):
    assert s.count(a)==n,(a[:90],s.count(a)); return s.replace(a,b)
s=open('index.html',encoding='utf-8').read()
s=rep(s,"""function mapMove(m,to,D,ease){ return new Promise(res=>{ cancelAnimationFrame(_camRaf); const from=CAM||WAR.id, f=ez(ease), t0=performance.now();
  m.style.transition='none';""","""function mapMove(m,to,D,ease){ return new Promise(res=>{ cancelAnimationFrame(_camRaf); const from=CAM||WAR.id, f=ez(ease), t0=performance.now();
  m.style.transition='none'; m.style.willChange='transform'; let rs=from.s, fresh=0;   // rs: the zoom the board's layer was last painted at""")
s=rep(s,"""    CAM={x:from.x+(to.x-from.x)*u, y:from.y+(to.y-from.y)*u, a:from.a+(to.a-from.a)*u, s:Math.exp(ls)}; m.style.transform=camCss(CAM);
    if(now-t0<D) _camRaf=requestAnimationFrame(step); else res(); };""","""    CAM={x:from.x+(to.x-from.x)*u, y:from.y+(to.y-from.y)*u, a:from.a+(to.a-from.a)*u, s:Math.exp(ls)}; m.style.transform=camCss(CAM);
    if(fresh&&!--fresh) m.style.willChange='transform';   // back on the GPU, painted afresh at this zoom
    else if(!fresh&&(CAM.s/rs>1.6||rs/CAM.s>1.6)){ rs=CAM.s; fresh=1; m.style.willChange='auto'; }   // one frame off it: painted sharp at this size
    if(now-t0<D) _camRaf=requestAnimationFrame(step); else { m.style.willChange='auto'; res(); } };""")
s=rep(s,"  CAM=null; m.style.overflow='visible'; m.style.transformOrigin='0 0'; m.style.willChange='transform'; m.style.transition='none';",
        "  CAM=null; m.style.overflow='visible'; m.style.transformOrigin='0 0'; m.style.transition='none';")
open('index.html','w',encoding='utf-8').write(s); print('ok')
