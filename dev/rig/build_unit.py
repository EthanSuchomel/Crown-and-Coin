"""Megaraptor rig v2: layers cut from two OpenArt pictures (art/full_s.png: all limbs; art/body_s.png: the same with
the near leg and arm painted out). Usage: python3 build_rig2.py OUT.json [red-tint]"""
import sys, json, base64, io, math
import numpy as np
from PIL import Image, ImageDraw
sys.path.insert(0, __file__.rsplit('/',1)[0])
import importlib
RG=importlib.import_module(sys.argv[2] if len(sys.argv)>2 else 'regions2')
PARTS,HEAD,JAW,BONES,SPINE,K,LOWER_JAW,C=RG.PARTS,RG.HEAD,RG.JAW,RG.BONES,RG.SPINE,RG.K,RG.LOWER_JAW,RG.C
BP={b[0]:b[1] for b in BONES}
D=__file__.rsplit('/',1)[0]+'/art/'
full=np.array(Image.open(D+RG.ART[0]).convert('RGBA')); body=np.array(Image.open(D+RG.ART[1]).convert('RGBA'))
H,W=full.shape[:2]; BI={b[0]:i for i,b in enumerate(BONES)}
def pm(p):
    m=Image.new('L',(W,H),0); ImageDraw.Draw(m).polygon(p,fill=255); return np.array(m)>0
M={n:pm(p) for n,p in PARTS.items()}; MH=pm(HEAD)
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
reg=ndimage.binary_dilation(M['nearThigh'],iterations=C.get('thighRegGrow',3))
wall=ndimage.binary_closing(dark,iterations=1)|~reg
lab_,_=ndimage.label(~wall); inner=lab_==lab_[C['thighSeed']]
thigh=(inner|(ndimage.binary_dilation(inner,iterations=6)&dark)|ndimage.binary_dilation(inner,iterations=1))&reg&fa
thigh=ndimage.binary_fill_holes(ndimage.binary_opening(thigh,iterations=1))
if C.get('thighClipY'): thigh&=ys>=C['thighClipY']
if C.get('thighTipOpen'):   # no thin outline spikes at the thigh's tip
    tip=(xs-C['knee'][0])**2+(ys-C['knee'][1])**2<40**2; thigh=(thigh&~tip)|(ndimage.binary_opening(thigh,iterations=C['thighTipOpen'])&tip)   # its top stays under the back line
arm=keep_big(nm&M['nearArm']); leg=keep_big(((nm&M['nearLeg'])|(nm&M['nearThigh']&(ys>C['legFromThighY'])))&~thigh)   # the knee pixels under the thigh tip belong to the shin
# the top of the shin is trimmed to a disc round the knee, so it turns in place under the thigh instead of poking out
KX,KY=C['knee']   # the knee bends smoothly (skinned), so the shin keeps its whole top
def smooth(m,r=2):
    m=ndimage.binary_opening(m,iterations=r); m=ndimage.binary_closing(m,iterations=r); return keep_big(ndimage.binary_fill_holes(m),60)
