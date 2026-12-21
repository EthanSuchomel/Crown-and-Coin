# Bigger cards in the hand, as in the mockup (Ethan, 2026-12-20: "make the cards to choose from a little bigger ... I liked
# how big they were in the example"). The mockup's card at 1440x900: 236 px wide, 14 px padding, a 54 px picture,
# a 17 px name, action rows with 28 px icons and 16 px words, 18 px between cards, the picked one lifted 16 px.
import sys
p='index.html'; s=open(p).read()
def rep(a,b):
    global s
    if s.count(a)!=1: sys.exit('not found: '+a[:80])
    s=s.replace(a,b)
def rule(sel,new):   # replace the whole CSS rule that starts with sel
    global s
    i=s.index(sel); j=s.index('}',i)+1; s=s[:i]+new+s[j:]
rule("#stage.lookA .handlist{grid-area:cards;","#stage.lookA .handlist{grid-area:cards;flex:none;display:flex;flex-direction:row;align-items:flex-end;justify-content:center;gap:1.1em;min-height:0;min-width:0}")
rule(".hcard{position:relative;",".hcard{position:relative;display:flex;flex-direction:column;align-items:stretch;flex:none;width:min(14.75em,calc((100vw - 11em)/3));transition:translate .2s ease}")   # (a set width: the hand's row takes the cards' full size, narrower only on a narrow screen)
rule(".hcard.up{",".hcard.up{translate:0 -1em}")
s=s.replace("#stage.lookA .handlist .gcard{flex:none;display:grid;grid-template-columns:3em minmax(0,1fr);grid-template-areas:\"art name\" \"acts acts\";align-items:center;gap:.45em .55em;\n  padding:.6em .65em .65em;border-radius:12px;",
            "#stage.lookA .handlist .gcard{flex:none;display:grid;grid-template-columns:3.4em minmax(0,1fr);grid-template-areas:\"art name\" \"acts acts\";align-items:center;gap:.75em .65em;\n  padding:.875em;border-radius:14px;")
assert "grid-template-columns:3.4em minmax(0,1fr)" in s, 'card rule'
rep("#stage.lookA .handlist .gcard .cart{grid-area:art;width:3em;height:3em;","#stage.lookA .handlist .gcard .cart{grid-area:art;width:3.4em;height:3.4em;")
rep("#stage.lookA .handlist .gcard .cname{grid-area:name;margin:0;font-size:1.02em;","#stage.lookA .handlist .gcard .cname{grid-area:name;margin:0;font-size:1.08em;")
rep("#stage.lookA .handlist .acts{grid-area:acts;display:flex;flex-direction:column;gap:.3em}","#stage.lookA .handlist .acts{grid-area:acts;display:flex;flex-direction:column;gap:.38em}")
rep("#stage.lookA .handlist .gcard .act{display:flex;align-items:center;gap:.5em;padding:.22em .5em;","#stage.lookA .handlist .gcard .act{display:flex;align-items:center;gap:.56em;padding:.3em .5em;")
s=s.replace("#stage.lookA .handlist .gcard .act{display:flex;align-items:center;gap:.56em;padding:.3em .5em;border-radius:8px;background:rgba(255,255,255,.04);border:1px solid rgba(255,255,255,.06);font-family:var(--font-display);font-size:.9em;",
            "#stage.lookA .handlist .gcard .act{display:flex;align-items:center;gap:.56em;padding:.3em .5em;border-radius:8px;background:rgba(255,255,255,.04);border:1px solid rgba(255,255,255,.06);font-family:var(--font-display);font-size:1em;")
assert "font-family:var(--font-display);font-size:1em;" in s, 'act font'
rep("#stage.lookA .handlist .gcard .act .px{width:1.55em!important;height:1.55em!important;","#stage.lookA .handlist .gcard .act .px{width:1.75em!important;height:1.75em!important;")
rule(".hplay{",".hplay{margin-top:.5em;min-height:2.75em;border-radius:10px;font-size:1.05em}")
rep("  #stage.lookA .handlist .gcard .act{font-size:.84em}","  #stage.lookA .handlist .gcard .act{font-size:.9em}\n  #stage.lookA .hand-a{grid-template-columns:minmax(0,1fr) auto;grid-template-areas:\"cards pile\"}   /* a narrow screen: the cards beside the pile, not over it */")
# the board leaves room for the taller hand
rep("dockR=11.4*fs;","dockR=13*fs;")
open(p,'w').write(s); print('ok')
