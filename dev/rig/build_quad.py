"""Four-legged rig builder (Triceratops first). Layers are cut from the rig-ready OpenArt picture and the body picture
made in code (trike_body.py). Usage: python3 build_quad.py OUT.json"""
import sys, json, base64, io, math
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage
D='art/'; K=0.5; NAME='trike'
full=np.array(Image.open(D+'trike_full_c.png').convert('RGBA')); body0=np.array(Image.open(D+'trike_body_s.png').convert('RGBA'))
masks=np.load(D+'trike_masks.npy',allow_pickle=True).item()
H,W=full.shape[:2]; ys=np.arange(H)[:,None]; xs=np.arange(W)[None,:]
fa=full[...,3]>0; ba=body0[...,3]>0
def pm(p):
    m=Image.new('L',(W,H),0); ImageDraw.Draw(m).polygon(p,fill=255); return np.array(m)>0
def line(pts):
    xp,yp=zip(*pts); return np.interp(np.arange(W),xp,yp)
sm=lambda e0,e1,v: (lambda t: t*t*(3-2*t))(min(1,max(0,(v-e0)/(e1-e0))))
BONES=[
 ('root',(345,195),None),('chest',(560,240),'root'),('neck',(645,270),'chest'),('head',(700,285),'neck'),('jaw',(830,330),'head'),
 ('tail1',(270,245),'root'),('tail2',(185,270),'tail1'),('tail3',(105,288),'tail2'),('tail4',(35,298),'tail3'),
 ('nThigh',(350,195),'root'),('nShin',(390,335),'nThigh'),('nFoot',(385,470),'nShin'),
 ('fThigh',(300,215),'root'),('fShin',(275,340),'fThigh'),('fFoot',(255,460),'fShin'),
 ('nUp',(560,300),'chest'),('nFore',(555,380),'nUp'),('nPaw',(568,465),'nFore'),
 ('fUp',(680,330),'chest'),('fFore',(700,385),'fUp'),('fPaw',(750,470),'fFore'),
]
BI={b[0]:i for i,b in enumerate(BONES)}; BP={b[0]:b[1] for b in BONES}
GROUND={'nh':518,'fh':495,'nf':515,'ff':505}
thigh=masks['thigh']; nhleg=masks['nhleg']; nfleg=masks['nfleg']
# far legs: what hangs below their cut line in the body picture, plus ~20 px tucked up behind the body
fh_cut=line([(200,326),(260,333),(330,352)]); ff_cut=line([(620,372),(660,364),(700,352),(745,346)])
fhp=pm([(200,300),(335,300),(335,534),(200,534)]); ffp=pm([(615,300),(795,300),(835,534),(615,534)])
def far_leg(poly,cut,capH=22):
    # the leg below its cut line (along the belly outline), plus a dome of its own skin tucked up behind the body
    leg=ba&poly&(ys>cut[None,:]+1)
    lb_,n_=ndimage.label(leg); leg=lb_==(np.argmax(ndimage.sum(leg,lb_,range(1,n_+1)))+1)
    a=body0.copy(); a[~leg]=0
    cols=np.where(leg.any(0))[0]; tops={x:np.where(leg[:,x])[0].min() for x in cols}
    row=[x for x in cols if tops[x]<=int(cut[x])+4]; x0,x1=min(row),max(row); cx=(x0+x1)/2; rx=(x1-x0)/2+1
    dome=np.zeros((H,W),bool)
    for x in range(x0,x1+1):
        h=capH*np.sqrt(max(0,1-((x-cx)/rx)**2)); yb=int(cut[x])+2; dome[max(0,int(yb-h)):yb,x]=True
    dome&=~leg
    inner=ndimage.binary_erosion(leg,iterations=3)
    _,(iy,ix)=ndimage.distance_transform_edt(~inner,return_indices=True)
    sy=np.clip(ys+capH+4,0,H-1); sx=np.broadcast_to(xs,(H,W))
    ok=inner[sy,sx]
    a[dome&ok]=body0[sy,sx][dome&ok]
    nd=dome&~ok; a[nd]=body0[iy[nd],ix[nd]]
    a[dome,3]=255
    return a
