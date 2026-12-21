# Put the soft home grounds (soften.py) into the game, with each home hex's grass under them so the fade shows grass.
import json,sys
p='index.html'; s=open(p).read(); new=json.load(open(sys.argv[1]))
k='/*CASTLE_GND*/const CASTLE_GND='; i=s.index(k)+len(k); old,end=json.JSONDecoder().raw_decode(s,i)
assert set(old)==set(new)
s=s[:i]+json.dumps(new,separators=(',',':'))+s[i+end-i:]
a="""    if(!gnd) grs+=`<use href="#sgr-${(Math.imul(i+5,2654435761)>>>7)%HEX_TERRAIN.grass.length}" x="${sx}" y="${sy}"/>`;   // not under a castle's own ground: it would show as a green fringe"""
b="""    grs+=`<use href="#sgr-${(Math.imul(i+5,2654435761)>>>7)%HEX_TERRAIN.grass.length}" x="${sx}" y="${sy}"/>`;   // under a home castle's ground too: its edge fades into this grass (2026-12-20)"""
assert s.count(a)==1; s=s.replace(a,b)
open(p,'w').write(s); print('ok')
