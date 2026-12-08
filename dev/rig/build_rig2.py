"""Megaraptor rig v2: layers cut from two OpenArt pictures (art/full_s.png: all limbs; art/body_s.png: the same with
the near leg and arm painted out). Usage: python3 build_rig2.py OUT.json [red-tint]"""
import sys, json, base64, io, math
import numpy as np
from PIL import Image, ImageDraw
sys.path.insert(0, __file__.rsplit('/',1)[0])
from regions2 import PARTS, HEAD, JAW, BONES, SPINE, K, LOWER_JAW
D=__file__.rsplit('/',1)[0]+'/art/'
full=np.array(Image.open(D+'full_s.png').convert('RGBA')); body=np.array(Image.open(D+'body_s.png').convert('RGBA'))
H,W=full.shape[:2]; BI={b[0]:i for i,b in enumerate(BONES)}
def pm(p):
    m=Image.new('L',(W,H),0); ImageDraw.Draw(m).polygon(p,fill=255); return np.array(m)>0
M={n:pm(p) for n,p in PARTS.items()}; MH=pm(HEAD); MJ=pm(JAW)
def red(a):   # the red side: the blue armband turned red (only strongly blue pixels)
    a=a.copy(); r,g,b=[a[...,i].astype(int) for i in range(3)]; blue=(b>r+40)&(b>g+25)
    a[blue,0],a[blue,2]=a[blue,2],(a[blue,0]*0.6).astype(np.uint8); return a
layers={}
from scipy import ndimage
ys=np.arange(H)[:,None]; xs=np.arange(W)[None,:]
# the near limbs are exactly what OpenArt painted out: where the two pictures differ
fa=full[...,3]>0; ba=body[...,3]>0
diff=(np.abs(full[...,:3].astype(int)-body[...,:3].astype(int)).sum(2)>70)&fa | (fa&~ba)
near=M['nearThigh']|M['nearLeg']|M['nearArm']
nm=ndimage.binary_closing(diff&near,iterations=2); nm=ndimage.binary_fill_holes(nm); nm=ndimage.binary_opening(nm,iterations=1)
nm=ndimage.binary_dilation(nm,iterations=1)&fa   # keep the dark outline pixel on every edge
def keep_big(m,minpx=60):
    lab,n=ndimage.label(m); out=np.zeros_like(m)
    for i in range(1,n+1):
        c=lab==i
        if c.sum()>=minpx: out|=c
    return out
# the thigh: exactly what its own dark outline encloses in the picture (flood fill from its middle), plus that outline
lum=full[...,:3].astype(int)@np.array([.3,.59,.11]); dark=(lum<75)&fa
reg=ndimage.binary_dilation(M['nearThigh'],iterations=3)
wall=ndimage.binary_closing(dark,iterations=1)|~reg
lab_,_=ndimage.label(~wall); inner=lab_==lab_[150,478]
thigh=(inner|(ndimage.binary_dilation(inner,iterations=6)&dark)|ndimage.binary_dilation(inner,iterations=1))&reg&fa
thigh=ndimage.binary_fill_holes(ndimage.binary_opening(thigh,iterations=1));  arm=keep_big(nm&M['nearArm']); leg=keep_big(((nm&M['nearLeg'])|(nm&M['nearThigh']&(ys>205)))&~thigh)   # the knee pixels under the thigh tip belong to the shin
# the top of the shin is trimmed to a disc round the knee, so it turns in place under the thigh instead of poking out
KX,KY=463,228   # the knee bends smoothly (skinned), so the shin keeps its whole top
def smooth(m,r=2):
    m=ndimage.binary_opening(m,iterations=r); m=ndimage.binary_closing(m,iterations=r); return keep_big(ndimage.binary_fill_holes(m),60)
