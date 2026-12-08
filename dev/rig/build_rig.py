"""Builds the Megaraptor rig: part pictures + skinned meshes (JSON) from dino/mega_<color>.png and regions.py.
Usage: python3 build_rig.py OUT.json"""
import sys, json, base64, io, math
import numpy as np, cv2
from PIL import Image, ImageDraw
sys.path.insert(0, __file__.rsplit('/',1)[0])
from regions import REG, TORSO, BONES
FAR_THIGH_SHIFT=(31,-8)
W,H=420,192; R=dict(REG); BI={b[0]:i for i,b in enumerate(BONES)}
def polymask(p):
    m=Image.new('L',(W,H),0); ImageDraw.Draw(m).polygon(p,fill=255); return np.array(m)>0
# layer -> region masks and the bones it follows
LAYERS=[
 ('farArm',   ['farArm'],             'far'),
 ('farLeg',   ['farShin','farFoot'],  'far'),
 ('body',     None,                   'body'),
 ('nearThigh',['nearThigh'],          'near'),
 ('nearLeg',  ['nearShin','nearFoot'],'near'),
 ('nearArm',  ['nearArm'],            'near'),
]
def b64png(a):
    b=io.BytesIO(); Image.fromarray(a,'RGBA').save(b,'PNG',optimize=True); return 'data:image/png;base64,'+base64.b64encode(b.getvalue()).decode()
def spine_w(x):   # weights along the spine for a body pixel at x
    pts=[('tail4',20),('tail3',65),('tail2',120),('tail1',175),('root',224),('chest',290),('neck',322),('head',352)]
    if x<=pts[0][1]: return {pts[0][0]:1}
    for (a,xa),(b,xb) in zip(pts,pts[1:]):
        if x<=xb: t=(x-xa)/(xb-xa); return {a:1-t,b:t}
    return {'head':1}
def weights_for(layer, x, y, lab):
    if layer=='body':
        w=spine_w(x)
        if lab.get('head') or lab.get('jaw'): w={'jaw':1} if lab.get('jaw') else {'head':1}
        return w
    if layer=='nearThigh':   # the top of the thigh stays with the hip so it never pokes above the back
        k=min(1,max(0,(y-46)/26)); k=k*k*(3-2*k); return {'root':1-k,'nThigh':k} if k<1 else {'nThigh':1}
    if layer=='nearLeg':  return {'nFoot':1} if y>=152 else {'nShin':1}
    if layer=='farLeg':   return {'fFoot':1} if y>=160 else ({'fShin':1} if y>=104 else {'fThigh':1})
    if layer=='nearArm':  return {'nHand':1} if y>128 else {'nArm':1}
    if layer=='farArm':   return {'fHand':1} if y>120 else {'fArm':1}
