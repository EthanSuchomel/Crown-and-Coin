import json,sys,collections,statistics as st
F=['dinos','robots','mammals','mythical']
d=json.load(open(sys.argv[1])); R=[r for r in d['res'] if 'err' not in r]
by=collections.defaultdict(lambda:collections.defaultdict(list))
for r in R:
  for i,f in enumerate((r['a'],r['o'])):
    B=by[f]; B['turn'].append(r['turn']); B['hunted'].append(r['hunted'][i]); B['bwon'].append(r['bwon'][i]); B['hex'].append(r['hexes'][i]); B['inc'].append(r['inc'][i]); B['units'].append(r['units'][i])
    gl=r['goals'][i]
    if gl:
      a,b=gl.split('/'); a=float(a.strip('%')); b=float(b.strip('%')); B['goalfrac'].append(a/b)
for f in F:
  B=by[f]; m=lambda k: round(st.mean(B[k]),1) if B[k] else '-'
  print(f"{f:9s} end-of-game avg: hunted {m('hunted')} gold, battles won {m('bwon')}, hexes {m('hex')}, income {m('inc')}, units {m('units')}, goal progress {round(100*st.mean(B['goalfrac'])) if B['goalfrac'] else '-'}%")
