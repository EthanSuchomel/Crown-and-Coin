# The home grounds spread out over the hexes round the home castle (spread.py makes the pictures): a layer of their own
# just above the grass, under the beach, forests, mountains and lakes, cut to the island's land.
import json,sys
p='index.html'; s=open(p).read(); new=json.load(open(sys.argv[1]))
def rep(a,b):
    global s
    if s.count(a)!=1: sys.exit('not found: '+a[:80])
    s=s.replace(a,b)
k='/*CASTLE_GND*/const CASTLE_GND='; i=s.index(k)+len(k); old,end=json.JSONDecoder().raw_decode(s,i)
assert set(old)==set(new); s=s[:i]+json.dumps(new,separators=(',',':'))+s[end:]
rep("""  for(const f in CASTLE_GND) d+=img('gd-'+f,CASTLE_GND[f],+(GND_R*Math.sqrt(3)).toFixed(2),2*GND_R,0);   // castle hex grounds""",
"""  for(const f in CASTLE_GND) d+=img('gd-'+f,CASTLE_GND[f],+(2.5*Math.sqrt(3)*GND_R).toFixed(2),+(2.5*Math.sqrt(3)*GND_R).toFixed(2),0);   // home grounds: 5 inradii across, spreading into the next hexes""")
rep("""<g id="grs" class="ico"></g><g class="ico">${coastSvg('lo')}</g>""","""<g id="grs" class="ico"></g><g id="hgnd" class="ico" clip-path="url(#landclip)"></g><g class="ico">${coastSvg('lo')}</g>""")
rep("""  d+=`</defs><rect x="-3000" y="-3000" width="6000" height="6000" fill="url(#oceanPat)\"""","""  d+=`<clipPath id="landclip"><path d="${grid}"/></clipPath>`;   // the island's land: the home grounds stay on it
  d+=`</defs><rect x="-3000" y="-3000" width="6000" height="6000" fill="url(#oceanPat)\"""")
rep("""  let h='', marks='', castles='', tops='', walls='', trees='', grs='', terr='', own='', bord={};""","""  let h='', marks='', castles='', tops='', walls='', trees='', grs='', terr='', own='', bord={}, hg='';""")
rep("""    if(gnd) terr+=`<use href="#gd-${gnd}" x="${gx}" y="${gy}"/>`;""","""    if(gnd){ const q=1.25*Math.sqrt(3)*GND_R; hg+=`<use href="#gd-${gnd}" x="${(cx-q).toFixed(2)}" y="${(cy-q).toFixed(2)}"/>`; }   // the home ground, spreading round the castle""")
rep("""  $('#cells').innerHTML=h; $('#grs').innerHTML=grs;""","""  $('#cells').innerHTML=h; $('#grs').innerHTML=grs; { const hgE=$('#hgnd'); if(hgE) hgE.innerHTML=hg; }""")
open(p,'w').write(s); print('ok')