FH=far_leg(fhp,fh_cut); FF=far_leg(ffp,ff_cut)
body=body0.copy(); body[ba&fhp&(ys>fh_cut[None,:])]=0; body[ba&ffp&(ys>ff_cut[None,:])]=0
def clean(m):
    lb,n=ndimage.label(m); return lb==(np.argmax(ndimage.sum(m,lb,range(1,n+1)))+1) if n>1 else m
lb,n=ndimage.label(body[...,3]>0)
if n>1: big=np.argmax(ndimage.sum(np.ones_like(lb),lb,range(1,n+1)))+1; body[(lb!=big)&(lb>0)]=0
def take(src,m,soft=None,r=6.0):
    # soft: where the part's edge is a cut through skin (not a drawn outline) -> fade it over r px so it blends
    a=src.copy(); a[~m]=0
    if soft is not None:
        d=ndimage.distance_transform_edt(~(soft&~m)); f=np.clip(d/r,0,1)
        a[...,3]=np.where(m,(f*a[...,3]).astype(np.uint8),0)
    return a
# the thigh's bottom is a cut through the leg (the art draws thigh and shin as one pillar): fade it into the shin.
# The front leg's top is a cut through the shoulder: fade it into the body
thigh_soft=nhleg&(ys>300); nf_soft=fa&(ys<300)&~pm([(470,0),(546,0),(546,284),(470,330)])
layers={
 'farHind':FH,'farFront':FF,'body':body,
 'nearHind':take(full,nhleg),'nearThigh':take(full,thigh,soft=thigh_soft|(fa&(ys<200))),'nearFront':take(full,nfleg,soft=nf_soft,r=8),
}
for n,a2 in layers.items():   # close hairline gaps inside each part with the neighbouring colour
    al_=a2[...,3]>0; cl_=ndimage.binary_fill_holes(ndimage.binary_closing(al_,iterations=3))&~al_
    if cl_.any():
        _,(iy,ix)=ndimage.distance_transform_edt(~al_,return_indices=True); a2[cl_]=a2[iy[cl_],ix[cl_]]; a2[cl_,3]=255
for n in ('farHind','farFront'): layers[n][...,:3]=(layers[n][...,:3]*0.86).astype(np.uint8)   # further away
ORDER=['farHind','farFront','body','nearHind','nearThigh','nearFront']
HEAD=pm([(555,0),(953,0),(953,400),(720,400),(690,330),(640,300),(600,278),(565,262),(555,240)])
SPINE=[('tail4',35),('tail3',105),('tail2',185),('tail1',270),('root',345),('chest',560),('neck',645),('head',700)]
def spine_w(x):
    if x<=SPINE[0][1]: return {SPINE[0][0]:1}
    for (a,xa),(c,xc) in zip(SPINE,SPINE[1:]):
        if x<=xc: t=(x-xa)/(xc-xa); return {a:1-t,c:t}
    return {'head':1}
def limb(x,y,up,mid,low,j1,j2,soft=14):
    # three segments split at the two joints (by height), softly blended
    if y<j1[1]-soft: return {up:1}
    if y<j1[1]+soft: k=sm(j1[1]-soft,j1[1]+soft,y); return {up:1-k,mid:k}
    if y<j2[1]-soft: return {mid:1}
    if y<j2[1]+soft: k=sm(j2[1]-soft,j2[1]+soft,y); return {mid:1-k,low:k}
    return {low:1}
