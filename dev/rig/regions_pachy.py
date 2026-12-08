"""Pachycephalosaurus rig regions, in pixels of art/pachy_full_s.png (948x468; rig-ready OpenArt picture keyed, 0.45x)."""
ART=('pachy_full_s.png','pachy_body_s.png'); NAME='pachy'
PARTS = {
 'nearThigh': [(418,230),(425,200),(440,180),(465,170),(495,172),(515,185),(528,210),(530,240),(525,265),(510,285),(492,300),(475,302),(458,290),(440,270),(425,250)],
 'nearLeg':   [(425,270),(520,275),(510,310),(470,330),(445,360),(425,395),(430,420),(468,432),(475,468),(370,468),(372,425),(388,410),(400,370),(420,320)],
 'nearArm':   [(652,205),(668,188),(705,188),(720,215),(728,245),(745,280),(755,335),(735,340),(715,320),(705,300),(690,285),(675,260),(655,235)],
 'farArm':    [(735,215),(770,215),(790,250),(812,270),(822,322),(790,324),(780,300),(765,285),(748,265),(738,240)],
 'farLeg':    [(555,270),(670,270),(655,330),(645,400),(675,415),(690,468),(560,468),(565,420),(570,370),(560,320)],
}
HEAD = [(785,0),(948,0),(948,178),(785,178)]
JAW  = []
BONES = [
 ('root',(472,205),None), ('chest',(660,215),'root'), ('neck',(760,175),'chest'), ('head',(830,115),'neck'), ('jaw',(835,143),'head'),
 ('tail1',(390,200),'root'), ('tail2',(290,190),'tail1'), ('tail3',(180,185),'tail2'), ('tail4',(70,183),'tail3'),
 ('nThigh',(472,205),'root'), ('nShin',(470,298),'nThigh'), ('nMeta',(399,362),'nShin'), ('nFoot',(404,425),'nMeta'),
 ('fThigh',(589,205),'root'), ('fShin',(587,298),'fThigh'), ('fMeta',(516,362),'fShin'), ('fFoot',(521,425),'fMeta'),
 ('nArm',(691,218),'chest'), ('nHand',(722,268),'nArm'), ('fArm',(752,226),'chest'), ('fHand',(790,275),'fArm'),
]
SPINE = [('tail4',70),('tail3',180),('tail2',290),('tail1',390),('root',472),('chest',660),('neck',760),('head',830)]
K = 0.5
LOWER_JAW = [(830,140),(850,142),(880,146),(910,150),(930,150),(933,158),(915,163),(870,164),(840,161),(828,150)]
C = dict(
 thighSeed=(230,472), knee=(470,298), hock=(399,362), farHock=(576,352), legFromThighY=270, nearFootY=421,
 farLegTopY=262, bodyFarLegY=280, farKnee=(622,281), farLegFromOutline=True, farLegFromNear=(117,0), farCopyShinOnly=True, farCapR=26, footOff=16, footOffF=-14, farLegSkip=7, farKneeR=30, farFootY=421,
 thighFeatherY=182, armFeatherY=232, nHandBlend=(256,280), fHandBlend=(262,288),
 thighRegGrow=2, eraseArmCut=False, farShoulderR=17, armBall=None, farKneeSoft=26, kneeFillR=24, thighTipOpen=3, kneeTrimR=30,
 armCut=[(735,248),(752,224),(785,224),(815,250),(822,325),(735,325)], farArmFree=lambda xs,ys:(xs>785), bodyFarArm=lambda xs,ys:(ys>242),
 teethX=2000, teethY=(0,0), lowerTeeth=range(0), tongue=[(850,148),(905,152),(915,155),(905,158),(852,157)], mouthX=(835,930), mouthBlend=(143,164),
 attack='headbutt', ground=(425,425), pivot=(472,460), farLegShade=0.78,
)
