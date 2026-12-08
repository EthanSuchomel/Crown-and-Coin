"""Assembles the test page. Usage: python3 make_page.py RIG.json OUT.html"""
import sys, json, base64, os
D=os.path.dirname(os.path.abspath(__file__)); R=D+'/../../'
rig=open(sys.argv[1]).read()
old={c:'data:image/png;base64,'+base64.b64encode(open(R+f'dino/mega_sheet_{c}.png','rb').read()).decode() for c in ('blue','red')}
page=open(D+'/page.html').read().replace('__RIG__',rig).replace('__OLD__',json.dumps(old)).replace('__RUNTIME__',open(D+'/rig_runtime.js').read())
open(sys.argv[2],'w').write(page); print(len(page))
