"""Put arena.html into index.html as window.ARENA_HTML (checks the old copy matched OLD first). Usage: embed.py index.html arena.html OLD_arena.html"""
import json, sys
ixp, arp, oldp = sys.argv[1:4]
ix=open(ixp,encoding='utf8').read(); k='window.ARENA_HTML="'; i=ix.find(k)+len(k); j=i
while True:
    j=ix.find('"',j); bs=0; q=j-1
    while ix[q]=='\\': bs+=1; q-=1
    if bs%2==0: break
    j+=1
cur=json.loads('"'+ix[i:j]+'"'); old=open(oldp,encoding='utf8').read()
print('embedded copy matched arena.html before the change:', cur==old)
assert cur==old
new=open(arp,encoding='utf8').read()
enc=json.dumps(new,ensure_ascii=False)[1:-1].replace('</script','<\\/script').replace('</SCRIPT','<\\/SCRIPT')
ix=ix[:i]+enc+ix[j:]
open(ixp,'w',encoding='utf8').write(ix); print('embedded', len(new))
