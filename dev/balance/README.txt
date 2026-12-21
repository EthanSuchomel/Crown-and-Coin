Arena balance test (2026-12-21), harness balance.js (Playwright, headless):
  node balance.js arena.html OUT.json REPS [pair indices]
  pairs: 0 Dino-Robot, 1 Dino-Mammal, 2 Dino-Myth, 3 Robot-Mammal, 4 Robot-Myth, 5 Mammal-Myth
Each battle: both default armies (DEFAULT_ARMY), the computer's orders on both sides (Medium), the game's own 1/30 s steps
(the page's draw loop stopped), every map in the map picker, both sides of the field, and on held maps each side as defender.
Damage per gold: every hit counted through a wrapper on hit() (damage to units and shield walls), divided by the gold spent on that unit.
round8/: the current arena (480 battles). round8_archer13/: Robot Archer firing every 1.3 s instead of 1 s (Robot battles only).
