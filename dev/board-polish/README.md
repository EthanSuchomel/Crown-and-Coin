# Board polish (2026-12-20)
- **Softer shore** (in index.html, `coastArt`): the sand now reaches a ragged, uneven way into the land's edge hexes
  (up to about 7 board units, by two noise layers) and fades into the grass through a band of dry, sandy grass, instead
  of stopping in a straight line at each hex's edge. Castle hexes keep their whole picture (`prot` mask). Edited by hand.
- **Battle zoom** (`patch_battle_zoom.py`): before a battle the board eases in on the two hexes (0.95 s), outlines them
  (attacker gold, defender red) and darkens round them; the arena then fades in over them (scaling down from 118%,
  unblurring); when it closes it fades out and the board eases back out (0.7 s).
- **The hex opens into the arena** (`patch_battle_portal.py`, then tuned by hand in index.html): the arena is set up
  behind the board while the board eases in on the two hexes (2 s); without stopping it dives on into the defending hex
  (1.9 s) until the hex fills the screen, and the arena grows with it inside the hex's outline, fading in, so the hex's
  ground becomes the battlefield; as the dive slows the hex-shaped window opens to the whole screen (1.05 s). The two
  zooms are timed as one move (WAR_EASE1 ends still moving, WAR_EASE2 starts at that speed). Back to the map: the
  battlefield closes to the hex, shrinks back into its place as the board eases out, and fades (WAR_T.close/out).
  The board's zooms slide and scale the drawn map (animVB) rather than redrawing it each frame.
