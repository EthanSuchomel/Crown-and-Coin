import json,sys,collections
F=['dinos','robots','mammals','mythical']; N={'dinos':'Dinosaurs','robots':'Robots','mammals':'Mammals','mythical':'Mythical'}
d=json.load(open(sys.argv[1])); R=[r for r in d['res'] if 'err' not in r]; E=[r for r in d['res'] if 'err' in r]
print(sys.argv[1], len(R),'games', len(E),'errors', E[:2], 'page errs',d['errs'][:2], 'secs',d['secs'])
w=collections.Counter(); g=collections.Counter(); h2h=collections.defaultdict(lambda:[0,0]); why=collections.Counter(); whyf=collections.defaultdict(collections.Counter)
turns=[]; seat=[0,0]
for r in R:
  for f in (r['a'],r['o']): g[f]+=1
  if r['win']: w[r['win']]+=1; whyf[r['win']][r['why']]+=1; seat[0 if r['win']==r['a'] else 1]+=1
  why[r['why']]+=1; turns.append(r['turn'])
  for x,y in ((r['a'],r['o']),(r['o'],r['a'])):
    h2h[(x,y)][1]+=1
    if r['win']==x: h2h[(x,y)][0]+=1
print('overall win %:', ', '.join(f"{N[f]} {100*w[f]/g[f]:.0f}%" for f in sorted(F,key=lambda f:-w[f]/max(1,g[f]))))
print('how games ended:', dict(why), ' avg round', round(sum(turns)/len(turns),1), ' first seat won', seat[0], 'second', seat[1])
for f in F: print(f"  {N[f]} wins by:", dict(whyf[f]))
print('head to head (row win %):')
print('            '+''.join(f"{N[f]:>11}" for f in F))
for x in F: print(f"{N[x]:>11} "+''.join(f"{(str(round(100*h2h[(x,y)][0]/h2h[(x,y)][1]))+'%') if h2h[(x,y)][1] else '-':>11}" for y in F))
