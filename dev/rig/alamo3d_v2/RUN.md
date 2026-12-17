# Alamosaurus v2 - run settings (2026-12-17 10:20, v7_ renders, test page 1797531628-0502)
build: DEC 0.065, LEG_TAU 0.012, LEG_SMOOTH_ZMAX 99 (every point owned outright by a leg keeps its weights through
       smoothing), SMOOTH 4, FRONT_RIM 0.75, FRONT_FADE {nearHind 1.6, farHind 1.6, nearFront 1.2, farFront 1.2},
       BACK_FADE {nearFront 1.25, farFront 1.25}
crease: GAMMA 1, SAT 1, VAL 1, TAN (0.50, 0.23, 0.07, 1), DARK 0.3, FEET_Z 0.45
anim: STRIDE 28, LIFTPX 10, NEUTRAL {}, HEAD_UP_DEG 0, JAW_SHUT_DEG 0, WALK_HEIGHT 'max' (no planted leg folds),
      NECK_COUNTER 1.0, WALK_NECK_DEG 0.35, WALK_HEAD_DEG 0.4,
      STOMP_TOE -0.15, STOMP_SIDE 1 (one elbow direction all through the stomp), STOMP_AUTO_BZ on,
      landing: a foot that would go into the ground lands with the leg straight (swung forward) instead of squashed
  STOMP_SWING (frame, dx, dz[auto], pitch, near swing, near share, far swing, far share, neck, tail):
    (0, 0,0,0, 0,1, 0,1, 0,0) (6, -.15,0,10, 6,.9, 4,.92, 8,-4) (10, -.12,0,15, 10,.82, 8,.85, 10,-6)
    (13, .15,0,-2, 15,1, 14,1, -9,5) (16, .12,0,-1.5, 14,1, 13,1, -7,4) (20, .05,0,-.5, 6,.97, 5,.98, -2,1) (24, 0...)
  measured joint bends: planted legs stay at their rest angle (~10 deg hind, ~3-10 front) in walk and stomp;
  swing legs bend 40-45 deg; the lifted front leg folds up to 73 deg at the top of the stomp; straight on landing
render: VER v7_, PCT 90 (857x540 = 2x the game frame), TEXINTERP 'Cubic', FILTER 1.5, PITCH 4, ORTHO 11.5, CAM_TARGET (4.6, 0, 2.75), TEX None
post (in dev/rig/alamo3d): AA=1 UNIT=alamosaurus3d_v2 RAWPFX=v7_ RAW_W=857 RAW_H=540 OUT_W=428 OUT_H=270 STEP_M=0.56 ORTHO=11.5 OUTLINE_W=1 SHARP=1.0 python3 px_post.py out/px2
  (AA: outline drawn on the 2x render, then everything scaled down smoothly -> anti-aliased edges; SHARP: unsharp mask inside the body for crisper scale lines)
