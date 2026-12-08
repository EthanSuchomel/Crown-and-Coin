"""Triceratops: make the 'body without near legs' picture in code (Ethan, 2026-12-08: no second OpenArt edit).
The near legs are cut along their outlines; where they covered the body, skin is cloned from the body beside them;
the belly line is closed with the art's own outline. Writes art/trike_body_s.png (and preview)."""
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage
D='art/'
full=np.array(Image.open(D+'trike_full_s.png').convert('RGBA')); H,W=full.shape[:2]
# keying fringe: purple-tinted dark pixels along the outline -> the art's outline brown
_r,_g,_b=[full[...,i].astype(int) for i in range(3)]
purple=(full[...,3]>0)&(_r>_g+12)&(_b>_g+12)&(_b<_r+50)&((_r+_g+_b)<360)
full[purple,:3]=(28,18,10); print('fringe px fixed',purple.sum())
Image.fromarray(full).save(D+'trike_full_c.png')
ys=np.arange(H)[:,None]; xs=np.arange(W)[None,:]
fa=full[...,3]>0; lum=full[...,:3].astype(int)@np.array([.3,.59,.11])
def pm(p):
    m=Image.new('L',(W,H),0); ImageDraw.Draw(m).polygon(p,fill=255); return np.array(m)>0
# the thigh: what its dark outline encloses (flood from its middle), plus the outline
THIGH=[(288,205),(308,174),(345,158),(382,160),(408,172),(421,198),(424,260),(422,346),(395,352),(360,350),(333,346),(308,326),(286,302),(279,260)]
thigh=pm(THIGH)&fa
print('thigh px',thigh.sum(), 'bbox', np.where(thigh.any(0))[0][[0,-1]], np.where(thigh.any(1))[0][[0,-1]])
# the belly's bottom line where the near legs hang (follows the pale band's bottom outline)
def line(pts):
    xp,yp=zip(*pts); return np.interp(np.arange(W),xp,yp)
belly=line([(0,9999),(268,336),(300,340),(360,352),(420,368),(440,380),(470,383),(500,382),(560,378),(600,379),(620,377),(640,367),(650,360),(700,336),(W,9999)])
below=ys>belly[None,:]
# the near legs, traced along their own outlines in the art (1:1). The hind leg's top runs up under the thigh
# (it is covered there and moves with the thigh), so no gap can open at the knee
NH_POLY=[(305,300),(424,300),(421,340),(413,360),(406,380),(440,396),(470,534),(314,534),(314,345),(318,335)]
NF_POLY=[(496,430),(494,375),(500,352),(510,335),(520,318),(532,298),(545,283),(560,265),(590,258),(615,270),(614,300),
         (612,330),(608,348),(602,365),(593,377),(585,388),(583,420),(600,450),(636,480),(637,534),(490,534)]
nhleg=fa&pm(NH_POLY); nfleg=fa&pm(NF_POLY)
for m_ in (nhleg,nfleg):   # drop specks and 1-2 px slivers along the cut
    m_[:]=ndimage.binary_opening(m_,iterations=1)|(m_&ndimage.binary_erosion(m_,iterations=1))
    lb,nb=ndimage.label(m_); m_[:]=lb==(np.argmax(ndimage.sum(m_,lb,range(1,nb+1)))+1)
# the hole inside the body = thigh + the front leg's top above the belly line
hole=(thigh|nfleg)&~below
body=full.copy()
body[below&ndimage.binary_dilation(nhleg|nfleg,iterations=2)]=0
# behind the near legs: the legs' own picture in shadow (like a hip or shoulder turned away from the light). It is
# covered at rest and only peeks out at the edges as a leg swings, where a darker copy of the same muscle reads naturally
out=body.copy()
out[hole,:3]=(full[hole,:3]*0.72).astype(np.uint8); out[hole,3]=255
# no outline lines inside the shaded patch (they'd read as seams when a leg swings off them)
lumh=out[...,:3].astype(int)@np.array([.3,.59,.11]); dk=ndimage.binary_erosion(hole,iterations=3)&(lumh<55)
ok=(out[...,3]>0)&~dk; _,(iy,ix)=ndimage.distance_transform_edt(~ok,return_indices=True); out[dk]=out[iy[dk],ix[dk]]
# close the belly with the art's outline: 2 dark px along the bottom where legs were cut
edge=(out[...,3]>0)&~np.roll(out[...,3]>0,-1,axis=0)&(pm([(330,330),(440,330),(440,400),(330,400)])|pm([(470,330),(660,330),(660,400),(470,400)]))
for k in range(3): out[np.roll(edge,-k,axis=0)&(out[...,3]>0),:3]=(28,18,10)
Image.fromarray(out).save(D+'trike_body_s.png')
np.save(D+'trike_masks.npy',{'thigh':thigh,'nhleg':nhleg,'nfleg':nfleg,'belly':belly},allow_pickle=True)
bg=Image.new('RGBA',(W,H),(40,60,40,255)); bg.alpha_composite(Image.fromarray(out)); bg.save(D+'trike_body_preview.png')
cut=np.zeros((H,W,4),np.uint8); cut[...]=(40,60,40,255); cut[fa]=full[fa]; cut[fa,:3]=(cut[fa,:3]*0.35).astype(np.uint8)
for m_,c in ((thigh,(255,80,80)),(nhleg,(255,170,0)),(nfleg,(255,0,255))): cut[m_,:3]=(cut[m_,:3]*0.4+np.array(c)*0.6).astype(np.uint8)
Image.fromarray(cut).save(D+'trike_cut_preview.png')
