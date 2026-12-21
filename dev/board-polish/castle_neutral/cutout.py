# The neutral castle hex blends into the hexes round it (Ethan, 2026-12-20: "better blend the edges of the neutral castles
# to the surrounding hexes. Don't remove any of the castle walls"). The castle picture's own patches of grass round the
# outside of its walls go (they made a hard hexagon against the map's grass and sand); every wall, tower, gate and stone
# stays exactly as it was. The map's own ground shows round the walls, with a soft shadow at their foot.
import sys, json, base64, io
import numpy as np, cv2
from PIL import Image
src, out_json, out_png = sys.argv[1], sys.argv[2], sys.argv[3]
t=np.asarray(Image.open(src).convert('RGBA')).astype(np.float32)
h,w=t.shape[:2]; r,g,b,a=t[...,0],t[...,1],t[...,2],t[...,3]
opaque=a>200
grass=((g>r*1.08)&(g>b*1.18)&(g>60))|((g>r)&(g>b*1.35))|((g>b*1.4)&(r<g*1.15)&(g>70))   # green, yellow-green and olive grass pixels
grass&=opaque
# only the grass outside the walls: grass patches that reach the hex's edge (moss in the courtyard stays)
hexm=(a>8).astype(np.uint8); ring=(cv2.erode(hexm,np.ones((5,5),np.uint8))==0)&(hexm>0)
n,lab=cv2.connectedComponents(grass.astype(np.uint8),connectivity=8)
touch=np.unique(lab[ring&grass]); touch=touch[touch>0]
outside=np.isin(lab,touch)
# the picture's thin dark hex border, where it runs along that grass (not where a wall stands on the edge)
lum=0.3*r+0.59*g+0.11*b; edge=(cv2.distanceTransform(hexm,cv2.DIST_L2,3)<3.0)&(hexm>0)
near=cv2.dilate(outside.astype(np.uint8),np.ones((7,7),np.uint8))>0
outside|=edge&near&(lum<95)
# a soft edge: the castle keeps full strength on its own pixels, fading over ~1.5 px into where the grass was
keep=(~outside)&(a>8)
# specks of the old outline left in the cut-away grass (a few pixels each, near the hex's edge) go too
nk,lk,st,_=cv2.connectedComponentsWithStats(keep.astype(np.uint8),connectivity=8)
near_edge=cv2.distanceTransform(hexm,cv2.DIST_L2,3)<8
for i in range(1,nk):
    if st[i,cv2.CC_STAT_AREA]<=6 and near_edge[lk==i].any(): keep[lk==i]=False
dk=cv2.distanceTransform((~keep).astype(np.uint8),cv2.DIST_L2,3)
alpha=np.where(keep,a,np.clip(1-dk/1.6,0,1)*a*0.9)
# the room round the picture for a shadow at the walls' foot
PX,PY=12,14; W,H=w+2*PX,h+2*PY
out=np.zeros((H,W,4),np.float32); out[PY:PY+h,PX:PX+w,:3]=t[...,:3]; out[PY:PY+h,PX:PX+w,3]=alpha
sil=np.zeros((H,W),np.float32); sil[PY:PY+h,PX:PX+w]=(keep*1.0)
sh=cv2.GaussianBlur(sil,(0,0),5.0); sh=np.roll(sh,3,axis=0)*0.42                 # soft, a touch below the walls
A=out[...,3]/255; S=sh*(1-A)
outA=A+S; rgb=(out[...,:3]*A[...,None]+np.array([18,22,12],np.float32)*S[...,None])/np.maximum(outA[...,None],1e-4)
o=np.dstack([np.clip(rgb,0,255),np.clip(outA*255,0,255)]).round().astype(np.uint8)
im=Image.fromarray(o,'RGBA'); im.save(out_png)
bb=io.BytesIO(); im.save(bb,'WEBP',quality=92,method=6)
json.dump({'uri':'data:image/webp;base64,'+base64.b64encode(bb.getvalue()).decode(),'w':W,'h':H,'tw':w,'th':h},open(out_json,'w'))
print(W,H,len(bb.getvalue())//1024,'KB','grass removed px',int(outside.sum()))
