"""Writes the rig editor's starting data for the Triceratops: the picture and the current cut of every part.
Usage (from dev/rig): python3 editor/make_start.py"""
import json, shutil, numpy as np
from PIL import Image, ImageDraw
D='art/'; full=np.array(Image.open(D+'trike_full_c.png').convert('RGBA')); H,W=full.shape[:2]
masks=np.load(D+'trike_masks.npy',allow_pickle=True).item()
def rle(m):
    f=m.reshape(-1).astype(np.uint8); ch=np.flatnonzero(np.diff(f))+1; b=np.concatenate([[0],ch,[f.size]]); runs=np.diff(b).tolist()
    if f[0]: runs=[0]+runs
    return ','.join(np.base_repr(r,36).lower() for r in runs)
alpha=lambda n: np.array(Image.open(D+f'part_trike_{n}.png'))[...,3]>0
def pm(p):
    m=Image.new('L',(W,H),0); ImageDraw.Draw(m).polygon(p,fill=255); return np.array(m)>0
fa=full[...,3]>0
HEAD=pm([(555,0),(953,0),(953,400),(720,400),(690,330),(640,300),(600,278),(565,262),(555,240)])&fa
M={'farHind':alpha('farHind'),'farFront':alpha('farFront'),'body':alpha('body'),'nearHind':masks['nhleg'],'nearThigh':masks['thigh'],'nearFront':masks['nfleg'],'head':HEAD}
BONES=[('root',(345,195),None),('chest',(560,240),'root'),('neck',(645,270),'chest'),('head',(700,285),'neck'),('jaw',(830,330),'head'),
 ('tail1',(270,245),'root'),('tail2',(185,270),'tail1'),('tail3',(105,288),'tail2'),('tail4',(35,298),'tail3'),
 ('nThigh',(350,195),'root'),('nShin',(390,335),'nThigh'),('nFoot',(385,470),'nShin'),
 ('fThigh',(300,215),'root'),('fShin',(275,340),'fThigh'),('fFoot',(255,460),'fShin'),
 ('nUp',(560,300),'chest'),('nFore',(555,380),'nUp'),('nPaw',(568,465),'nFore'),
 ('fUp',(680,330),'chest'),('fFore',(700,385),'fUp'),('fPaw',(750,470),'fFore')]
cfg={'unit':'trike','name':'Triceratops','template':'quad','w':W,'h':H,'K':0.5,'bones':[[n,list(p),q] for n,p,q in BONES],
 'ground':{'nh':518,'fh':495,'nf':515,'ff':505},'pivot':[460,515],'stride':0.6,'attack':'horns',
 'spine':['tail4','tail3','tail2','tail1','root','chest','neck','head'],
 'masks':{k:rle(v&fa) for k,v in M.items()}}
json.dump(cfg,open('editor/trike_start.json','w'),separators=(',',':'))
shutil.copy(D+'trike_full_c.png','editor/trike_full.png'); shutil.copy('rig_runtime.js','editor/rig_runtime.js')
print({k:len(v) for k,v in cfg['masks'].items()})