if C.get('kneeTrimR'): leg&=~((ys<KY-6)&((xs-KX)**2+(ys-KY)**2>C['kneeTrimR']**2))   # no corner of the shin's top can poke out behind the thigh
leg=smooth(leg)
lab_o,_=ndimage.label(fa&~ba&~thigh); ids=np.unique(lab_o[ndimage.binary_dilation(leg,iterations=2)&(lab_o>0)])
leg|=np.isin(lab_o,ids)&ndimage.binary_dilation(M['nearLeg']|M['nearThigh'],iterations=30)   # all of the leg the body picture doesn't have, outline included
leg|=ndimage.binary_closing(leg,iterations=4)&fa&~thigh
leg=ndimage.binary_opening(leg,iterations=2)|(leg&(ys>KY+40))   # no thin outline slivers round the knee
leg&=~((ys<KY+12)&(xs>KX)&((xs-KX)**2+(ys-KY)**2>26**2))   # nothing of the shin reaches up past the knee (it'd poke out from under the thigh)
lg_,ng_=ndimage.label(leg)
if ng_>1: leg=lg_==(np.argmax(ndimage.sum(leg,lg_,range(1,ng_+1)))+1)
arm=smooth(ndimage.binary_closing(arm,iterations=3),3); arm|=ndimage.binary_dilation(arm,iterations=5)&fa&~ba
la_,na_=ndimage.label(arm)
if na_>1: arm=la_==(np.argmax(ndimage.sum(arm,la_,range(1,na_+1)))+1)
# the far limbs: from below the belly line / under the neck, reaching ~8 px up under the body so no gap opens
ARM_CUT=C['armCut']
fleg=keep_big(M['farLeg']&fa&(ys>=C['farLegTopY']),40)
# like the near shin, the far shin's top is a disc round its knee (hidden under the belly), so it turns in place
FKX,FKY=C['farKnee']; fleg&=~((ys<FKY)&((xs-FKX)**2+(ys-FKY)**2>C['farKneeR']**2)); fleg=smooth(fleg)
if C.get('farLegFromOutline'):
    lumb_=body[...,:3].astype(int)@np.array([.3,.59,.11])
    poly=M['farLeg']; xs_in=np.where(poly.any(0))[0]; x0_,x1_=xs_in.min()-25,xs_in.max()+25
    ytop=int(min(p_[1] for p_ in PARTS['farLeg']))-40
    yo=np.full(W,-1)
    for x in range(x0_,x1_):   # the belly's lower outline in the body picture (painted-out), per column
        run=[y for y in range(ytop,H-3) if ba[y,x] and lumb_[y,x]<60 and lumb_[y-3,x]>130]
        yo[x]=run[0] if run else -1
    xs_g=np.array([x for x in range(x0_,x1_) if yo[x]>0])
    yo_s=np.interp(np.arange(W),xs_g,yo[xs_g])
    yo_s=ndimage.median_filter(yo_s,size=9).astype(int)
    below=(ys>yo_s[None,:]+2)&(xs>=x0_)&(xs<x1_)
    fleg=keep_big(poly&fa&(ys>yo_s[None,:]+C.get('farLegSkip',2)),40); fleg=smooth(fleg)
    lab_f,nf=ndimage.label(fleg)
    if nf>1: fleg=lab_f==(np.argmax(ndimage.sum(fleg,lab_f,range(1,nf+1)))+1)
    # a rounded cap of leg texture tucked up behind the belly, centred where the leg leaves the body
    yy=int(np.median(yo_s[xs_in]))+8; row=np.where(fleg[yy])[0]
    FKX,FKY=int(row.mean()),yy; R_=int((row.max()-row.min())/2)+3
    print('far knee',FKX,FKY,'r',R_)
    FARCAP=((xs-FKX)**2+(ys-FKY)**2<=R_**2)&~fleg&(ys<FKY+R_)
    BODY_KEEP_BELLY=yo_s; BELOW=below
