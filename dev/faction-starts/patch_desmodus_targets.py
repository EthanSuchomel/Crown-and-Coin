# Ethan, 2026-12-22: the Desmodus dives at the shooters, Dragons and Griffins first, but not the Mages.
# python3 patch_desmodus_targets.py index.html arena.html (then dev/arena-preload/embed.py)
import sys
p, ap = sys.argv[1], sys.argv[2]
s = open(p, encoding='utf8').read(); a = open(ap, encoding='utf8').read()
def rep(t, old, new, n=1):
    c = t.count(old); assert c == n, (c, old[:90]); return t.replace(old, new)
a = rep(a, "  if(f.T.preferRanged) return o.T.ranged?1:0;                         // Desmodus: dives at the shooters first (Ethan, 2026-12-21)\n",
           "  if(f.T.preferRanged) return (o.key==='dragon'||o.key==='griffin'||(o.T.ranged&&!/^mage/.test(o.key)))?1:0;   // Desmodus: shooters, Dragons and Griffins first, not the Mages (Ethan, 2026-12-21/22)\n")
a = rep(a, "The Desmodus dives at the enemy's shooters first, and drinks", "The Desmodus dives at the enemy's shooters, Dragons and Griffins first (not the Mages), and drinks")
s = rep(s, "    if(w.dive) order.sort((x,y)=>((x!=='wall'&&x!=='shield'&&UNIT_STATS[x].rng)?0:1)-((y!=='wall'&&y!=='shield'&&UNIT_STATS[y].rng)?0:1));   // Desmodus: shooters first\n",
           "    if(w.dive){ const first=x=>x!=='wall'&&x!=='shield'&&(x==='dragon'||x==='griffin'||(UNIT_STATS[x].rng&&!/^mage/.test(x))); order.sort((x,y)=>(first(x)?0:1)-(first(y)?0:1)); }   // Desmodus: shooters, Dragons and Griffins first, not the Mages\n")
s = rep(s, "Dives at the enemy\\'s shooters first, and drinks", "Dives at the enemy\\'s shooters, Dragons and Griffins first (not the Mages), and drinks")
open(p, 'w', encoding='utf8').write(s); open(ap, 'w', encoding='utf8').write(a); print('ok')
