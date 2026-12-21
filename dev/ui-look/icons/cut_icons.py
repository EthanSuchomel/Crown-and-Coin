# Cuts Ethan's picked OpenArt icon sheet (GPT Image 2.6 Sunburst, project "Game buildings", 2026-12-20) into 10 icons.
# Magenta keyed out: alpha from how magenta a pixel is (min(R,B) - G), colour recovered from the blend with magenta,
# small bits (sparkles) grouped with the icon whose cell they sit in. Output: 256-px square PNGs (and 96-px copies).
import numpy as np
from PIL import Image
from scipy import ndimage
im=np.asarray(Image.open('src/icon_sheet_pick.png').convert('RGB')).astype(np.float32)
H,W,_=im.shape
R,G,B=im[...,0],im[...,1],im[...,2]
k=np.minimum(R,B)-G                      # magenta strength
a=1-np.clip((k-95)/(185-95),0,1)         # 1 = icon, 0 = background
M=np.array([255,0,255],np.float32)
aa=np.maximum(a,1e-3)[...,None]
F=np.clip((im-(1-a)[...,None]*M)/aa,0,255)
F[a<0.02]=0
names=[['gold','materials','magic','castle','harvest'],['recruit','build','move','fortify','advance']]
lab,n=ndimage.label(a>0.5)
sizes=ndimage.sum(np.ones_like(a),lab,range(1,n+1))
cents=ndimage.center_of_mass(np.ones_like(a),lab,range(1,n+1))
cells={}
for i,(sz,(cy,cx)) in enumerate(zip(sizes,cents),1):
    if sz<40: continue
    r=int(cy//(H/2)); c=int(cx//(W/5)); cells.setdefault((r,c),[]).append(i)
rgba=np.dstack([F,a*255]).astype(np.uint8)
for (r,c),ids in sorted(cells.items()):
    m=np.isin(lab,ids)
    # include the soft edge around the parts
    m=ndimage.binary_dilation(m,iterations=4)
    ys,xs=np.where(m); y0,y1,x0,x1=ys.min(),ys.max()+1,xs.min(),xs.max()+1
    cut=rgba[y0:y1,x0:x1].copy(); cut[...,3]=(cut[...,3]*m[y0:y1,x0:x1]).astype(np.uint8)
    h,w=cut.shape[:2]; s=max(h,w); pad=int(s*0.04); S=s+2*pad
    sq=np.zeros((S,S,4),np.uint8); sq[(S-h)//2:(S-h)//2+h,(S-w)//2:(S-w)//2+w]=cut
    img=Image.fromarray(sq)
    nm=names[r][c]
    img.resize((256,256),Image.LANCZOS).save(f'{nm}.png')
    img.resize((96,96),Image.LANCZOS).save(f'{nm}_96.png')
    print(nm,(x0,y0,x1,y1),len(ids))
