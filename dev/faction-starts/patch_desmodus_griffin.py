# Ethan, 2026-12-22: the Desmodus goes for Griffins before Dragons (and shooters); still not the Mages.
import sys
p, ap = sys.argv[1], sys.argv[2]
s = open(p, encoding='utf8').read(); a = open(ap, encoding='utf8').read()
def rep(t, old, new):
    assert t.count(old) == 1, old[:80]; return t.replace(old, new)
a = rep(a, "  if(f.T.preferRanged) return (o.key==='dragon'||o.key==='griffin'||(o.T.ranged&&!/^mage/.test(o.key)))?1:0;",
           "  if(f.T.preferRanged) return o.key==='griffin'?2:(o.key==='dragon'||(o.T.ranged&&!/^mage/.test(o.key)))?1:0;   // Griffins before Dragons (2026-12-22)\n ")
a = rep(a, "The Desmodus dives at the enemy's shooters, Dragons and Griffins first (not the Mages)", "The Desmodus dives at Griffins first, then the enemy's shooters and Dragons (not the Mages)")
s = rep(s, "if(w.dive){ const first=x=>x!=='wall'&&x!=='shield'&&(x==='dragon'||x==='griffin'||(UNIT_STATS[x].rng&&!/^mage/.test(x))); order.sort((x,y)=>(first(x)?0:1)-(first(y)?0:1)); }",
           "if(w.dive){ const first=x=>x==='wall'||x==='shield'?2:x==='griffin'?0:(x==='dragon'||(UNIT_STATS[x].rng&&!/^mage/.test(x)))?1:2; order.sort((x,y)=>first(x)-first(y)); }")
s = rep(s, "Dives at the enemy\\'s shooters, Dragons and Griffins first (not the Mages)", "Dives at Griffins first, then the enemy\\'s shooters and Dragons (not the Mages)")
open(p, 'w', encoding='utf8').write(s); open(ap, 'w', encoding='utf8').write(a); print('ok')
