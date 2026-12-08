"""Assembles the test page. Usage: python3 make_page.py RIG.json OUT.html [unit key, name, sheet frames]"""
import sys, json, base64, os
D=os.path.dirname(os.path.abspath(__file__)); R=D+'/../../'
rig=open(sys.argv[1]).read()
key,name,n=(sys.argv[3],sys.argv[4],int(sys.argv[5])) if len(sys.argv)>5 else ('mega','Megaraptor',13)
from PIL import Image
sw,sh=Image.open(R+f'dino/{key}_sheet_blue.png').size
old={c:'data:image/png;base64,'+base64.b64encode(open(R+f'dino/{key}_sheet_{c}.png','rb').read()).decode() for c in ('blue','red')}
page=open(D+'/page.html').read().replace('__RIG__',rig).replace('__OLD__',json.dumps(old)).replace('__RUNTIME__',open(D+'/rig_runtime.js').read()).replace('__NAME__',name).replace('__OLDN__',str(n)).replace('__OLDAR__',f'{sw//n}/{sh}')
open(sys.argv[2],'w').write(page); print(len(page))
