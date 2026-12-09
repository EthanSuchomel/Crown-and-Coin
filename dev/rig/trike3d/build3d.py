"""1:1 3D Triceratops from the art. Every part is the art's own silhouette (Ethan's painted masks from the rig
editor), puffed into a rounded volume; the art is projected onto it from the side, so the side view at rest is the
picture itself. Writes trike3d.npz (meshes, UVs, skin weights) and one texture per part for Blender.
Usage (from dev/rig/trike3d): python3 build3d.py"""
import json, numpy as np, cv2
from PIL import Image, ImageDraw
from scipy import ndimage
A=np.array(Image.open('../art/trike_full_c.png').convert('RGBA')); H,W=A.shape[:2]; N=H*W
_r,_g,_b=[A[...,i].astype(int) for i in range(3)]
A[(A[...,3]>0)&(_r-_g>30)&(_b-_g>30),:3]=(28,18,10)   # leftover purple keying fringe
fa=A[...,3]>0; lum=A[...,:3].astype(float)@[.3,.59,.11]
ys,xs=np.mgrid[0:H,0:W]
def rle(s):
    m=np.zeros(N,np.uint8); p=0; v=0
    for t in s.split(','):
        r=int(t,36)
        if v: m[p:p+r]=1
        p+=r; v^=1
    return m.reshape(H,W)>0
MK={k:rle(v)&fa for k,v in json.load(open('ethan_masks.json')).items()}
BONE=json.load(open('ethan_bones.json'))
def pm(p):
    m=Image.new('L',(W,H),0); ImageDraw.Draw(m).polygon(p,fill=255); return np.array(m)>0
S=0.01   # Blender metres per art pixel
# ---- parts ----
nearHind=MK['nearHind']|MK['nearThigh']; nearFront=MK['nearFront']
farHind=MK['farHind'].copy(); farFront=MK['farFront'].copy()
body=MK['body']|((nearHind|nearFront)&~(ys>np.interp(xs,[0,268,300,360,420,470,560,640,700,W],[9999,336,340,352,368,383,378,367,336,9999])))
body=ndimage.binary_closing(body,iterations=2)&fa|MK['body']
# far legs: their hidden tops run up to the hip/shoulder (behind the body) so no gap can open as they swing
def extend_up(m,top_y):
    m=m.copy(); rows=np.where(m.any(1))[0]; y0=rows[0]; cols=np.where(m[min(H-1,y0+30)])[0]
    if len(cols): m[top_y:y0+30, cols.min():cols.max()+1]=True
    return m
farHind=extend_up(farHind,BONE['fThigh'][1]-10); farFront=extend_up(farFront,BONE['fUp'][1]-10)
# ---- textures ----
tex={}
def rgba(m,src=A):
    # transparent pixels take the colour of the nearest opaque one, so smooth filtering never pulls in stray colours
    t=src.copy(); t[...,3]=np.where(m,255,0)
    _,(iy,ix)=ndimage.distance_transform_edt(~m,return_indices=True); t[...,:3]=t[iy,ix,:3]
    return t
nearAny=nearHind|nearFront
# body: the picture with the near legs painted out (the art never showed what is behind them)
hole=body&nearAny
src=body&~nearAny&~pm([(578,170),(585,80),(640,22),(700,12),(735,22),(750,60),(762,150),(752,215),(722,242),(690,256),(655,258),(640,240),(612,205)])&~MK['head']&~((lum>165)&(ys<330))
# the belly line behind the legs: joined straight across from the visible belly on either side
bot=np.array([np.where(body[:,x])[0].max() if body[:,x].any() else -1 for x in range(W)])
open_col=np.array([bot[x]>=0 and not nearAny[bot[x],x] for x in range(W)])
xs_ok=np.where(open_col)[0]
nb=bot.astype(float).copy()
for x in range(W):
    if bot[x]>=0 and not open_col[x]:
        l=xs_ok[xs_ok<x]; r=xs_ok[xs_ok>x]
        if len(l) and len(r): xl,xr=l.max(),r.min(); nb[x]=bot[xl]+(bot[xr]-bot[xl])*(x-xl)/(xr-xl)
nb=np.round(nb).astype(int)
for x in range(W):
    if bot[x]>=0 and not open_col[x]:
        top=np.where(body[:,x])[0].min(); body[top:nb[x]+1,x]=True; body[nb[x]+1:,x]=False