leg=smooth(leg); arm=smooth(arm)
# the far limbs: from below the belly line / under the neck, reaching ~8 px up under the body so no gap opens
ARM_CUT=[(690,172),(750,130),(795,128),(795,245),(690,245)]
fleg=keep_big(M['farLeg']&fa&(ys>=205),40)
# like the near shin, the far shin's top is a disc round its knee (hidden under the belly), so it turns in place
FKX,FKY=580,214; fleg&=~((ys<FKY)&((xs-FKX)**2+(ys-FKY)**2>24**2)); fleg=smooth(fleg)
# behind the far leg: a darker copy of the near thigh's lower part, its tip at the far knee, so a swinging far leg
# never shows a gap under the belly (it sits behind the body)
th=thigh&(ys>=150); dx,dy=105,-6
stub=np.zeros_like(th); stub[max(0,dy):H+min(0,dy),max(0,dx):W+min(0,dx)]=th[max(0,-dy):H-max(0,dy),max(0,-dx):W-max(0,dx)]
stubimg=np.zeros_like(full); stubimg[max(0,dy):H+min(0,dy),max(0,dx):W+min(0,dx)]=full[max(0,-dy):H-max(0,dy),max(0,-dx):W-max(0,dx)]
stubimg[...,:3]=(stubimg[...,:3]*0.7).astype(np.uint8); STUB=(stub&~fleg, stubimg)
farm=smooth(keep_big(M['farArm']&fa&(pm([(x,y-8) for x,y in ARM_CUT])|(xs>742)),40))
# the far thigh (hidden in the picture): the near thigh turned to point from the far hip to the far knee, a shade
# darker, behind the far shin. It sits inside the body at rest and shows below the belly as the far leg swings.
import math
def far_thigh():
    # the near thigh itself (real painted texture), turned to run from the far hip to the far knee and darkened:
    # the far thigh the picture hides behind the body
    hn=np.array([478,125.]); kn=np.array([463,228.]); kf=np.array([580,214.])
    an=math.atan2(*(kn-hn)[::-1]); hf0=np.array([498,125.]); af=math.atan2(*(kf-hf0)[::-1]); rot=af-an
    hf=kf-np.array([[math.cos(rot),-math.sin(rot)],[math.sin(rot),math.cos(rot)]])@(kn-hn)
    src=full.copy(); src[~thigh]=0
    c_,s_=math.cos(-rot),math.sin(-rot)   # output p -> source: hn + R(-rot)(p-hf)
    a_,b_,d_,e_=c_,-s_,s_,c_; cx=hn[0]-(a_*hf[0]+b_*hf[1]); cy=hn[1]-(d_*hf[0]+e_*hf[1])
    out=np.array(Image.fromarray(src).transform((W,H),Image.AFFINE,(a_,b_,cx,d_,e_,cy),resample=Image.BILINEAR))
    al=out[...,3]>160; al=ndimage.binary_opening(al,iterations=1)
    al=ndimage.binary_fill_holes(ndimage.binary_erosion(al,iterations=3))   # without its jagged turned outline
    # a clean dark rim instead
    rim=al&~ndimage.binary_erosion(al,iterations=1)
    out[~al]=0; out[al,3]=255; out[...,:3]=(out[...,:3]*0.72).astype(np.uint8); out[rim,:3]=(26,26,16); return out
FT=far_thigh(); FTM=(FT[...,3]>0)
for n,m in [('nearThigh',thigh),('nearLeg',leg),('nearArm',arm),('farLeg',fleg),('farArm',farm)]:
    a2=full.copy(); a2[~m]=0
    if n in ('nearThigh','nearArm'):
        d=ndimage.distance_transform_edt(m); top=(ys<(150 if n=='nearThigh' else 165))
        f=np.clip(d/7.0,0,1); al=np.where(top&m,(f*255),a2[...,3]).astype(np.uint8); a2[...,3]=np.where(m,al,0)
    if n=='farLeg':
        a2[m,:3]=(a2[m,:3]*0.84).astype(np.uint8)   # the far leg a shade darker: it's further away, and its joins read as shadow
        put=FTM&~m; a2[put]=FT[put]
    layers[n]=a2