lab_f,nf=ndimage.label(fleg)
if nf>1: fleg=lab_f==(np.argmax(ndimage.sum(fleg,lab_f,range(1,nf+1)))+1)   # one piece: no stray chips
# behind the far leg: a darker copy of the near thigh's lower part, its tip at the far knee, so a swinging far leg
# never shows a gap under the belly (it sits behind the body)
th=thigh&(ys>=150); dx,dy=105,-6
stub=np.zeros_like(th); stub[max(0,dy):H+min(0,dy),max(0,dx):W+min(0,dx)]=th[max(0,-dy):H-max(0,dy),max(0,-dx):W-max(0,dx)]
stubimg=np.zeros_like(full); stubimg[max(0,dy):H+min(0,dy),max(0,dx):W+min(0,dx)]=full[max(0,-dy):H-max(0,dy),max(0,-dx):W-max(0,dx)]
stubimg[...,:3]=(stubimg[...,:3]*0.7).astype(np.uint8); STUB=(stub&~fleg, stubimg)
farm=smooth(keep_big(M['farArm']&fa&(pm([(x,y-8) for x,y in ARM_CUT])|C['farArmFree'](xs,ys)),40))
# the far thigh (hidden in the picture): the near thigh turned to point from the far hip to the far knee, a shade
# darker, behind the far shin. It sits inside the body at rest and shows below the belly as the far leg swings.
import math
def far_thigh():
    # the near thigh itself (real painted texture), turned to run from the far hip to the far knee and darkened:
    # the far thigh the picture hides behind the body
    hn=np.array(BP['nThigh'],float); kn=np.array(BP['nShin'],float); kf=np.array(BP['fShin'],float)
    an=math.atan2(*(kn-hn)[::-1]); hf0=np.array(BP['fThigh'],float); af=math.atan2(*(kf-hf0)[::-1]); rot=af-an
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
        d=ndimage.distance_transform_edt(m); top=(ys<(C['thighFeatherY'] if n=='nearThigh' else C['armFeatherY']))
        f=np.clip(d/float(C.get('thighFeatherPx',7) if n=='nearThigh' else 7),0,1); al=np.where(top&m,(f*255),a2[...,3]).astype(np.uint8); a2[...,3]=np.where(m,al,0)
    if n=='nearLeg' and C.get('kneeFillR'):   # behind the thigh tip: more shin (hidden at rest), so a bent knee shows no gap
        R_=C['kneeFillR']; disc=((xs-KX)**2+(ys-KY)**2<=R_**2)&fa&~m
        a2[disc]=full[disc]; a2[disc,3]=255
        dk_=disc&((full[...,:3].astype(int)@np.array([.3,.59,.11]))<90)   # no outline lines in the hidden knee fill: they'd show as spikes
        okk=(a2[...,3]>0)&~dk_; _,(iy,ix)=ndimage.distance_transform_edt(~okk,return_indices=True); a2[dk_]=a2[iy[dk_],ix[dk_]]
        disc&=False
        for dy in (R_+6,R_+12,R_+18):
            src_=np.roll(full,-dy,axis=0); ok=disc&np.roll(m,-dy,axis=0)&~(a2[...,3]>0); a2[ok]=src_[ok]
        rest_=disc&~(a2[...,3]>0); a2[rest_,:3]=np.median(full[m&(ys>KY)&(ys<KY+40)][:,:3],axis=0).astype(np.uint8); a2[rest_,3]=255
    if n=='farArm' and C.get('farShoulderR'):   # a rounded shoulder at the arm's root (hidden under the neck at rest), so a lifted neck never shows a flat cut
        ax,ay=BP['fArm']; R_=C['farShoulderR']; dsc=((xs-ax)**2+(ys-ay)**2<=R_**2)&~m
        col_=np.median(full[m&(ys<ay+40)][:,:3],axis=0)*0.9; a2[dsc,:3]=col_.astype(np.uint8); a2[dsc,3]=255
        rim_=((xs-ax)**2+(ys-ay)**2<=R_**2)&((xs-ax)**2+(ys-ay)**2>(R_-2)**2)&~m; a2[rim_,:3]=(30,20,12)
    if n=='farLeg' and C.get('farLegFromOutline'):
        for dy in (R_+4,R_+10,R_+18,R_+26):
            src_=np.roll(full,-dy,axis=0); ok=FARCAP&np.roll(fleg,-dy,axis=0)&~(a2[...,3]>0); a2[ok]=src_[ok]
        rest_=FARCAP&~(a2[...,3]>0); a2[rest_,:3]=np.median(full[fleg&(ys>FKY)&(ys<FKY+40)][:,:3],axis=0).astype(np.uint8); a2[rest_,3]=255
        m=m|FARCAP
    if n=='farLeg':
        a2[m,:3]=(a2[m,:3]*C['farLegShade']).astype(np.uint8)   # the far leg a shade darker: it's further away, and its joins read as shadow
        put=FTM&~m
        if C.get('farLegFromOutline'): put&=~BELOW   # the far thigh stays hidden inside the body at rest
        a2[put]=FT[put]
    # close pinholes and hairline gaps inside the part, filled with the neighbouring colour
    al_=a2[...,3]>0; cl_=ndimage.binary_fill_holes(ndimage.binary_closing(al_,iterations=(5 if n=='farLeg' else 2)))&~al_
    if cl_.any():
        _,(iy,ix)=ndimage.distance_transform_edt(~al_,return_indices=True)
        a2[cl_]=a2[iy[cl_],ix[cl_]]; a2[cl_,3]=255
    layers[n]=a2
STUBM=STUB[0]
if C.get('farLegFromNear'):
    # the far leg is the near leg itself (thigh, shin and foot), moved to the far hip and a shade darker, so both
    # legs match; it sits behind the body, so only what hangs below the belly shows
    FDX,FDY=C['farLegFromNear']
    def shift(a,dx,dy):
        o=np.zeros_like(a); o[max(0,dy):H+min(0,dy),max(0,dx):W+min(0,dx)]=a[max(0,-dy):H-max(0,dy),max(0,-dx):W-max(0,dx)]; return o
    fl=np.zeros_like(full)
    for nn in ('nearLeg','nearThigh'):
        sh=shift(layers[nn],FDX,FDY); put=sh[...,3]>0; fl[put]=sh[put]
    if C.get('farCopyShinOnly'):
        # one smooth silhouette: dark lines inside the leg (where the thigh's outline crosses the knee) are painted
        # over with the colour next to them; only the outer outline stays
        lm=fl[...,3]>0; lumc=fl[...,:3].astype(int)@np.array([.3,.59,.11])
        inner=ndimage.binary_erosion(lm,iterations=3); seam=inner&(lumc<85)&(ys<KY+FDY+30)&(ys>KY+FDY-60)
        ok=lm&~seam; _,(iy,ix)=ndimage.distance_transform_edt(~ok,return_indices=True); fl[seam]=fl[iy[seam],ix[seam]]
    fl[...,3]=np.where(fl[...,3]>0,255,0).astype(np.uint8)
    fl[...,:3]=(fl[...,:3]*C.get('farLegShade',0.8)).astype(np.uint8)
    layers['farLeg']=fl