hole=body&nearAny&~src
bt=A.copy()
# the band along the belly, tiled from the stretch that shows between the legs (same height above the belly line);
# the flank above it is mirrored up from the skin above the leg
REF=[x for x in range(434,490) if open_col[x] and min(lum[bot[x]-k,x] for k in range(5,11))>85]
for x in range(W):
    hy=np.where(hole[:,x])[0]
    if not len(hy): continue
    top=hy.min(); xr=REF[x%len(REF)]
    for y in hy:
        k=nb[x]-y
        if k<26:
            bt[y,x,:3]=A[bot[xr]-k,xr,:3]
        else:
            yy=top-(y-top)-1
            while yy>=0 and not src[yy,x]: yy-=1
            if yy>=0: bt[y,x,:3]=A[yy,x,:3]
bt[hole,:3]=(bt[hole,:3]*0.9).astype(np.uint8)   # it sits in the leg's shadow
tex['body']=rgba(body,bt)
# far legs: art; their invented tops take the colour of the leg's top row
for name,m in (('farHind',farHind),('farFront',farFront)):
    t=A.copy(); orig=MK[name]; inv=m&~orig
    med=np.median(A[orig&(lum>60)][:,:3],0).astype(np.uint8); t[inv,:3]=(med*0.85).astype(np.uint8)
    # the art's top of this leg is where the body's outline crossed it: that line belongs to the body, not the leg
    for x in range(W):
        c=np.where(orig[:,x])[0]
        if len(c):
            top=c[0]; band=(ys[:,x]>=top)&(ys[:,x]<top+4)&orig[:,x]&(lum[:,x]<70)&body[:,x]
            t[band,x,:3]=(med*0.85).astype(np.uint8)
    tex[name]=rgba(m,t)
tex['nearHind']=rgba(nearHind); tex['nearFront']=rgba(nearFront)
PARTS={'body':body,'nearHind':nearHind,'nearFront':nearFront,'farHind':farHind,'farFront':farFront}
# ---- depth (how far each surface sits from the middle of the animal) ----
FRILL=pm([(578,170),(585,80),(640,22),(700,12),(735,22),(750,60),(762,150),(752,215),(722,242),(690,256),(655,258),(640,240),(612,205)])
def puff(m,aspect,p=2.3,win=121):
    D=ndimage.distance_transform_edt(m)
    R=ndimage.gaussian_filter(ndimage.maximum_filter(D,size=win),8); R=np.maximum(R,D+0.5)
    t=np.clip(D/R,0,1); return aspect*R*(1-(1-t)**p)**(1/p)
asp=np.full((H,W),0.9); asp[FRILL&~MK['head']]=0.3; asp[FRILL&MK['head']&(xs<745)]=0.3
asp=ndimage.gaussian_filter(asp,6)
hb=puff(body,1.0)*asp
depth={}   # part -> (front z, back z) in px; camera looks from -z (near side)
depth['body']=(-hb,hb)
def leg(m,side):
    hl=puff(m,1.0,win=61)
    inner=m&body&(hl>8); Dl=np.percentile((hb-hl*0.9)[inner],90)+6 if inner.any() else 40
    c=side*Dl; f=c-hl; b=c+hl
    if side<0:
        # cut edges inside the body sink below the body's surface, so the leg grows out of the body with no edge
        cut=m&~ndimage.binary_erosion(m)&body&ndimage.binary_dilation(body&~m)&(lum>60)
        dc=ndimage.distance_transform_edt(~cut); w=np.clip(dc/16,0,1); w=w*w*(3-2*w)
        f=np.where(body,(-(hb-3))*(1-w)+f*w,f); f=np.minimum(f,b-1)
    print(f'{side:+d} leg offset {Dl:.0f}px')
    return f,b
depth['nearHind']=leg(nearHind,-1); depth['nearFront']=leg(nearFront,-1)
depth['farHind']=leg(farHind,1); depth['farFront']=leg(farFront,1)
# ---- skin weights ----
B=BONE
spine=[(n,B[n][0]) for n in ['tail4','tail3','tail2','tail1','root','chest','neck','head']]
def spineW(x):
    if x<=spine[0][1]: return {spine[0][0]:1.}
    for (a,xa),(c,xc) in zip(spine,spine[1:]):
        if x<=xc: t=(x-xa)/max(1,xc-xa); return {a:1-t,c:t}
    return {'head':1.}
def sm(e0,e1,v): t=min(1,max(0,(v-e0)/(e1-e0))); return t*t*(3-2*t)
def limb(y,up,mid,low,s=22):
    j1=B[mid][1]; j2=B[low][1]
    if y<j1-s: return {up:1.}
    if y<j1+s: k=sm(j1-s,j1+s,y); return {up:1-k,mid:k}
    if y<j2-s: return {mid:1.}
    if y<j2+s: k=sm(j2-s,j2+s,y); return {mid:1-k,low:k}
    return {low:1.}
