# Home castle grounds that melt into the grass (Ethan, 2026-12-20: "the home castle backgrounds look a little sharp and
# aggressive for the map ... make those a little more fluid"). Each 222x256 hex plate becomes a rounded clearing:
# full in the middle, fading out with an uneven edge before the hex's own edge, the pixel texture softened a little.
import sys, json, base64, io, math, random
import numpy as np
from PIL import Image, ImageFilter, ImageEnhance
src=json.load(open(sys.argv[1])); out={}
W,H=222,256; cx,cy=(W-1)/2,(H-1)/2; R=H/2; ri=W/2          # pointy-top hex: radius R (centre to corner), inradius ri
yy,xx=np.mgrid[0:H,0:W].astype(np.float32); dx=(xx-cx)/ri; dy=(yy-cy)/ri
# hex distance (1.0 on the hex's flat sides) blended with a circle, so the clearing is round but still hex-ish
hexd=np.maximum(np.abs(dx), (np.abs(dx)*0.5+np.abs(dy)*math.sqrt(3)/2)); circ=np.sqrt(dx*dx+dy*dy)
d=0.45*hexd+0.55*circ
def vnoise(seed,cells):
    rng=np.random.default_rng(seed); g=rng.random((cells+1,cells+1)).astype(np.float32)
    im=Image.fromarray((g*255).astype(np.uint8)).resize((W,H),Image.BICUBIC); return np.asarray(im,np.float32)/255-0.5
SET={'dinos':dict(blur=.7,con=.86,sat=.9,seed=3),'robots':dict(blur=1.1,con=.72,sat=.85,seed=5),'mammals':dict(blur=.7,con=.88,sat=.8,seed=7),'mythical':dict(blur=.6,con=1,sat=1,seed=9)}
for k,uri in src.items():
    c=SET.get(k,dict(blur=.7,con=.88,sat=.9,seed=1))
    im=Image.open(io.BytesIO(base64.b64decode(uri.split(',',1)[1]))).convert('RGBA')
    rgb=im.convert('RGB').resize((W*2,H*2),Image.BICUBIC).filter(ImageFilter.GaussianBlur(c['blur']*2)).resize((W,H),Image.LANCZOS)
    rgb=ImageEnhance.Contrast(rgb).enhance(c['con']); rgb=ImageEnhance.Color(rgb).enhance(c['sat'])
    n=0.10*vnoise(c['seed'],5)+0.05*vnoise(c['seed']+1,11)            # an uneven edge: big lumps and small ones
    e=d+n; lo,hi=0.60,0.97                                             # solid inside lo, gone by hi
    t=np.clip((e-lo)/(hi-lo),0,1); a=1-(t*t*(3-2*t))
    a=a*(np.asarray(im.getchannel('A'),np.float32)/255)               # never past the original plate
    o=Image.merge('RGBA',(*rgb.split(),Image.fromarray((a*255).round().astype(np.uint8))))
    b=io.BytesIO(); o.save(b,'PNG',optimize=True); out[k]='data:image/png;base64,'+base64.b64encode(b.getvalue()).decode()
    o.save(f'/tmp/chk/gnd2_{k}.png')
json.dump(out,open(sys.argv[2],'w')); print({k:len(v) for k,v in out.items()})
