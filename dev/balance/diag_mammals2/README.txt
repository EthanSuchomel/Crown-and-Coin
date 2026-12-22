Which Mammal units don't pull their weight (Ethan asked, 2026-12-21 night; repo commit bd99f95)
diag3.js      arena: Mammals' default army vs Dinosaurs, Robots, Mythical, 5 maps, both sides, 3 reps: 144 battles
              (ME=Mammals FOES=Dinosaurs,Robots,Mythical node diag3.js arena.html OUT.json 3)
board_swap.js Crown & Coin computer games (Medium, 15 per seat per foe): 581 real board battles with the Mammals; each
              Mammal type swapped for the same gold of each other Mammal type (fightBattle avg; margin = own health share
              left minus the foe's).
Arena: Mammals 42% vs Dinosaurs, 48% vs Robots, 60% vs Mythical; mountain and castle maps 17-33%.
  damage per gold (vs Dinos / Robots / Mythical): Porcupine 3.7/2.5/3.3, Rhino 3.0/3.4/2.5, Gorilla 2.8/1.9/1.8,
  Palaeoloxodon 2.7/1.6/1.6, Bat 1.5/2.2/3.4, Desmodus 0.8/0.6/1.7. Bats die in 92-100% of battles, Desmodus 72-84%.
Board: the computer fields mostly Gorillas (2234) and Bats (1391). Swapping Gorillas' gold for Bats +59, Desmodus +42,
  Palaeoloxodon +24, Rhino +14 (Porcupine -8): Gorillas are the worst value there; Bats (1 gold on the board) the best.
Note: the board's prices differ from the arena's: Bat 1 gold (arena 2), Palaeoloxodon 40 (arena 50).