LIMB={'nearHind':('nThigh','nShin','nFoot'),'farHind':('fThigh','fShin','fFoot'),'nearFront':('nUp','nFore','nPaw'),'farFront':('fUp','fFore','fPaw')}
head=MK['head']|(ndimage.binary_dilation(FRILL,iterations=16)&fa&(ys<265))
hdist=ndimage.distance_transform_edt(~head)
def weights(part,x,y):
    if part=='body':
        x=min(W-1,max(0,x)); y=min(H-1,max(0,y)); k=1-sm(0,14,hdist[y,x])
        if k>=1: return {'head':1.}
        w={b:v*(1-k) for b,v in spineW(x).items()}
        if k>0: w['head']=w.get('head',0)+k
        return w
    return limb(y,*LIMB[part],s=30 if part.endswith('Front') else 22)
# ---- meshes: a front and a back sheet that meet at the silhouette ----
out={}; step=2
for name,m in PARTS.items():
    mm=ndimage.binary_dilation(m,iterations=2)
    f,b=depth[name]
    gx=np.arange(0,W,step); gy=np.arange(0,H,step)
    ins=mm[np.ix_(gy,gx)]
    idx=-np.ones(ins.shape,int); vid=np.argwhere(ins); idx[ins]=np.arange(len(vid))
    py=gy[vid[:,0]]; px=gx[vid[:,1]]
    inside=m[py,px]
    zf=np.where(inside,f[py,px],0.); zb=np.where(inside,b[py,px],0.)
    if name!='body':   # legs: silhouette ring sits on the leg's centre line
        c=(f[py,px]+b[py,px])/2; cc=ndimage.median_filter(np.where(m,(f+b)/2,np.nan),1)[py,px] if False else c
        Dc=np.median(((f+b)/2)[m&(ndimage.distance_transform_edt(m)>6)]) if (m&(ndimage.distance_transform_edt(m)>6)).any() else 0
        zf=np.where(inside,zf,Dc); zb=np.where(inside,zb,Dc)
    q=[]
    for (a,bq,cq,dq) in [(idx[:-1,:-1],idx[:-1,1:],idx[1:,1:],idx[1:,:-1])]:
        ok=(a>=0)&(bq>=0)&(cq>=0)&(dq>=0)
        q=np.stack([a[ok],bq[ok],cq[ok],dq[ok]],1)
    n=len(vid)
    V=np.concatenate([np.stack([px*S,zf*S,(H-py)*S],1),np.stack([px*S,zb*S,(H-py)*S],1)])
    F=np.concatenate([q[:,[0,3,2,1]],q+n])   # front faces toward -Y (camera), back faces toward +Y
    UV=np.concatenate([np.stack([(px+.5)/W,1-(py+.5)/H],1)]*2)
    wl=[weights(name,int(x),int(y)) for x,y in zip(px,py)]
    bones=sorted({k for w in wl for k in w}); bi={k:i for i,k in enumerate(bones)}
    WM=np.zeros((n,len(bones)),np.float32)
    for i,w in enumerate(wl):
        for k,v in w.items(): WM[i,bi[k]]=v
    WM=np.concatenate([WM,WM])
    out[name+'_V']=V.astype(np.float32); out[name+'_F']=F.astype(np.int32); out[name+'_UV']=UV.astype(np.float32)
    out[name+'_W']=WM; out[name+'_B']=np.array(bones)
    Image.fromarray(tex[name]).save(f'out/tex_{name}.png')
    print(name,'verts',len(V),'faces',len(F))
# bones (Blender coords): each joint at its picture position, at the depth of its limb's middle
def bz(n):
    for part,(u,mi,lo) in LIMB.items():
        if n in (u,mi,lo):
            f,b=depth[part]; m=PARTS[part]; k=m&(ndimage.distance_transform_edt(m)>6); return float(np.median(((f+b)/2)[k]))
    return 0.
J={n:[B[n][0]*S,bz(n)*S,(H-B[n][1])*S] for n in B}
cfg=json.load(open('../editor/trike_start.json'))
out['joints']=np.array(json.dumps({'joints':J,'parents':{n:q for n,_,q in cfg['bones']},'S':S,'W':W,'H':H}))
np.savez_compressed('out/trike3d.npz',**out)
