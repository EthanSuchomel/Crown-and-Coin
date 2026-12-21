# The neutral castle hex without its own outer grass and hex outline (cutout.py), drawn a little bigger than the hex so
# its shadow can fall past the edge; centred on the hex as before.
import json,sys
p='index.html'; s=open(p).read(); C=json.load(open(sys.argv[1]))
def rep(a,b):
    global s
    if s.count(a)!=1: sys.exit('not found: '+a[:80])
    s=s.replace(a,b)
kx,ky=C['w']/C['tw'],C['h']/C['th']
rep("""  d+=img('ctn',HEX_TERRAIN.castle_neutral,+(GND_R*Math.sqrt(3)).toFixed(2),2*GND_R,0);   // /*CASTLE_TILE*/ the neutral castle hex""",
f"""  d+=img('ctn',CTN_SOFT,+(GND_R*Math.sqrt(3)*{kx:.5f}).toFixed(2),+(2*GND_R*{ky:.5f}).toFixed(2),0);   // /*CASTLE_TILE*/ the neutral castle hex: its walls on the map's own ground (2026-12-20), a little wider than the hex for the shadow""")
rep("""    if(ctile) terr+=`<use href="#ctn" x="${gx}" y="${gy}"/>`;   // the neutral castle hex""",
f"""    if(ctile) terr+=`<use href="#ctn" x="${{(cx-GND_R*Math.sqrt(3)*{kx:.5f}/2).toFixed(2)}}" y="${{(cy-GND_R*{ky:.5f}).toFixed(2)}}"/>`;   // the neutral castle hex""")
rep("""const castleTile=t=>""","""const CTN_SOFT="""+json.dumps(C['uri'])+""";   // the neutral castle without the grass round its walls (dev/board-polish/castle_neutral/cutout.py)
const castleTile=t=>""")
open(p,'w').write(s); print('ok')
