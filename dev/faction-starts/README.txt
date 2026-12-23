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

patch_maxpower.py (Ethan, 2026-12-21 night), applied after patch_starts2.py, on index.html and arena.html (then
dev/arena-preload/embed.py re-embeds the arena):
  The Robots' Max Power: unlock once at the home castle for 20 gold (MP_UNLOCK) in a Build, Advancements or Fortify;
  then in a Fortify, 10 gold (MP_COST) gives one army +5 health (MP_HP) and +2 damage (MP_DMG) per unit until its next
  battle (attack or defence). That battle spends it and the army rests (t.rest: can't move) on its next turn. One army
  at a time; p.mp={hex,n}: n units carry it (a split leaves it with the units that stay; the whole army moving takes it;
  units joining share the bonus out). Board battles: +2 to aPlus/dPlus and per-unit-type health divisors (hpDiv);
  the arena: mods.plus and the new mods.hpAdd (arena MOD_ADD). Bolt and gold edge on the army's count on the map.
  The computer unlocks it from round 3 with 30 gold and powers the army whose attack it helps most.
  check_mp.js: 19 checks pass. mp_use.js: in 60 Medium games the computer unlocked it in about 50 (round 7-8 on
  average) and used it ~35 times, but only ~10 powered battles happened (the computer attacks little).
  On the board, 20 Brawlers + 10 Robot Archers vs 12 Gorillas + 4 Porcupines: 3% without it, 100% with it.
  v3_maxpower_medium (600 games): Dinos 62%  Mammals 53%  Mythical 38%  Robots 25%

patch_round3.py (Ethan, 2026-12-21 night), after patch_maxpower.py:
  Dragons: a move or regroup can take them to any hex you hold, and onto a mountain next to them (no Climb);
  dragonTargets/moveFilter: such targets are Dragons-only. Robots' factory fortress: +4 materials (ROBO_FORT_EXTRA) and
  3 Robot Knights (ROBO_FORT_KNIGHTS). Materials: no per-turn buying; Harvest gives 1 material for every 4 gold it
  brings (HARV_MAT); in a Fortify you can buy any number at 2 gold (matShop/matCap); the computer stocks up in a Fortify.
  check_r3.js: 14 checks pass (check.js and checks.js updated for the new materials rule).
  v4_round3_medium (600 games): Dinos 58%  Robots 45%  Mammals 39%  Mythical 34%; first seat won 321 to 210
  test_r3_nofort (480, all but the fortress change): Dinos 58  Mammals 44  Mythical 41  Robots 32
  test_r3_oldmat (480, all but the materials change): Dinos 60  Robots 45  Mammals 44  Mythical 29; first seat 221 to 205

Materials spent (mat_stats.js on a test copy that records spendMat; 360 Medium games, after round 3), per game:
  Robots 70 (3.2 a round): factory upgrades 40%, barracks upgrades 32%, trebuchets 28%; bought 23, Harvest 29, 8 left
  Mammals 67 (3.0 a round): barracks, forts and Watering Holes 44%, trebuchets 33%, barracks upgrades 24%; bought 12, Harvest 32, 3 left
  Dinosaurs 55 (2.4 a round): barracks upgrades 61%, nesting grounds 38%; bought 18, Harvest 28, 20 left
patch_second12.py (Ethan, 2026-12-21): second player 12 gold (was 8), the Mythical 5 magic (was 3); 3 players unchanged.
  First seat's share of decided games: 8 gold 60%, 12 gold 50%, 16 gold 50%, 20 gold 52% (seat.py; test_second_gold_*).
  At 12 (480 games): Dinos 50%  Robots 46%  Mammals 43%  Mythical 37%

patch_mammal_forage.py (Ethan, 2026-12-21 night), after patch_second12.py:
  The Mammals build no trebuchets (canTrebAt, readyTrebs; captured ones are wrecked; texts). Foraging Grounds (Claude's
  placeholder name): in Advancements at the home castle, 15 gold once (FORAGE_COST); then 1 material at the start of
  every turn for every 3 hexes held (FORAGE_PER). The computer opens it in Advancements with 19+ gold.
  check_forage.js: 12 checks pass.
  v5 (600 Medium games): Dinos 55%  Robots 46%  Mammals 39%  Mythical 38%; first seat 270 to 266.
  Materials (300 games): the Mammals opened it in 94% of games and got ~63 materials a game from it; they spent 66 (as
  before), bought only 6, and ended with ~50 unspent: the computer's building plans, not materials, now limit them.

patch_desmodus_gorilla.py (Ethan, 2026-12-21 night), on index.html and arena.html (then embed.py):
  Desmodus dives at the enemy's shooters first (arena preferRanged; board w.dive sorts shooters first) and heals 5 for
  every unit it kills, up to full health (arena drain in hit(); board out.heal). Gorilla 3 gold (was 4), arena and board.
  check_desmodus.js (arena): goes for Robot Archers first; heals 15->20, 31->35.
  Board, 600 Medium games: Dinos 58%  Mammals 44%  Robots 44%  Mythical 32% (first seat 288 to 249).
  Arena (dev/balance/diag_mammals2/arena_diag_after.json, 144 battles): Mammals 63% (was 50%): vs Dinosaurs 48% (42),
  vs Robots 44% (48), vs Mythical 98% (60): the Desmodus' damage now goes to Dragons 42% and Mages 39%.

patch_desmodus_targets.py (Ethan, 2026-12-22): the Desmodus goes for shooters, Dragons and Griffins first, not the Mages
  (arena prio; board dive order). check_desmodus.js: 3 checks pass (Robot Archers first; heals; vs Mythical: Griffin
  and Dragon, never the Mage).
  Arena (144): Mammals 44%: vs Dinosaurs 46%, vs Robots 48%, vs Mythical 38% (98% with the Mage dive, 60% before any
  dive); vs Mythical its damage goes to Dragons 81%, Griffins 12%, Mages 2%.
  Board (600 Medium): Dinos 54%  Robots 47%  Mammals 44%  Mythical 34%; first seat 288 to 249.

patch_desmodus_griffin.py (Ethan, 2026-12-22): Griffins before Dragons and shooters; still not the Mages.
  Arena (144): Mammals 47%: vs Dinosaurs 40%, Robots 48%, Mythical 52% (38% with Dragons first).
  Board (420 Medium): Dinos 56%  Mammals 50%  Robots 39%  Mythical 36%.
