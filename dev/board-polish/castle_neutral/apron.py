# The neutral castle hex blends into the hexes round it (Ethan, 2026-12-20: "better blend the edges of the neutral castles
# to the surrounding hexes. Don't remove any of the castle walls"). The castle picture itself is kept whole, walls and all;
# round it goes a ground apron made from its own edge colours (spread outward and softened), with a soft shadow at the
# foot of the walls, fading out with an uneven edge over the neighbouring hexes.
import sys, json, base64, io
import numpy as np, cv2
from PIL import Image
src, out_json, out_png = sys.argv[1], sys.argv[2], sys.argv[3]
tile=np.asarray(Image.open(src).convert('RGBA')).astype(np.float32)/255     # 222x256, the hex
h,w=tile.shape[:2]; PX,PY=40,46                                             # the apron: 40 px each side (about a third of a hex's inradius)
W,H=w+2*PX,h+2*PY
can=np.zeros((H,W,4),np.float32); can[PY:PY+h,PX:PX+w]=tile
A=can[...,3]
# spread the edge colours outward (push-pull: average the known colours at coarser and coarser sizes, fill the gaps from them)
def pushpull(rgb,a):
    levels=[(rgb*a[...,None],a)]
    while min(levels[-1][1].shape)>4:
        c,aa=levels[-1]; c=cv2.pyrDown(c); aa=cv2.pyrDown(aa); levels.append((c,aa))
    fill=levels[-1][0]/np.maximum(levels[-1][1][...,None],1e-4)
    for c,aa in reversed(levels[:-1]):
        up=cv2.resize(fill,(aa.shape[1],aa.shape[0]),interpolation=cv2.INTER_LINEAR)
        known=c/np.maximum(aa[...,None],1e-4); t=np.clip(aa*1.6,0,1)[...,None]
        fill=known*t+up*(1-t)
    return fill
rgb=pushpull(can[...,:3],A)
# outside the hex: how far from its edge (px)
hexm=(A>0.5).astype(np.uint8)
dist=cv2.distanceTransform(1-hexm,cv2.DIST_L2,5)
rng=np.random.default_rng(11)
def vnoise(cells):
    g=rng.random((cells+1,cells+1)).astype(np.float32)
    return cv2.resize(g,(W,H),interpolation=cv2.INTER_CUBIC)-0.5
n=18*vnoise(5)+8*vnoise(13)
D=30.0                                                          # the apron fades over about 30 px
t=np.clip((dist+n)/D,0,1); apron=1-(t*t*(3-2*t))
apron=np.where(hexm>0,1.0,apron)
# the ground round the walls: the spread colours, a little blurred, toned towards earth, darker at the foot of the walls
g=cv2.GaussianBlur(rgb,(0,0),2.2)
earth=np.array([0.42,0.40,0.29],np.float32)
g=g*0.82+earth*0.18
shade=1-0.38*np.exp(-dist/7.0)                                  # a contact shadow, strongest against the wall
g=g*shade[...,None]
out=np.zeros((H,W,4),np.float32)
inside=A[...,None]
out[...,:3]=can[...,:3]*inside+g*(1-inside)                      # the castle picture exactly as it was, inside the hex
out[...,3]=np.maximum(A,apron*(1-hexm))*1.0
out[...,3]=np.where(hexm>0,np.maximum(A,1.0*(A>0)),out[...,3])
o=Image.fromarray((np.clip(out,0,1)*255).round().astype(np.uint8),'RGBA')
o.save(out_png)
b=io.BytesIO(); o.save(b,'WEBP',quality=90,method=6)
json.dump({'uri':'data:image/webp;base64,'+base64.b64encode(b.getvalue()).decode(),'w':W,'h':H,'tw':w,'th':h},open(out_json,'w'))
print(W,H,len(b.getvalue())//1024,'KB')
