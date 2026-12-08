"""Dilophosaurus rig regions, in pixels of art/dilo_full_s.png (932x428; rig-ready OpenArt picture keyed, 0.45x)."""
ART=('dilo_full_s.png','dilo_body_s.png'); NAME='dilo'
PARTS = {
 'nearThigh': [(424,178),(432,156),(446,141),(464,133),(484,131),(503,136),(518,148),(528,166),(531,190),(530,215),(520,250),(500,275),(482,288),(465,280),(445,255),(428,225),(420,200)],
 'nearLeg':   [(430,240),(512,255),(505,290),(470,305),(440,330),(420,360),(425,380),(462,392),(470,428),(355,428),(360,385),(380,370),(395,330),(415,290)],
 'nearArm':   [(612,180),(625,168),(665,166),(678,200),(690,225),(705,245),(725,290),(722,315),(700,315),(688,300),(680,280),(665,270),(645,240),(615,215)],
 'farArm':    [(705,180),(735,178),(750,210),(775,225),(800,250),(805,298),(780,298),(765,280),(755,260),(735,240),(712,215)],
 'farLeg':    [(538,228),(628,228),(616,290),(610,360),(642,375),(668,395),(668,428),(552,428),(552,385),(558,330),(542,280)],
}
HEAD = [(775,0),(932,0),(932,130),(775,130)]
JAW  = []
BONES = [
 ('root',(475,165),None), ('chest',(630,170),'root'), ('neck',(735,140),'chest'), ('head',(800,80),'neck'), ('jaw',(805,98),'head'),
 ('tail1',(380,165),'root'), ('tail2',(270,160),'tail1'), ('tail3',(160,158),'tail2'), ('tail4',(55,165),'tail3'),
 ('nThigh',(475,165),'root'), ('nShin',(480,272),'nThigh'), ('nFoot',(400,372),'nShin'),
 ('fThigh',(495,165),'root'), ('fShin',(582,250),'fThigh'), ('fFoot',(590,372),'fShin'),
 ('nArm',(650,185),'chest'), ('nHand',(695,250),'nArm'), ('fArm',(728,200),'chest'), ('fHand',(765,240),'fArm'),
]
SPINE = [('tail4',55),('tail3',160),('tail2',270),('tail1',380),('root',475),('chest',630),('neck',735),('head',800)]
K = 0.5
LOWER_JAW = [(805,93),(820,96),(845,99),(870,103),(918,104),(923,110),(916,118),(860,121),(830,122),(808,118),(802,105)]
C = dict(
 thighSeed=(200,475), knee=(480,272), legFromThighY=250, nearFootY=368,
 farLegTopY=242, bodyFarLegY=238, farKnee=(582,250), farKneeR=24, farFootY=368,
  armFeatherY=210, nHandBlend=(238,262), fHandBlend=(226,252),
 armCut=[(700,218),(728,196),(762,196),(805,225),(812,300),(700,300)], farArmFree=lambda xs,ys:(xs>762), bodyFarArm=lambda xs,ys:(ys>205),
 teethX=870, teethY=(102,109), lowerTeeth=range(878,914,9), tongue=[(820,104),(890,110),(905,113),(890,116),(822,114)], mouthX=(800,915), mouthBlend=(100,122),
 thighRegGrow=1, thighClipY=163, thighFeatherY=200, thighFeatherPx=14, eraseArmCut=False, farShoulderR=14, armBall=(196,216), attack='spit', mouthTip=(918,108),
 ground=(372,372), pivot=(475,418), farLegShade=0.84,
)
