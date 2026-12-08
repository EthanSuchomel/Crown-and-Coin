"""Megaraptor rig v2: layers cut from two OpenArt pictures (art/full_s.png: all limbs; art/body_s.png: the same with
the near leg and arm painted out). Usage: python3 build_rig2.py OUT.json [red-tint]"""
import sys, json, base64, io
import numpy as np
from PIL import Image, ImageDraw
sys.path.insert(0, __file__.rsplit('/',1)[0])
from regions2 import PARTS, HEAD, JAW, BONES, SPINE, K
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
thigh=keep_big(ndimage.binary_opening(nm&M['nearThigh'],iterations=2)&nm,200); arm=keep_big(nm&M['nearArm']); leg=keep_big(nm&M['nearLeg']&~thigh)
# the top of the shin is trimmed to a disc round the knee, so it turns in place under the thigh instead of poking out
KX,KY=455,218; leg&=~((ys<KY)&((xs-KX)**2+(ys-KY)**2>30**2))
# the far limbs: from below the belly line / under the neck, reaching ~8 px up under the body so no gap opens
ARM_CUT=[(690,172),(750,130),(795,128),(795,245),(690,245)]
fleg=keep_big(M['farLeg']&fa&(ys>=196),40)
# like the near shin, the far shin's top is a disc round its knee (hidden under the belly), so it turns in place
FKX,FKY=580,214; fleg&=~((ys<FKY)&((xs-FKX)**2+(ys-FKY)**2>24**2))
# behind the far leg: a darker copy of the near thigh's lower part, its tip at the far knee, so a swinging far leg
# never shows a gap under the belly (it sits behind the body)
th=thigh&(ys>=150); dx,dy=105,-6
stub=np.zeros_like(th); stub[max(0,dy):H+min(0,dy),max(0,dx):W+min(0,dx)]=th[max(0,-dy):H-max(0,dy),max(0,-dx):W-max(0,dx)]
stubimg=np.zeros_like(full); stubimg[max(0,dy):H+min(0,dy),max(0,dx):W+min(0,dx)]=full[max(0,-dy):H-max(0,dy),max(0,-dx):W-max(0,dx)]
stubimg[...,:3]=(stubimg[...,:3]*0.7).astype(np.uint8); STUB=(stub&~fleg, stubimg)
farm=keep_big(M['farArm']&fa&(pm([(x,y-8) for x,y in ARM_CUT])|(xs>742)),40)
# the far thigh (hidden in the picture): the near thigh turned to point from the far hip to the far knee, a shade
# darker, behind the far shin. It sits inside the body at rest and shows below the belly as the far leg swings.
import math
def far_thigh():
    # a smooth thigh shape from the far hip to the far knee, in the far leg's own colour, outlined like the art
    hf=np.array([498,125.]); kf=np.array([580,214.]); ax=kf-hf; L=np.linalg.norm(ax); ang=math.degrees(math.atan2(ax[1],ax[0]))
    col=np.median(full[fleg&(ys<280)&(ys>230)][:,:3],axis=0)*0.82
    big=Image.new('RGBA',(int(L*1.3)*4,90*4),(0,0,0,0)); d=ImageDraw.Draw(big)
    w,h=big.size; d.ellipse([0,0,w-1,h-1],fill=(22,24,14,255)); d.ellipse([10,10,w-11,h-11],fill=tuple(int(c) for c in col)+(255,))
    d.ellipse([w*0.18,h*0.22,w*0.8,h*0.62],fill=tuple(int(min(255,c*1.12)) for c in col)+(255,))   # a soft highlight
    sm_=big.resize((w//4,h//4),Image.LANCZOS).rotate(-ang,expand=True,resample=Image.BICUBIC)
    out=Image.new('RGBA',(W,H),(0,0,0,0)); c=hf+ax*0.55
    out.alpha_composite(sm_,(int(c[0]-sm_.width/2),int(c[1]-sm_.height/2)))
    o=np.array(out); al=o[...,3]>128; o[~al]=0; o[al,3]=255; return o
FT=far_thigh(); FTM=(FT[...,3]>0)
for n,m in [('nearThigh',thigh),('nearLeg',leg),('nearArm',arm),('farLeg',fleg),('farArm',farm)]:
    a2=full.copy(); a2[~m]=0
    if n=='farLeg': put=FTM&~m; a2[put]=FT[put]
    if n=='nearLeg':   # fill the knee disc where the picture had the thigh, in the shin's own colour
        disc=((xs-KX)**2+(ys-KY)**2<=28**2)&~m
        # textured from the shin just below (same columns), so it reads as more leg, not a flat patch
        for dy in (34,42,50,26):
            src=np.roll(full,-dy,axis=0); ok=disc&np.roll(m,-dy,axis=0)&~(a2[...,3]>0)
            a2[ok]=src[ok]
        rest=disc&~(a2[...,3]>0); col=np.median(full[leg&(ys>230)&(ys<260)][:,:3],axis=0); a2[rest,:3]=col.astype(np.uint8); a2[rest,3]=255
    layers[n]=a2
STUBM=STUB[0]
# the body: the painted-out picture, minus anything of the far limbs that lies outside it
bb=body.copy()
bb[M['farLeg']&(ys>203)]=0
bb[M['farArm']&((xs>742)|(ys>150))]=0
bb[pm(ARM_CUT)]=0
layers['body']=bb
ORDER=[('farArm','far'),('farLeg','far'),('body','body'),('nearLeg','near'),('nearThigh','near'),('nearArm','near')]   # the thigh sits over the top of the shin
def spine_w(x):
    if x<=SPINE[0][1]: return {SPINE[0][0]:1}
    for (a,xa),(c,xc) in zip(SPINE,SPINE[1:]):
        if x<=xc: t=(x-xa)/(xc-xa); return {a:1-t,c:t}
    return {'head':1}
def wf(layer,x,y):
    sm=lambda e0,e1,v: (lambda t: t*t*(3-2*t))(min(1,max(0,(v-e0)/(e1-e0))))
    if layer=='body':
        if MJ[min(H-1,y),min(W-1,x)]: return {'jaw':1}
        if MH[min(H-1,y),min(W-1,x)]: return {'head':1}
        return spine_w(x)
    if layer=='nearThigh': k=sm(95,150,y); return {'root':1-k,'nThigh':k}
    if layer=='nearLeg': return {'nFoot':1} if y>=292 else {'nShin':1}
    if layer=='farLeg':
        if y>=298: return {'fFoot':1}
        return {'fThigh':1} if (FTM[min(H-1,y),min(W-1,x)] and not fleg[min(H-1,y),min(W-1,x)]) else {'fShin':1}
    if layer=='nearArm':   # the armband stays on the shoulder; the arm bends below it
        if y>=232: return {'nHand':1}
        k=sm(160,190,y); return {'chest':1-k,'nArm':k} if k<1 else {'nArm':1}
    if layer=='farArm':  return {'fHand':1} if y>=212 else {'fArm':1}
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
    m=mesh(n,layers[n]); res['layers'].append({'name':n,'depth':depth,**m}); res['tex'][n]={'blue':png(layers[n]),'red':png(red(layers[n]))}
    Image.fromarray(layers[n]).save(D+f'part2_{n}.png'); print(n,len(m['v']),'verts')
# where the feet stand (rig units)
res['feet']={'hipN':BONES[9][1][0]*K,'hipF':BONES[12][1][0]*K,'groundN':296*K,'groundF':300*K,'pivot':[478*K,380*K]}
json.dump(res,open(sys.argv[1],'w'),separators=(',',':'))
