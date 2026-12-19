import numpy as np, cv2, sys, anim_g, grid, overlay
from rig_g import *
P=np.load('grif_P.npy').astype(float); I3=np.load('grif_I.npy').reshape(-1,3); idx=np.load('idx.npy'); w0=np.load('w0.npy')
MI,MD=fold_morph(P); P2=P.copy(); P2[MI]+=MD; W,T,mw=anim_g.stand(); Q=anim_g.skin(P2,idx,w0,W,T)
mode=sys.argv[1] if len(sys.argv)>1 else 'cam'
sel=np.ones(len(P),bool)
if 'nofar' in sys.argv:
    lab=np.load('grif_comp.npy'); cnt=np.bincount(lab); wf=wing_w(P,'f'); pf=(np.bincount(lab,weights=wf,minlength=len(cnt))/np.maximum(cnt,1))>=0.5; sel=~pf[lab]
if mode=='cam': A=overlay.project(Q)
else: A=Q
img=grid.gridview(A,I3,sel,'/tmp/dbg.png','side',S=900,step=0.05,tex='grif_tex.png',UV='grif_UV.npy')
