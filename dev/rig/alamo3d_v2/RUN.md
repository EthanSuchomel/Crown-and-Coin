# Alamosaurus v2 - run settings (2026-12-17 10:10, v5_ renders, test page 1797531020-182f)
build: DEC 0.065, LEG_TAU 0.012, LEG_SMOOTH_ZMAX 1.0, SMOOTH 4, FRONT_RIM 0.75,
       FRONT_FADE {nearHind 1.6, farHind 1.6, nearFront 1.2, farFront 1.2}, BACK_FADE {nearFront 1.4, farFront 1.4}
crease: GAMMA 1, SAT 1, VAL 1, TAN (0.50, 0.23, 0.07, 1), DARK 0.3, FEET_Z 0.45
  (DARK 0.3: the shaded armpit paint is lifted to skin tan, so the gap behind the lifted arm reads as skin)
anim: STRIDE 28, LIFTPX 16, NEUTRAL {}, HEAD_UP_DEG 0, JAW_SHUT_DEG 0, STOMP_TOE -0.3, STOMP_AUTO_BZ on,
      NECK_COUNTER 1.0, WALK_NECK_DEG 0.35, WALK_HEAD_DEG 0.4   (walk head bob 7 px -> 2 px)
  STOMP_SWING (frame, dx, dz[auto], pitch, near swing, near share, far swing, far share, neck, tail):
    (0, 0,0,0, 0,1, 0,1, 0,0) (6, -.15,0,10, 6,.86, 4,.88, 8,-4) (10, -.12,0,15, 10,.74, 8,.78, 10,-6)
    (13, .15,0,-2, 15,1, 14,1, -9,5) (16, .12,0,-1.5, 14,1, 13,1, -7,4) (20, .05,0,-.5, 6,.95, 5,.96, -2,1) (24, 0...)
  the foot lifts by folding at the elbow while the body rears (small shoulder swing), so the belly skin isn't pulled
render: VER v5_, PITCH 4, ORTHO 11.5, CAM_TARGET (4.6, 0, 2.75), TEX None
post (in dev/rig/alamo3d): UNIT=alamosaurus3d_v2 RAWPFX=v5_ RAW_W=428 RAW_H=270 STEP_M=0.56 ORTHO=11.5 OUTLINE_W=1 python3 px_post.py out/px2