def build(color):
    src=np.array(Image.open(f'../../dino/mega_{color}.png').convert('RGBA'))
    masks={n:polymask(p) for n,p in REG}; torso=polymask(TORSO)
    # stray bits of a limb that its outline missed (claw tips, edges) join the nearest limb region
    from scipy import ndimage
    lim=np.zeros((H,W),bool)
    for n in masks:
        if n not in ('head','jaw'): lim|=masks[n]
    rest=(src[...,3]>0)&~lim&~torso
    lab,nc=ndimage.label(rest)
    names=[n for n in masks if n not in ('head','jaw')]
    dist={n:ndimage.distance_transform_edt(~masks[n]) for n in names}
    for c in range(1,nc+1):
        cm=lab==c
        if cm.sum()>400: continue
        best=min(names,key=lambda n:dist[n][cm].min())
        if dist[best][cm].min()<14: masks[best]=masks[best]|cm
    out={}
    limbs=np.zeros((H,W),bool)
    for n in masks: 
        if n not in ('head','jaw'): limbs|=masks[n]
    for name,regs,_ in LAYERS:
        if regs is None:
            a=src.copy(); cut=limbs&(src[...,3]>0); fill=cut&torso
            a[cut&~torso]=0
            # fill the torso where limbs were cut out (thigh, top of the arm) so nothing shows through when they move
            rgb=cv2.cvtColor(a[...,:3],cv2.COLOR_RGB2BGR); fm=(fill|(a[...,3]==0)).astype(np.uint8)*255
            rgb=cv2.inpaint(rgb,fm,4,cv2.INPAINT_TELEA); a[...,:3]=cv2.cvtColor(rgb,cv2.COLOR_BGR2RGB); a[fill,3]=255
            a[cut&~torso,3]=0
            # behind the near thigh: the thigh itself, a shade darker (reads as the hip in shadow when the thigh swings)
            tm=masks['nearThigh']&(src[...,3]>0); a[tm,:3]=(src[tm,:3]*0.8).astype(np.uint8); a[tm,3]=255
        else:
            m=np.zeros((H,W),bool)
            for r in regs: m|=masks[r]
            a=src.copy(); a[~m]=0
            if name=='farLeg':
                th=src.copy(); th[~masks['nearThigh']]=0; th[:92]=0; dx,dy=FAR_THIGH_SHIFT   # just its lower half: it stays under the belly
                sh=np.zeros_like(th); sh[max(0,dy):H+min(0,dy),max(0,dx):W+min(0,dx)]=th[max(0,-dy):H-max(0,dy),max(0,-dx):W-max(0,dx)]
                sh[...,:3]=(sh[...,:3]*0.72).astype(np.uint8)
                put=(sh[...,3]>0)&(a[...,3]==0); a[put]=sh[put]
        out[name]=a
    return out
def mesh(layer, a, step=4):
    al=a[...,3]>0
    if not al.any(): return None
    ys,xs=np.where(al); x0,x1,y0,y1=max(0,xs.min()-2),min(W,xs.max()+3),max(0,ys.min()-2),min(H,ys.max()+3)
    gx=list(range(x0,x1,step))+[x1]; gy=list(range(y0,y1,step))+[y1]
    vid={}; V=[]; Wt=[]; I=[]
    labmasks={n:polymask(p) for n,p in REG}
    def v(ix,iy):
        k=(ix,iy)
        if k in vid: return vid[k]
        x,y=int(gx[ix]),int(gy[iy]); vid[k]=len(V); V.append((x,y))
        # smooth weights: average over a small disk
        acc={}; n=0; r=5 if layer=='body' else 3
        for dy in range(-r,r+1,2):
            for dx in range(-r,r+1,2):
                xx=min(W-1,max(0,x+dx)); yy=min(H-1,max(0,y+dy)); lab={nm:labmasks[nm][yy,xx] for nm in labmasks}
                for b,w in weights_for(layer,xx,yy,lab).items(): acc[b]=acc.get(b,0)+w
                n+=1
        ws=sorted(((w/n,b) for b,w in acc.items()),reverse=True)[:3]; s=sum(w for w,_ in ws)
        Wt.append([[BI[b],round(float(w/s),3)] for w,b in ws]); return vid[k]
    for iy in range(len(gy)-1):
        for ix in range(len(gx)-1):
            xa,xb,ya,yb=gx[ix],gx[ix+1],gy[iy],gy[iy+1]
            if not al[max(0,ya-1):yb+1,max(0,xa-1):xb+1].any(): continue
            a0,a1,a2,a3=v(ix,iy),v(ix+1,iy),v(ix+1,iy+1),v(ix,iy+1); I+= [a0,a1,a2,a0,a2,a3]
    return {'v':V,'w':Wt,'i':I}
res={'size':[W,H],'bones':[[n,list(p),(BI[q] if q else -1)] for n,p,q in BONES],'layers':[], 'tex':{}}
layers_b=build('blue'); layers_r=build('red')
for name,_,depth in LAYERS:
    m=mesh(name,layers_b[name]); res['layers'].append({'name':name,'depth':depth,**m})
    res['tex'][name]={'blue':b64png(layers_b[name]),'red':b64png(layers_r[name])}
    Image.fromarray(layers_b[name]).save(sys.argv[1].rsplit('/',1)[0]+f'/part_{name}.png')
    print(name,len(m['v']),'verts',len(m['i'])//3,'tris')
json.dump(res,open(sys.argv[1],'w'),separators=(',',':'))