STUBM=STUB[0]
# the body: the painted-out picture, minus anything of the far limbs that lies outside it
bb=body.copy()
bb[M['farLeg']&(ys>203)]=0
bb[M['farArm']&((xs>742)|(ys>150))]=0
bb[pm(ARM_CUT)]=0
# the lower jaw: its own piece. The upper teeth stay on the head. Behind it, the body gets the inside of the mouth.
lj=pm(LOWER_JAW)&ba
lumb=body[...,:3].astype(int)@np.array([.3,.59,.11])
teeth=ndimage.binary_dilation((lumb>195)&(ys<83)&(xs>852),iterations=1)&(ys<84)
row=(xs>852)&(ys<83)&(ys>=66)   # the upper teeth and the dark between them stay on the head
lj&=~row
jaw=body.copy(); jaw[~lj]=0
top=lj&~np.roll(lj,1,axis=0); jaw[top,:3]=(20,18,12)   # the jaw's cut top edge gets the art's dark line
# lower teeth along the front of the jaw (hidden behind the upper teeth when closed)
for tx in range(862,914,9):
    col_=np.where(lj[:,tx])[0]
    if not len(col_): continue
    ty=col_.min()
    for dy in range(0,6):
        hw=max(0,2-dy//2)
        for dx in range(-hw-1,hw+2):
            yy,xx=ty-dy+1,tx+dx
            jaw[yy,xx]=(22,18,12,255) if abs(dx)==hw+1 or dy==5 else (238,232,214,255)
layers['jaw']=jaw
# the inside of the mouth (only where the jaw covers it when closed), dark red, deeper toward the throat
mouth=lj.copy()
t=np.clip((xs-790)/130.0,0,1)
col=np.stack([110-50*(1-t), 26+0*t, 30+0*t],-1)
bb[mouth,:3]=np.broadcast_to(col,(H,W,3))[mouth].astype(np.uint8); bb[mouth,3]=255
tong=mouth&(pm([(805,72),(880,84),(905,89),(880,93),(810,90)]))
bb[tong,:3]=(165,66,76)
# the stretchy inside: its top follows the head, its bottom the jaw, so an open mouth is never see-through
mo=np.zeros_like(bb); mo[mouth]=bb[mouth]
layers['mouth']=mo
layers['body']=bb
ORDER=[('farArm','far'),('farLeg','far'),('body','body'),('mouth','body'),('jaw','body'),('nearLeg','near'),('nearThigh','near'),('nearArm','near')]   # the thigh sits over the top of the shin
def spine_w(x):
    if x<=SPINE[0][1]: return {SPINE[0][0]:1}
    for (a,xa),(c,xc) in zip(SPINE,SPINE[1:]):
        if x<=xc: t=(x-xa)/(xc-xa); return {a:1-t,c:t}
    return {'head':1}
def wf(layer,x,y):
    sm=lambda e0,e1,v: (lambda t: t*t*(3-2*t))(min(1,max(0,(v-e0)/(e1-e0))))
    if layer=='jaw': return {'jaw':1}
    if layer=='mouth':
        k=sm(60,90,y); return {'head':1-k,'jaw':k} if 0<k<1 else ({'jaw':1} if k>=1 else {'head':1})
    if layer=='body':
        if MH[min(H-1,y),min(W-1,x)]: return {'head':1}
        return spine_w(x)
    if layer=='nearThigh':   # a solid piece turning on the hip; its tip bends a little with the knee
        dk=math.hypot(x-463,y-228); k=0.5*(1-sm(0,26,dk)); return {'nThigh':1-k,'nShin':k} if k>0.01 else {'nThigh':1}
    if layer=='nearLeg':
        if y>=292: return {'nFoot':1}
        dk=math.hypot(x-463,y-228)
        if y<238 and dk<40: k=sm(6,40,dk); return {'nShin':1-k*0.6,'nThigh':k*0.6} if k>0.01 else {'nShin':1}   # the top of the shin follows the thigh: a soft knee
        return {'nShin':1}
    if layer=='farLeg':
        if y>=298: return {'fFoot':1}
        return {'fThigh':1} if (FTM[min(H-1,y),min(W-1,x)] and not fleg[min(H-1,y),min(W-1,x)]) else {'fShin':1}
    if layer=='nearArm':   # one piece from the shoulder (painted body behind it), the claws bending at the wrist
        k=sm(222,246,y); return {'nArm':1-k,'nHand':k} if 0<k<1 else ({'nHand':1} if k>=1 else {'nArm':1})
    if layer=='farArm':
        k=sm(200,226,y); return {'fArm':1-k,'fHand':k} if 0<k<1 else ({'fHand':1} if k>=1 else {'fArm':1})
def mesh(layer,a,step=8):
    al=a[...,3]>0; ys_,xs_=np.where(al); x0,x1,y0,y1=max(0,xs_.min()-3),min(W,xs_.max()+4),max(0,ys_.min()-3),min(H,ys_.max()+4)
    gx=list(range(x0,x1,step))+[x1]; gy=list(range(y0,y1,step))+[y1]; vid={}; V=[]; Wt=[]; I=[]
    r=10 if layer=='body' else 5
    def v(ix,iy):
        if (ix,iy) in vid: return vid[(ix,iy)]
        x,y=int(gx[ix]),int(gy[iy]); vid[(ix,iy)]=len(V); V.append((round(x*K,2),round(y*K,2)))
        acc={}; n=0
        for dy in range(-r,r+1,r//2 or 1):
            for dx in range(-r,r+1,r//2 or 1):
                for bb,w in wf(layer,max(0,x+dx),max(0,y+dy)).items(): acc[bb]=acc.get(bb,0)+w
                n+=1
        ws=sorted(((w/n,bb) for bb,w in acc.items()),reverse=True)[:3]; s=sum(w for w,_ in ws)
        Wt.append([[BI[bb],round(float(w/s),3)] for w,bb in ws]); return vid[(ix,iy)]
    for iy in range(len(gy)-1):
        for ix in range(len(gx)-1):
            xa,xb,ya,yb=gx[ix],gx[ix+1],gy[iy],gy[iy+1]
            if not al[max(0,ya-1):yb+1,max(0,xa-1):xb+1].any(): continue
            a0,a1,a2,a3=v(ix,iy),v(ix+1,iy),v(ix+1,iy+1),v(ix,iy+1); I+=[a0,a1,a2,a0,a2,a3]
    return {'v':V,'w':Wt,'i':I}
def png(a):
    bb=io.BytesIO(); Image.fromarray(a,'RGBA').save(bb,'PNG',optimize=True); return 'data:image/png;base64,'+base64.b64encode(bb.getvalue()).decode()
res={'size':[round(W*K,2),round(H*K,2)],'bones':[[n,[round(p[0]*K,2),round(p[1]*K,2)],(BI[q] if q else -1)] for n,p,q in BONES],'layers':[],'tex':{}}
for n,depth in ORDER:
    m=mesh(n,layers[n],4 if n in ('jaw','mouth') else 8); res['layers'].append({'name':n,'depth':depth,**m}); res['tex'][n]={'blue':png(layers[n]),'red':png(red(layers[n]))}
    Image.fromarray(layers[n]).save(D+f'part2_{n}.png'); print(n,len(m['v']),'verts')
# where the feet stand (rig units)
res['feet']={'hipN':BONES[9][1][0]*K,'hipF':BONES[12][1][0]*K,'groundN':296*K,'groundF':300*K,'pivot':[478*K,380*K]}
json.dump(res,open(sys.argv[1],'w'),separators=(',',':'))
