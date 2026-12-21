Godot update of 2026-12-20 (Ethan: "Can you update the godot file please?"), in four parts.

1. Card upgrades and rules (written 2026-12-20, backups in _backup_before_card_upgrades/):
   - dev/godot-nov24/p22_card_ups.py GODOT new_cards.json   the new cards' upgrades (browser NU_UPS), card upgrades on
   - dev/godot-nov24/p22_card_ups_ui.py GODOT                 the buttons (Border Claim, Early Harvest, Rally Cry, Freeze,
                                                               Relocate), Scouts
   - p23_tests.py GODOT                                       test_rules.gd: old per-card upgrade checks retired, the
                                                               browser's card-upgrades-v2 checks added (test_new_cards.gd)
   - new_cards.json                                           the upgrade texts, exported from the browser's DCARD
   Self-test: 305 passed, 0 failed. check/shots_cards.gd: screenshots of the picker and the buttons.