# the body: the painted-out picture, minus anything of the far limbs that lies outside it
bb=body.copy()
if C.get('farLegFromOutline'): bb[BELOW&(ys<H)]=0   # the body keeps its belly outline
else: bb[M['farLeg']&(ys>C['bodyFarLegY'])]=0
bb[M['farArm']&C['bodyFarArm'](xs,ys)]=0
if C.get('eraseArmCut',True): bb[pm(ARM_CUT)]=0
# the lower jaw: its own piece. The upper teeth stay on the head. Behind it, the body gets the inside of the mouth.
lj=pm(LOWER_JAW)&ba
lumb=body[...,:3].astype(int)@np.array([.3,.59,.11])
row=(xs>C['teethX'])&(ys<C['teethY'][1])&(ys>=C['teethY'][0])   # the upper teeth and the dark between them stay on the head
lj&=~row
jaw=body.copy(); jaw[~lj]=0
top=lj&~np.roll(lj,1,axis=0); jaw[top,:3]=(20,18,12)   # the jaw's cut top edge gets the art's dark line
# lower teeth along the front of the jaw (hidden behind the upper teeth when closed)
for tx in C['lowerTeeth']:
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
t=np.clip((xs-C['mouthX'][0])/float(C['mouthX'][1]-C['mouthX'][0]),0,1)
col=np.stack([110-50*(1-t), 26+0*t, 30+0*t],-1)
bb[mouth,:3]=np.broadcast_to(col,(H,W,3))[mouth].astype(np.uint8); bb[mouth,3]=255
tong=mouth&(pm(C['tongue']))
bb[tong,:3]=(165,66,76)
# the stretchy inside: its top follows the head, its bottom the jaw, so an open mouth is never see-through
mo=np.zeros_like(bb); mo[mouth]=bb[mouth]
layers['mouth']=mo
# the body is one piece: stray bits left over from the painted-out limbs go
lb_,nb_=ndimage.label(bb[...,3]>0)
if nb_>1:
    big_=np.argmax(ndimage.sum(np.ones_like(lb_),lb_,range(1,nb_+1)))+1; bb[(lb_!=big_)&(lb_>0)]=0
layers['body']=bb
ORDER=[('farArm','far'),('farLeg','far'),('body','body'),('mouth','body'),('jaw','body'),('nearLeg','near'),('nearThigh','near'),('nearArm','near')]   # the thigh sits over the top of the shin
def spine_w(x):
    if x<=SPINE[0][1]: return {SPINE[0][0]:1}
    for (a,xa),(c,xc) in zip(SPINE,SPINE[1:]):
        if x<=xc: t=(x-xa)/(xc-xa); return {a:1-t,c:t}
    return {'head':1}
