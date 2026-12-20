# Arena screen in Crown & Coin, restyled (Ethan, 2026-12-20: "Fill the screen", "Match the board's look", "Cleaner bars &
# buttons"). Only the embedded (Crown & Coin) battle mode changes layout; the grass is shared with Megaraptor Arena.
#  - Grass: the board's own hex grass (make_grass.py builds a seamless tile from HEX_TERRAIN), not the old texture.
#  - Fill the screen: the field is as big as fits between a top and a bottom bar; the ground beyond it (behind the bars and
#    at the sides) is the same ground, lined up with the field's, so the whole screen is battlefield; a soft vignette frames it.
#  - Bars & buttons in the game's own style: Oswald lettering, dark wood bars with the green inner line and black outline,
#    the game's button look, gold for the chosen order and speed; the health bar framed the same way.
import base64,re
def rep(s,a,b,n=1):
    assert s.count(a)==n,(a[:90],s.count(a)); return s.replace(a,b)
A=open('arena.html',encoding='utf-8').read()
# 1. the board's grass
g=base64.b64encode(open('dev/arena-look/arena_grass_hard.jpg','rb').read()).decode()
A=re.sub(r"(/\* )Crown & Coin's grass texture, tiled 6 across the field( \*/\s*:root\{--grass:url\('data:image/jpeg;base64,)[A-Za-z0-9+/=]+('\)\})",
         lambda m:"/* the board's own hex grass (Crown & Coin), seamless, tiled 1.33 times across the field */\n:root{--grass:url('data:image/jpeg;base64,"+g+"')}",A,count=1)
assert g[:40] in A
A=rep(A,"var(--grass) 0 0/16.667% auto repeat","var(--grass) 0 0/75% auto repeat",2)
# 2. Oswald, the game's lettering
A=rep(A,"family=Alegreya:wght@800&family=Alegreya+Sans:wght@400;500;700&display=swap","family=Alegreya:wght@800&family=Alegreya+Sans:wght@400;500;700&family=Oswald:wght@500;600;700&display=swap")
# 3. styles
k=A.index('</style>')
A=A[:k]+"""/* ---- Crown & Coin battle screen in the game's own look (Ethan, 2026-12-20) ---- */
html.emb{--hud:58px;--cc-wood:linear-gradient(180deg,#261e15,#16110c);--cc-edge:#2f4b35;--cc-out:#060907;--cc-bone:#ece4cf;--cc-lichen:#a5b49e;
  --cc-gold:#efc15a;--cc-gold2:#c9952f;--cc-ink:#2a1d05;--cc-moss2:#1d3022;--cc-font:"Oswald","Avenir Next Condensed","Arial Narrow",sans-serif}
html.emb body,html.emb button{font-family:var(--cc-font)}
html.emb .embtop b{font-family:var(--cc-font);font-weight:700;letter-spacing:.4px;color:var(--cc-bone);text-shadow:2px 2px 0 var(--cc-out)}
html.emb .embtop small{color:var(--cc-lichen);font-size:13px;letter-spacing:.2px}
html.emb .embtop .you{font-family:var(--cc-font);font-weight:600;border-radius:3px;border:2px solid var(--cc-out);box-shadow:inset 0 -3px 0 rgba(0,0,0,.3),inset 0 2px 0 rgba(255,255,255,.18);text-shadow:1px 1px 0 rgba(0,0,0,.45)}
html.emb .orders button,html.emb .ctrls .spd,html.emb .embend button{font-family:var(--cc-font);font-weight:600;letter-spacing:.3px;color:var(--cc-bone);background:var(--cc-moss2);
  border:2px solid var(--cc-out);border-radius:3px;box-shadow:inset 0 -3px 0 rgba(0,0,0,.35),inset 0 2px 0 rgba(236,228,207,.07)}
html.emb .orders button:hover:not(:disabled),html.emb .ctrls .spd:hover:not(:disabled){background:#243a29}
html.emb .orders button[aria-pressed="true"],html.emb .ctrls .spd[aria-pressed="true"],html.emb .embend button{background:var(--cc-gold);color:var(--cc-ink);box-shadow:inset 0 -3px 0 var(--cc-gold2),inset 0 2px 0 rgba(255,255,255,.35)}
html.emb .hp-track{border-radius:3px;border:2px solid var(--cc-out);box-shadow:0 0 0 2px var(--cc-edge),inset 0 2px 4px rgba(0,0,0,.45);background:#0d130f}
html.emb .hp-num{font-family:var(--cc-font);font-weight:600;font-size:15px}
html.emb .hp-res{font-family:var(--cc-font);font-weight:500;font-size:13px;color:var(--cc-lichen)}
html.emb .hp-mid{background:var(--cc-bone);box-shadow:0 0 0 1px var(--cc-out)}
html.emb .status{font-family:var(--cc-font);font-weight:500;color:var(--cc-bone)}
html.emb .embend .card{background:var(--cc-wood);border:2px solid var(--cc-edge);box-shadow:0 0 0 2px var(--cc-out),0 10px 30px rgba(0,0,0,.55);border-radius:4px;color:var(--cc-bone)}
html.emb .embend h2{font-family:var(--cc-font);font-weight:700;letter-spacing:.5px;text-shadow:2px 2px 0 var(--cc-out)}
html.emb .embend p{color:var(--cc-lichen)}
/* the full-screen layout (not a phone on its side, nor an upright phone) */
#embground{display:none}
html.emb:not(.short):not(.sideways) body{padding:0;height:100vh;background:#16241a}
html.emb:not(.short):not(.sideways) .wrap{position:relative;max-width:none;width:100vw;height:100vh;margin:0;display:block}
html.emb:not(.short):not(.sideways) #embground{display:block;position:fixed;inset:0;z-index:0;pointer-events:none}
html.emb:not(.short):not(.sideways) #embvig{position:fixed;inset:0;z-index:3;pointer-events:none;box-shadow:inset 0 0 160px 20px rgba(0,0,0,.42)}
html.emb:not(.short):not(.sideways) #arena{position:absolute;z-index:1;border:0;border-radius:0;width:var(--fw,100vw);left:calc((100vw - var(--fw,100vw))/2);top:calc((100vh - var(--fw,100vw)*.6)/2)}
html.emb:not(.short):not(.sideways) #embtop{position:absolute;z-index:5;left:0;right:0;top:0;height:var(--hud);padding:0 18px;box-sizing:border-box;flex-wrap:nowrap;
  background:var(--cc-wood);border-bottom:2px solid var(--cc-edge);box-shadow:0 2px 0 var(--cc-out),0 6px 16px rgba(0,0,0,.35)}
html.emb:not(.short):not(.sideways) #embtop b{font-size:21px}
html.emb:not(.short):not(.sideways) #hpbar{position:absolute;z-index:6;top:5px;left:50%;translate:-50% 0;width:min(44vw,560px);gap:2px}
html.emb:not(.short):not(.sideways) .hp-track{height:22px}
html.emb:not(.short):not(.sideways) .battle>.row{position:absolute;z-index:5;left:0;right:0;bottom:0;height:var(--hud);padding:0 18px;box-sizing:border-box;margin:0;flex-wrap:nowrap;
  background:var(--cc-wood);border-top:2px solid var(--cc-edge);box-shadow:0 -2px 0 var(--cc-out),0 -6px 16px rgba(0,0,0,.35)}
html.emb:not(.short):not(.sideways) #status{font-size:13px;flex:0 1 32vw;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
html.emb:not(.short):not(.sideways) .ctrls{gap:6px}
html.emb:not(.short):not(.sideways) .ctrls .spd{min-height:36px;padding:4px 12px;font-size:15px}
html.emb:not(.short):not(.sideways) #orders{position:absolute;z-index:6;bottom:8px;left:50%;translate:-50% 0;width:min(40vw,460px);margin:0;border:0;border-radius:0;overflow:visible;background:none;gap:8px}
html.emb:not(.short):not(.sideways) #orders button{min-height:40px;padding:5px 0;font-size:17px;border-radius:3px}
html.emb:not(.short):not(.sideways) #orders button+button{border-left:2px solid var(--cc-out)}
"""+A[k:]
# 4. the layout's numbers, the ground beyond the field and the vignette
A=rep(A,"""function embLayout(){
  if(!EMB) return; const W=innerWidth, H=innerHeight, root=document.documentElement;
  const short=H<600&&W>H*1.35; root.classList.toggle('short',short);""","""function embLayout(){
  if(!EMB) return; const W=innerWidth, H=innerHeight, root=document.documentElement;
  const short=H<600&&W>H*1.35; root.classList.toggle('short',short);
  if(!short){ root.style.setProperty('--fw',Math.floor(Math.min(W,(H-2*58)*5/3))+'px');   // the field: as big as fits between the bars
    if(!document.getElementById('embground')){ const g=document.createElement('div'); g.id='embground'; const v=document.createElement('div'); v.id='embvig'; document.body.prepend(g); document.body.append(v); }
    requestAnimationFrame(embGround); }""")
