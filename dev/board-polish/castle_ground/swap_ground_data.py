# Swap only the home-ground pictures in index.html for a new set made by spread.py (the layer and sizes stay as they are).
import json,sys
p='index.html'; s=open(p).read(); new=json.load(open(sys.argv[1]))
k='/*CASTLE_GND*/const CASTLE_GND='; i=s.index(k)+len(k); old,end=json.JSONDecoder().raw_decode(s,i)
assert set(old)==set(new); s=s[:i]+json.dumps(new,separators=(',',':'))+s[end:]; open(p,'w').write(s); print('swapped')
