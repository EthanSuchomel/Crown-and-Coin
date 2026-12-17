# Alamosaurus v2 - run settings (2026-12-17, v3_ renders)
build: DEC 0.065, LEG_TAU 0.012, LEG_SMOOTH_ZMAX 1.0, FRONT_RIM 0.75,
       FRONT_FADE {nearHind 1.6, farHind 1.6, nearFront 1.2, farFront 1.2}, BACK_FADE {nearFront 0.95, farFront 0.95}
crease: GAMMA 1, SAT 1, VAL 1, TAN (0.50, 0.23, 0.07, 1)
anim: STRIDE 28, LIFTPX 16, NEUTRAL {}, HEAD_UP_DEG 0, JAW_SHUT_DEG 0, STOMP_TOE -0.3, STOMP_AUTO_BZ (default on)
  STOMP_SWING (frame, dx, dz[ignored: auto], pitch, near swing, near share, far swing, far share, neck, tail):
    (0, 0,0,0, 0,1, 0,1, 0,0) (6, -.15,0,10, 20,.95, 8,.97, 8,-4) (10, -.12,0,15, 28,.92, 14,.95, 10,-6)
    (13, .18,0,-2, 25,1, 24,1, -9,5) (16, .14,0,-1.5, 23,1, 22,1, -7,4) (20, .06,0,-.5, 9,.95, 8,.96, -2,1) (24, 0...)
render: VER v3_, PITCH 4, ORTHO 11.5, CAM_TARGET (4.6, 0, 2.75), TEX None
post (in dev/rig/alamo3d): UNIT=alamosaurus3d_v2 RAWPFX=v3_ RAW_W=428 RAW_H=270 STEP_M=0.56 ORTHO=11.5 OUTLINE_W=1 python3 px_post.py out/px2