A=rep(A,"addEventListener('resize',embLayout);","""addEventListener('resize',embLayout);
// the ground beyond the field (under the bars and at the sides): the field's own ground, sized and lined up with it, so
// the whole screen reads as one battlefield
function embGround(){
  const g=document.getElementById('embground'), a=document.getElementById('arena'); if(!g||!a) return;
  const cs=getComputedStyle(a), r=a.getBoundingClientRect(), w=r.width, h=r.height; if(!w) return;
  const pct=(v,of)=>v.endsWith('%')?(parseFloat(v)/100*of)+'px':v;
  const sizes=cs.backgroundSize.split(',').map(z=>{ z=z.trim(); if(z==='cover'||z==='contain') return w+'px '+h+'px'; const [x,y='auto']=z.split(/\\s+/); return pct(x,w)+' '+pct(y,h); });
  g.style.backgroundColor=cs.backgroundColor; g.style.backgroundImage=cs.backgroundImage; g.style.backgroundSize=sizes.join(',');
  g.style.backgroundPosition=sizes.map(()=>r.left+'px '+r.top+'px').join(','); g.style.backgroundRepeat=sizes.map(()=>'repeat').join(',');
  g.style.scale=a.classList.contains('mirror')?'-1 1':'';   // the field is centred, so mirroring about the screen's middle lines up
}""")
A=rep(A,"arena.classList.toggle('rocky',MAP==='mountain'); arena.classList.toggle('forest',MAP==='trees'||MAP==='ferns');",
        "arena.classList.toggle('rocky',MAP==='mountain'); arena.classList.toggle('forest',MAP==='trees'||MAP==='ferns'); if(EMB) requestAnimationFrame(embGround);")
open('arena.html','w',encoding='utf-8').write(A); print('ok')
