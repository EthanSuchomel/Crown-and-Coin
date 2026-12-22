import json,sys,collections
for f in sys.argv[1:]:
    R=[r for r in json.load(open(f))['res'] if 'err' not in r]
    fs=sum(1 for r in R if r['win']==r['a']); ss=sum(1 for r in R if r['win']==r['o']); d=len(R)-fs-ss
    w=collections.Counter(); g=collections.Counter()
    for r in R:
        g[r['a']]+=1; g[r['o']]+=1
        if r['win']: w[r['win']]+=1
    by=collections.defaultdict(lambda:[0,0])
    for r in R:
        if r['win']==r['a']: by[r['o']][0]+=1
        elif r['win']==r['o']: by[r['o']][1]+=1
    print(f.split('/')[-1], len(R),'games: first seat',fs,'second',ss,'(first wins %.0f%% of decided)'%(100*fs/max(1,fs+ss)), ' | overall:', ', '.join(f"{k} {100*w[k]/g[k]:.0f}%" for k in ['dinos','robots','mammals','mythical']),
      ' | 2nd seat wins by faction:', ', '.join(f"{k} {by[k][1]}-{by[k][0]}" for k in ['dinos','robots','mammals','mythical']))
