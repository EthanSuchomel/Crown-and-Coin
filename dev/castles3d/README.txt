Castles on the map from Ethan's 3D models (2026-12-20)
Ethan: "Can you use these 3d models of the castles for the map to make them more professional please"
Models (Hi3D .glb, ~115 MB each, attached in chat; not in the repo):
  Hi3D_Untitled_allparts_20261220_221941.glb  Dinosaurs (volcano nest)
  Hi3D_Untitled_allparts_20261220_221919.glb  Robots (war factory)
  Hi3D_Untitled_allparts_20261220_221856.glb  Mammals (waterfall mesa)
  Hi3D_Untitled_allparts_20261220_221918.glb  Mythical (floating castle)
  Hi3D_Untitled_allparts_20261220_221951.glb  neutral stone castle
Every model faces the viewer at yaw 0 (its gate on +z).

Steps
  python3 load_glb.py MODEL.glb src/NAME          raw arrays + base-colour texture (8192 px)
  gcc -O3 -march=native -ffast-math -o render render.c -lm
  castle.py src/NAME out/board_F.png 400 28 0.5 -60 55 .76 .48     board picture: 28-degree view (was 45 at first; Ethan asked for more head on), light from the front-left
                                                                    (az -60, el 55), shadows, soft ground shadow (0 for the Mythical)
  castle.py src/NAME out/icon_F.png 240 28 0 -60 55 .76 .48        icon for panels (no ground shadow)
  castle.py src/neutral out/tile_neutral.png 480 28 .45 -60 55 .78 .48 ; hexfit.py src/neutral out/tile_neutral.png out/tile_neutral.json
                                                                    the neutral hex: its footprint fitted into a pointy-top hex
  python3 patch_castles3d.py index.html           WebP (sharpened a touch, colour +8%) into ART / MAMMAL_ART / MYTH_ART / CTN_SOFT
In the game: home castles are drawn 24 board units wide (the Floating Castle 21), the middle of the footprint 0.5 above the
hex's middle (CASTLE_MW, CASTLE_MYTH, CASTLE_DY, castleW/castleH/castlePos). The neutral hex picture puts its walls on a
hex 17.6 from middle to corner (CTN_W/H/X/Y); at 28 degrees the walls no longer trace the hex's sides, the castle sits in the hex's middle. Panels and icons use the smaller clean pictures (ART.castle_F.uri).

2026-12-21: neutral castle's blurry patches fixed (Ethan: "For the neutral castles there is some blurry areas on it")
  The model's texture is smeared on the inner faces of the curtain walls, the keep's right side and bits of the courtyard.
  render.c now fills smeared texture with stone detail: detail map = local high-pass of the texture (src/<model>/detail.u8,
  4096 px; made in castle.py's folder by the snippet in README below), and where it is low the colour is multiplied by
  chunky running-bond bricks on walls (wall direction snapped to 15 degrees) or cobbles on the ground (Voronoi), in world space.
  The keep's doorway is left as modelled: NOFIX=-0.052,0.008,-0.16,-0.048,0.12,0.21 (x0,x1,y0,y1,z0,z1).
  detail map: g=gray(resize(tex,4096)); D=GaussianBlur(|g-GaussianBlur(g,2)|,10); uint8(clip(D*32,0,255))
  Only the neutral castle has a detail map; the home castles are unchanged.
