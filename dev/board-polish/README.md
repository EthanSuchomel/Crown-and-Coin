# Board polish (2026-12-20)
- **Softer shore** (in index.html, `coastArt`): the sand now reaches a ragged, uneven way into the land's edge hexes
  (up to about 7 board units, by two noise layers) and fades into the grass through a band of dry, sandy grass, instead
  of stopping in a straight line at each hex's edge. Castle hexes keep their whole picture (`prot` mask). Edited by hand.
- **Battle zoom** (`patch_battle_zoom.py`): before a battle the board eases in on the two hexes (0.95 s), outlines them
  (attacker gold, defender red) and darkens round them; the arena then fades in over them (scaling down from 118%,
  unblurring); when it closes it fades out and the board eases back out (0.7 s).
