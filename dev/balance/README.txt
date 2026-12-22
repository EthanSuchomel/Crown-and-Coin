Arena balance test (2026-12-21), harness balance.js (Playwright, headless):
  node balance.js arena.html OUT.json REPS [pair indices]
  pairs: 0 Dino-Robot, 1 Dino-Mammal, 2 Dino-Myth, 3 Robot-Mammal, 4 Robot-Myth, 5 Mammal-Myth
Each battle: both default armies (DEFAULT_ARMY), the computer's orders on both sides (Medium), the game's own 1/30 s steps
(the page's draw loop stopped), every map in the map picker, both sides of the field, and on held maps each side as defender.
Damage per gold: every hit counted through a wrapper on hit() (damage to units and shield walls), divided by the gold spent on that unit.
round8/: the current arena (480 battles). round8_archer13/: Robot Archer firing every 1.3 s instead of 1 s (Robot battles only).

Changes and results on 2026-12-21 (Ethan's numbers):
  round9/          Dilophosaurus 3 damage, Robot Archer 1 per laser, Robot Longbow 28 gold: Dinosaurs 65%, Mythical 65%, Robots 42%, Mammals 28%
  round9_pala100/  + Palaeoloxodon 100 health: Mammals 36% (vs Dinos 38, Robots 20, Mythical 50)
  round9_bat8/     + Bat 8 health: Mammals 40% (vs Dinos 44, Robots 31, Mythical 46)
  round9_rhino30/  + Rhino 30 health: Mammals 38% (vs Dinos 35, Robots 30, Mythical 50) - within the run-to-run swing of round9_bat8
  diag_mammals/    diag.js: Mammals vs Dinosaurs and Robots with who-hurts-whom per battle (2026-12-21, after Rhino 30)
  round9_gbat35/   + Desmodus 35 health: Mammals 52% (vs Dinos 49, Robots 45, Mythical 62)
  round10/         full round with all of the above (480 battles)
  diag_robots_mythical/  ME=Robots FOES=Mythical diag2.js: Robots win 15%; the 2 Mages kill ~17 Archers and ~7 Drones a battle and lose 8% of their health
  mage_chain/      Mage lightning 10/15/20/20 enemies by level 0-3 (balance_mlv.js, MLV=level, Mythical pairs 2,4,5): Mythical overall old->new L0 4->4%, L1 35->30%, L2 64% (unchanged, still 20)
