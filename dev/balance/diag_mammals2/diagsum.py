import json,collections,sys
N={'ape':'Gorilla','porc':'Porcupine','rhino':'Rhino','bat':'Bat','gbat':'Desmodus','eleph':'Palaeoloxodon'}
for path in sys.argv[1:]:
    d=json.load(open(path)); out=d['out']; T=out[0]['types']; tw=0
    print('==',path)
    for foe in ['Dinosaurs','Robots','Mythical']:
        B=[o for o in out if o['foe']==foe]; w=sum(o['win'] for o in B); tw+=w
        dealt=collections.Counter(); taken=collections.Counter(); lostu=collections.Counter(); tgt=collections.Counter()
        for o in B:
            for k,v in o['DG']['dealt'].items():
                f,u=k.split('|')
                if f=='Mammals': dealt[u]+=v
            for k,v in o['DG']['taken'].items():
                f,u=k.split('|')
                if f=='Mammals': taken[u]+=v
            for k,v in o['DG']['pair'].items():
                a,t=k.split('>')
                if a=='Mammals|gbat': tgt[t.split('|')[1]]+=v
            for u,c in o['marmy'].items():
                if c: lostu[u]+=c-((o['mleft'] or {}).get(u,0))
        n=len(B); A={u:c for u,c in B[0]['marmy'].items() if c}
        rows=[(N[u],round(dealt[u]/(c*T[u]['cost']*n),2),round(100*taken[u]/(c*T[u]['hp']*n)),round(100*lostu[u]/(c*n))) for u,c in A.items()]
        print(f" vs {foe}: won {w}/{n} ({round(100*w/n)}%) | "+'; '.join(f"{r[0]} {r[1]}/g died {r[3]}%" for r in sorted(rows,key=lambda r:-r[1])))
        tot=sum(tgt.values()) or 1
        print('    Desmodus damage went to:', ', '.join(f"{k} {round(100*v/tot)}%" for k,v in tgt.most_common(5)))
    print(' overall',tw,'/',len(out),round(100*tw/len(out)),'%')
