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
# far limbs and near limbs: from the full picture
for n in ['farArm','farLeg','nearThigh','nearLeg','nearArm']:
    a=full.copy(); a[~M[n]]=0
    # near leg: leave out what the thigh already covers (the thigh is drawn on top)
    if n=='nearLeg': a[M['nearThigh']&(np.arange(H)[:,None]<200)]=0
    layers[n]=a
# body: the painted-out picture, minus the far limbs where they leave the body
ys=np.arange(H)[:,None]; xs=np.arange(W)[None,:]
b=body.copy()
b[M['farLeg']&(ys>203)]=0
b[M['farArm']&((xs>742)|(ys>150))]=0
b[pm([(690,172),(750,130),(795,128),(795,245),(690,245)])]=0   # the far arm's root under the neck (it moves with the arm)
layers['body']=b
ORDER=[('farArm','far'),('farLeg','far'),('body','body'),('nearThigh','near'),('nearLeg','near'),('nearArm','near')]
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
    if layer=='farLeg':  return {'fFoot':1} if y>=298 else ({'fShin':1} if y>=205 else {'fThigh':1})
    if layer=='nearArm': return {'nHand':1} if y>=232 else {'nArm':1}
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
