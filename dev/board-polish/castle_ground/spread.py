# Home castle grounds that spread out into the hexes around them (Ethan, 2026-12-20: "make it that it spreads out to the
# other hexes instead of receding"). The faction's ground covers the whole home hex, then runs out over the
# neighbouring hexes and fades away with an uneven edge, like the land around the castle has turned into theirs.
# In: the original hex plates (ground_old.json). Out: square pictures 5 inradii across, centred on the home hex.
import sys, json, base64, io, math
import numpy as np
from PIL import Image, ImageFilter, ImageEnhance, ImageOps
src=json.load(open(sys.argv[1])); out={}
ri=111; SPAN=5; S=SPAN*ri                         # the hex plate is 222x256 (inradius 111); the picture is 5 inradii (555 px) across
yy,xx=np.mgrid[0:S,0:S].astype(np.float32); c=(S-1)/2; dx=(xx-c)/ri; dy=(yy-c)/ri
hexd=np.maximum(np.abs(dx), np.abs(dx)*0.5+np.abs(dy)*math.sqrt(3)/2)   # 1.0 on the home hex's flat sides, 2.0 at the next hexes' centres
d=0.6*hexd+0.4*np.sqrt(dx*dx+dy*dy)
def vnoise(seed,cells):
    g=np.random.default_rng(seed).random((cells+1,cells+1)).astype(np.float32)
    return np.asarray(Image.fromarray((g*255).astype(np.uint8)).resize((S,S),Image.BICUBIC),np.float32)/255-0.5
SET={'dinos':dict(blur=.5,con=.92,sat=.95,seed=3),'robots':dict(blur=.8,con=.8,sat=.9,seed=5),'mammals':dict(blur=.3,con=.95,sat=.92,seed=7),'mythical':dict(blur=.4,con=1,sat=1,seed=9)}
# painted grounds that replace a faction's old plate (Ethan, 2026-12-20: "make the mammals more of a savanna look")
TEX={'mammals':'dev/board-polish/castle_ground/src/savanna_pick.png'}; TEX_PX=500   # its 1024 px square drawn about 2.25 hexes across
ROBOTS_LIKE='dinos'   # Ethan, 2026-12-20: "give the robots the same background as the dinosaurs"
src=dict(src); src['robots']=src[ROBOTS_LIKE]
for k,uri in src.items():
    cf=SET.get(k,dict(blur=.5,con=.92,sat=.92,seed=1))
    if k=='robots': cf=dict(SET[ROBOTS_LIKE],seed=SET['robots']['seed'])   # the same ground, its own edge
    plate=Image.open(io.BytesIO(base64.b64decode(uri.split(',',1)[1]))).convert('RGB')
    if k=='mythical':   # the Mythical's ground is a drop into nothing: black in the middle, deep blue-black round it
        rim=np.array(plate.getpixel((14,128)),np.float32); r=np.clip(np.sqrt(dx*dx+dy*dy)/1.15,0,1)[...,None]
        big=Image.fromarray((rim*(r**1.6)).clip(0,255).astype(np.uint8),'RGB')
    elif k in TEX:   # a painted ground of its own (the Mammals' savanna, Ethan's OpenArt pick): scaled to the map and repeated
        tex=Image.open(TEX[k]).convert('RGB'); tex=tex.resize((TEX_PX,TEX_PX),Image.LANCZOS)
        big=Image.new('RGB',(S,S)); o0=(S-TEX_PX)//2
        for y in range(o0-TEX_PX,S,TEX_PX):
            for x in range(o0-TEX_PX,S,TEX_PX): big.paste(tex,(x,y))
    else:
        band=plate.crop((0,66,222,190))                             # a strip that lies wholly inside the hex
        tile=Image.new('RGB',(444,248)); tile.paste(band,(0,0)); tile.paste(ImageOps.mirror(band),(222,0))
        tile.paste(ImageOps.flip(tile.crop((0,0,444,124))),(0,124))  # mirrored both ways, so it repeats without seams
        big=Image.new('RGB',(S,S))
        for y in range(-124,S,248):
            for x in range(0,S,444): big.paste(tile,(x,y))
        # the real plate in the middle (its own art), the repeated ground round it
        hexmask=Image.open(io.BytesIO(base64.b64decode(uri.split(',',1)[1]))).convert('RGBA').getchannel('A').filter(ImageFilter.GaussianBlur(6))
        big.paste(plate,(int(c-110.5),int(c-127.5)),hexmask)
    big=big.filter(ImageFilter.GaussianBlur(cf['blur'])); big=ImageEnhance.Contrast(big).enhance(cf['con']); big=ImageEnhance.Color(big).enhance(cf['sat'])
    e=d+0.30*vnoise(cf['seed'],6)+0.12*vnoise(cf['seed']+1,14)   # an uneven edge: big lobes and small ones
    lo,hi=1.2,2.0                                                # solid over the home hex and a little past it, gone by the next hexes' far side
    t=np.clip((e-lo)/(hi-lo),0,1); a=1-(t*t*(3-2*t))
    a=np.maximum(a, (hexd<=0.98).astype(np.float32))             # the home hex itself always fully covered
    a=a*np.clip((SPAN/2-0.08-np.maximum(np.abs(dx),np.abs(dy)))/0.25,0,1)   # and nothing left at the picture's edge
    o=Image.merge('RGBA',(*big.split(),Image.fromarray((a*255).round().astype(np.uint8))))
    b=io.BytesIO(); o.save(b,'WEBP',quality=86,method=6); out[k]='data:image/webp;base64,'+base64.b64encode(b.getvalue()).decode()
    o.save(f'/tmp/chk/gnd3_{k}.png')
json.dump(out,open(sys.argv[2],'w')); print({k:len(v)//1024 for k,v in out.items()},'KB')
