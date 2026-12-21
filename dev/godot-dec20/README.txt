Godot update of 2026-12-20 (Ethan: "Can you update the godot file please?"), in four parts.

1. Card upgrades and rules (written 2026-12-20, backups in _backup_before_card_upgrades/):
   - dev/godot-nov24/p22_card_ups.py GODOT new_cards.json   the new cards' upgrades (browser NU_UPS), card upgrades on
   - dev/godot-nov24/p22_card_ups_ui.py GODOT                 the buttons (Border Claim, Early Harvest, Rally Cry, Freeze,
                                                               Relocate), Scouts
   - p23_tests.py GODOT                                       test_rules.gd: old per-card upgrade checks retired, the
                                                               browser's card-upgrades-v2 checks added (test_new_cards.gd)
   - new_cards.json                                           the upgrade texts, exported from the browser's DCARD
   Self-test: 305 passed, 0 failed. check/shots_cards.gd: screenshots of the picker and the buttons.

2. Map and castle art (written 2026-12-20, backups in _backup_before_map_art/):
   - p24_ground_castle.py GODOT   board_view.gd + terrain_bake.gd: the home grounds spread over the hexes round the
                                  home castle (baked just above the grass, cut to the land, under coast/forest/mountain/
                                  lake); grass under the home hex; the neutral castle without its grass and hex outline
   - art/gnd_spread_*.png, art/hex_castle_neutral_blend.png -> art/terrain/ (the castle's .import makes mipmaps)
   check/shots_map.gd: 2- and 3-player boards.

3. 3D units in the arena (written 2026-12-20, backups in _backup_before_3d_units/):
   - art3d.py OUT                    the 66 sheets for art/arena3d/ (rows of at most 8192 px)
   - p25_units3d.py GODOT types_browser.json ../rig/game3d/units3d.json types_godot_before.json
                                     arena_battle.gd TYPES from the browser (+ art, fsize, shadow3, stun3, blow3,
                                     shadowBox, cannon3), art_pt(), Archer arms, Griffin bite/claw, Dragon breath frames;
                                     arena_view.gd _frame3/_sprite3 (the browser's draw()), shadows, stars, tank cannon,
                                     fire-run flame, shield-wall line; test_rules.gd: new strides, every sheet present
   Self-test 306 passed. check/shots_arena.gd: three battles, poses seen per unit, screenshots.

4. New look and battle zoom (written 2026-12-20, backups in _backup_before_new_look/):
   - art_ui/*.png -> art/ui/       the painted icons (the six actions replaced; ic_gold, ic_mat, ic_magic, ic_castle new)
   - p27_look_a.py GODOT           main.gd direction A: top bar, rival pills + buttons, the hand along the bottom (lift and
                                   "Play this card"), reserve pile + Swap, the card bar (steps, notes, Undo, Next), the
                                   rival's bar, the unit's card and the game's end along the bottom; board_view.gd pills.
                                   LOOK_A_ON; a window under 900 x 540 (Godot's scaled size) keeps the cards column.
   - p28_battle_zoom.py GODOT      the Ready bar (two hexes picked out, swords), bars slide off, zoom/turn to the shared
                                   border, the arena opens as a widening strip, bars fade in, 0.7 s pause; reverse after.
                                   arena_screen.gd anim/flip/go(), wood bars; arena_view.gd ground everywhere (grass_hex),
                                   vignette, flip, shared picture cache + 3D sheets loaded ahead in the background.
   - ../arena-look/arena_grass_hard.jpg -> art/arena/grass_hex.jpg
   Self-test 306 passed. check/shots_look.gd and check/shots_battle.gd: screenshots of the look and a battle's zoom.
Rebuilt from the untouched project with all the scripts in order: identical to what was written.