def wf(layer,x,y):
    if layer=='farLeg' and C.get('farLegFromNear'):   # same weights as the near leg, on the far bones
        FDX,FDY=C['farLegFromNear']; x2,y2=x-FDX,y-FDY
        lay='nearThigh' if thigh[min(H-1,max(0,y2)),min(W-1,max(0,x2))] else 'nearLeg'
        w=wf(lay,x2,y2); return {('f'+b[1:] if b[0]=='n' and b[1].isupper() else b):v for b,v in w.items()}
    sm=lambda e0,e1,v: (lambda t: t*t*(3-2*t))(min(1,max(0,(v-e0)/(e1-e0))))
    if layer=='jaw': return {'jaw':1}
    if layer=='mouth':
        k=sm(*C['mouthBlend'],y); return {'head':1-k,'jaw':k} if 0<k<1 else ({'jaw':1} if k>=1 else {'head':1})
    if layer=='body':
        if MH[min(H-1,y),min(W-1,x)]: return {'head':1}
        return spine_w(x)
    if layer=='nearThigh':   # a solid piece turning on the hip; its tip bends a little with the knee
        if C.get('thighHipBlend') and y<C['thighHipBlend'][1]:   # its unoutlined top stays with the hip, so it never slides over the body
            k=sm(*C['thighHipBlend'],y); return {'root':1-k,'nThigh':k} if k>0.01 else {'root':1}
        dk=math.hypot(x-KX,y-KY); k=0.5*(1-sm(0,26,dk)); return {'nThigh':1-k,'nShin':k} if k>0.01 else {'nThigh':1}
    if layer=='nearLeg' and 'hock' in C:
        hx_,hy_=C['hock']
        if y>=C['nearFootY']: return {'nFoot':1}
        if y>hy_+10: return {'nMeta':1}
        if y>hy_-10: k=sm(hy_-10,hy_+10,y); return {'nShin':1-k,'nMeta':k}
        dk=math.hypot(x-KX,y-KY)
        if y<KY+10 and dk<40: k=sm(6,40,dk); return {'nShin':1-k*0.6,'nThigh':k*0.6} if k>0.01 else {'nShin':1}
        return {'nShin':1}
    if layer=='nearLeg':
        if y>=C['nearFootY']: return {'nFoot':1}
        dk=math.hypot(x-KX,y-KY)
        if y<KY+10 and dk<40: k=sm(6,40,dk); return {'nShin':1-k*0.6,'nThigh':k*0.6} if k>0.01 else {'nShin':1}   # the top of the shin follows the thigh: a soft knee
        return {'nShin':1}
    if layer=='farLeg' and 'farHock' in C:
        hx_,hy_=C['farHock']
        if y>=C['farFootY']: return {'fFoot':1}
        if FTM[min(H-1,y),min(W-1,x)] and not fleg[min(H-1,y),min(W-1,x)]: return {'fThigh':1}
        if y>hy_+10: return {'fMeta':1}
        if y>hy_-10: k=sm(hy_-10,hy_+10,y); return {'fShin':1-k,'fMeta':k}
        if C.get('farKneeSoft') and y<FKY+C['farKneeSoft']:
            k=sm(FKY-6,FKY+C['farKneeSoft'],y); return {'fThigh':1-k,'fShin':k} if k<0.99 else {'fShin':1}
        return {'fShin':1}
    if layer=='farLeg':
        if y>=C['farFootY']: return {'fFoot':1}
        if C.get('farKneeSoft') and y<FKY+C['farKneeSoft'] and fleg[min(H-1,y),min(W-1,x)]:   # a soft far knee: the top of the shin follows the thigh
            k=sm(FKY-6,FKY+C['farKneeSoft'],y); return {'fThigh':1-k,'fShin':k} if k<0.99 else {'fShin':1}
        return {'fThigh':1} if (FTM[min(H-1,y),min(W-1,x)] and not fleg[min(H-1,y),min(W-1,x)]) else {'fShin':1}
    if layer=='nearArm':   # one piece from the shoulder (painted body behind it), the claws bending at the wrist
        if C.get('armBall'):   # a round shoulder drawn on the body: it stays on the chest, the arm swings below it
            if y<C['armBall'][1]:
                k=sm(*C['armBall'],y); return {'chest':1-k,'nArm':k} if k>0.01 else {'chest':1}
        k=sm(*C['nHandBlend'],y); return {'nArm':1-k,'nHand':k} if 0<k<1 else ({'nHand':1} if k>=1 else {'nArm':1})
    if layer=='farArm':
        k=sm(*C['fHandBlend'],y); return {'fArm':1-k,'fHand':k} if 0<k<1 else ({'fHand':1} if k>=1 else {'fArm':1})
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
    Image.fromarray(layers[n]).save(D+f'part_{RG.NAME}_{n}.png'); print(n,len(m['v']),'verts')
# where the feet stand (rig units)
res['feet']={'hipN':BP['nThigh'][0]*K,'hipF':BP['fThigh'][0]*K,'groundN':C['ground'][0]*K,'groundF':C['ground'][1]*K,'pivot':[C['pivot'][0]*K,C['pivot'][1]*K],'off':C.get('footOff',0),'offF':C.get('footOffF',C.get('footOff',0))}
res['attack']=C.get('attack','attack'); res['mouth']=[C['mouthTip'][0]*K,C['mouthTip'][1]*K] if C.get('mouthTip') else None
json.dump(res,open(sys.argv[1],'w'),separators=(',',':'))