def wf(layer,x,y):
    x=min(W-1,max(0,x)); y=min(H-1,max(0,y))
    if layer=='body': return {'head':1} if HEAD[y,x] else spine_w(x)
    if layer=='nearThigh': return limb(x,y,'nThigh','nShin','nFoot',BP['nShin'],BP['nFoot'])   # same skin weights as the shin it overlaps
    if layer=='nearHind': return limb(x,y,'nThigh','nShin','nFoot',BP['nShin'],BP['nFoot'])
    if layer=='farHind': return limb(x,y,'fThigh','fShin','fFoot',BP['fShin'],BP['fFoot']) if y>fh_cut[x]+4 else {'fShin':1}
    if layer=='nearFront': return limb(x,y,'nUp','nFore','nPaw',BP['nFore'],BP['nPaw'])
    if layer=='farFront': return limb(x,y,'fUp','fFore','fPaw',BP['fFore'],BP['fPaw'])
def mesh(layer,a,step=8):
    al=a[...,3]>0; ys_,xs_=np.where(al); x0,x1,y0,y1=max(0,xs_.min()-3),min(W,xs_.max()+4),max(0,ys_.min()-3),min(H,ys_.max()+4)
    gx=list(range(x0,x1,step))+[x1]; gy=list(range(y0,y1,step))+[y1]; vid={}; V=[]; Wt=[]; I=[]
    r=10 if layer=='body' else 5
    def v(ix,iy):
        if (ix,iy) in vid: return vid[(ix,iy)]
        x,y=int(gx[ix]),int(gy[iy]); vid[(ix,iy)]=len(V); V.append((round(x*K,2),round(y*K,2)))
        acc={}; n=0
        for dy in range(-r,r+1,max(1,r//2)):
            for dx in range(-r,r+1,max(1,r//2)):
                for bb,w in wf(layer,x+dx,y+dy).items(): acc[bb]=acc.get(bb,0)+w
                n+=1
        ws=sorted(((w/n,bb) for bb,w in acc.items()),reverse=True)[:3]; s=sum(w for w,_ in ws)
        Wt.append([[BI[bb],round(float(w/s),3)] for w,bb in ws]); return vid[(ix,iy)]
    for iy in range(len(gy)-1):
        for ix in range(len(gx)-1):
            xa,xb,ya,yb=gx[ix],gx[ix+1],gy[iy],gy[iy+1]
            if not al[max(0,ya-1):yb+1,max(0,xa-1):xb+1].any(): continue
            a0,a1,a2,a3=v(ix,iy),v(ix+1,iy),v(ix+1,iy+1),v(ix,iy+1); I+=[a0,a1,a2,a0,a2,a3]
    return {'v':V,'w':Wt,'i':I}
def red(a):
    a=a.copy(); r,g,b=[a[...,i].astype(int) for i in range(3)]; blue=(b>r+40)&(b>g+25)
    a[blue,0],a[blue,2]=a[blue,2],(a[blue,0]*0.6).astype(np.uint8); return a
def png(a):
    bb=io.BytesIO(); Image.fromarray(a,'RGBA').save(bb,'PNG',optimize=True); return 'data:image/png;base64,'+base64.b64encode(bb.getvalue()).decode()
res={'size':[W*K,H*K],'bones':[[n,[p[0]*K,p[1]*K],(BI[q] if q else -1)] for n,p,q in BONES],'layers':[],'tex':{},'quad':True,'attack':'horns'}
for n in ORDER:
    m=mesh(n,layers[n]); res['layers'].append({'name':n,'depth':'body',**m}); res['tex'][n]={'blue':png(layers[n]),'red':png(red(layers[n]))}
    Image.fromarray(layers[n]).save(D+f'part_{NAME}_{n}.png'); print(n,len(m['v']),'verts')
res['feet']={'hipN':BP['nThigh'][0]*K,'hipF':BP['fThigh'][0]*K,'groundN':GROUND['nh']*K,'groundF':GROUND['fh']*K,'pivot':[460*K,515*K],
  'quad':{k:[BP[b][0]*K,BP[b][1]*K] for k,b in (('nh','nFoot'),('fh','fFoot'),('nf','nPaw'),('ff','fPaw'))},'stride':0.6}
res['mouth']=None
json.dump(res,open(sys.argv[1],'w'),separators=(',',':'))
