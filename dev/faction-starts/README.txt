Faction starts, earning and bonus wins (Ethan, 2026-12-21)

patch_starts.py  applied to index.html (from commit 1a13b44)
  Starts: Dinosaurs Megaraptor + 2 Pachycephalosaurus, home castle hatches 2 Pachycephalosaurus a turn from their 2nd turn;
          Robots Drone + 2 Brawlers + a factory (market) on the free hex beside home farthest from the enemy;
          Mammals 3 Gorillas + Porcupine + every plain hex round the home castle; Mythical Mage + 2 Minotaurs + 3 Minions.
  No markets for Dinosaurs and Mammals (captured ones pay nothing; home castle still sells 3 materials a turn).
  Dinosaur hunt: HUNT {win:5, kill:1} (Claude's placeholder amounts, Ethan to set). Mammals: LAND_GOLD 1 gold a hex.
  Bonus wins (GOAL): Dinosaurs 12 battles won (attack or defence), Robots 5 full factories (market+barracks+fortress),
  Mammals 60% of the plain hexes (mountains/lakes not counted), Mythical 8 Dragons. Checked after every move and at
  the end of every turn; the first to reach it wins (endGame why 'goal'). Counter in the top bar and the rivals' line.
check.js   27 checks of the above (all pass)
shots.js   screenshots of each start
games.js   computer-vs-computer games: node games.js page.html GAMES LEVEL OUT.json [HUNT json] [pairs] [rounds]
sum.py / sum2.py  summaries of a games.js result

results/ (50 games per ordered pair = 600 games, Medium, 40-round limit, unless noted)
  old_medium     before this change            Dinos 56%  Mammals 55%  Robots 33%  Mythical 31%
  new_medium     this change                   Dinos 67%  Mammals 66%  Mythical 32% Robots 20%  (17% of games end by a bonus win)
  new_hard       this change, Hard, 20/pair    Dinos 72%  Mammals 66%  Mythical 25% Robots 19%
  test_nohunt    no hunt gold                  Dinos 72%  Mammals 64%  Mythical 37% Robots 14%
  test_nohatch   no free Pachycephalosaurus    Mammals 80% Dinos 48% Mythical 34% Robots 23%
  test_hatch1    1 free Pachycephalosaurus     Mammals 74% Dinos 60% Mythical 27% Robots 22%
  test_landhalf  Mammals 1 gold per 2 hexes    Dinos 78%  Mammals 48% Mythical 38% Robots 21% (550 games)
  test_roboold   Robots' old start             Dinos 73%  Mammals 64% Mythical 34% Robots 16%
  test_robo3     Robot markets pay 3 gold      Dinos 71%  Mammals 63% Mythical 27% Robots 25%
  test_both      hatch 1 + Robot markets 3     Mammals 67% Dinos 56% Robots 32% Mythical 31%

patch_starts2.py (Ethan, 2026-12-21 evening), applied after patch_starts.py:
  Mammals back to 1 gold for every 2 hexes; Dinosaurs' home castle hatches 1 Pachycephalosaurus on each of rounds 1-5
  (once a round); the Robots' starting factory has its barracks (roboLv 2, home castle learns barracks units);
  the Mythical start with a Life Tree on the free hex beside the Floating Castle farthest from the enemy (open land first).
  check.js: 31 checks pass.
  v2_medium (600 games)   Dinos 65%  Mammals 50%  Mythical 45%  Robots 20%   (17% end by a bonus win)
  v2_hard (240 games)     Dinos 65%  Mammals 60%  Mythical 28%  Robots 22%
