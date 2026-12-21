"""Godot test_rules.gd for the new cards (2026-12-20). Since the new cards (2026-11-24) the decks changed, so the old
self-test checks that set up a card by its id and step, and those of the old per-card upgrades (retired with the new
cards' upgrades), failed. This retires the old upgrade checks and adds the browser's card-upgrades-v2 checks.
Usage: python3 p23_tests.py GODOT_FOLDER"""
import sys, re
R = sys.argv[1].rstrip('/') + '/'
F = R + 'scripts/rules/test_rules.gd'
t = open(F, encoding='utf8').read()


def rep(a, b, n=1):
    global t
    assert t.count(a) == n, (t.count(a), a[:120])
    t = t.replace(a, b)


def cut_func(name, new_body):
    """Replace a whole top-level function (up to the next top-level func or ## comment block)."""
    global t
    i = t.index('\nfunc %s(' % name)
    j = t.find('\nfunc ', i + 5)
    if j < 0:
        j = len(t.rstrip('\n'))
    k = t.rfind('\n\n\n', i, j)   # keep the blank lines and any ## comment before the next func
    j = k if k > i else j
    t = t[:i] + '\n' + new_body.rstrip('\n') + t[j:]


# a helper: put a card on the table whose actions include `a`
rep('''func _first_open_neighbor(g: GameState, i: int) -> int:''', '''## Sets the play to the first card in the faction's deck that has action `a` (decks change; tests shouldn't care which card).
func _pa(g: GameState, a: String, pid: int = 0) -> void:
	for c in g.faction_of(pid).cards:
		var i: int = (c.actions as Array).find(a)
		if i >= 0:
			g.play = {"card": String(c.id), "step": i, "moves": 0, "free_bk": false, "al_bought": 0, "al_free": 0}
			return


func _first_open_neighbor(g: GameState, i: int) -> int:''')

# _test_turns: recruit with whichever card recruits
rep('''	h.play = {"card": "hunt", "step": 1, "moves": 0, "free_bk": false, "al_bought": 0, "al_free": 0}
	check("recruit 3 Pachycephalosaurus at home"''', '''	_pa(h, "recruit")
	check("recruit 3 Pachycephalosaurus at home"''')
# _test_dinos: a Build for the barracks
rep('''	g.play = {"card": "nest", "step": 1, "moves": 0, "free_bk": false, "al_bought": 0, "al_free": 0}
	g.players[0].mat = 5
	check("Dinosaurs can't build a fort"''', '''	_pa(g, "build")
	g.players[0].mat = 5
	check("Dinosaurs can't build a fort"''')
rep('''	g.play = {"card": "hunt", "step": 2, "moves": 0, "free_bk": false, "al_bought": 0, "al_free": 0}   # Advancements''',
    '''	_pa(g, "advance")''')
# the Mythical upgrade their cards too now
rep('''	check("mythical: cards don't upgrade", not g.upgrade_due(0, "march"))''',
    '''	check("mythical: cards upgrade too (the new cards)", g.card_ups(0) and g.dcard("march", "move").size() == 3)''')

# Fortify: Siege Protocol now opens with its Fortify; the Robots' Dual Core went with the old cards
rep('''	check("fortify: play Siege Protocol", f.play_card("sprot"))
	f.next_step()   # Advancements
	f.next_step()   # Fortify
''', '''	check("fortify: play Siege Protocol (Fortify first)", f.play_card("sprot"))
''')
rep('''	check("fortify: the Robots pick 2 with Dual Core, 1 without", f.fx_picks_at(0, 1) == 2 and f.fx_picks_at(0, 3) == 2 and f.fx_picks_at(0, 0) == 1)''',
    '''	check("fortify: the Robots get 1 pick too (Dual Core went with the old cards)", f.fx_picks_at(0, 1) == 1 and f.fx_picks_at(0, 3) == 1)''')
rep('''	check("fortify: the computer regroups and picks", acts.size() == 4 and acts[2] == "fortify" and ["build", "advance", "recruit"].has(acts[3]) and c.play.get("fx", {}).is_empty(), str(acts))''',
    '''	var fi: int = acts.find("fortify")
	check("fortify: the computer regroups and picks", acts.size() == 4 and fi >= 0 and fi < 3 and ["build", "advance", "recruit"].has(acts[fi + 1]) and c.play.get("fx", {}).is_empty(), str(acts))''')

rep('''	check("fortify: last pick ends the turn", f.last_step_now())''',
    '''	check("fortify: after the last pick the card goes on (Siege Protocol opens with Fortify now)", not f.last_step_now())
	f.next_step()
	check("fortify: then the card's next action", ["harvest", "advance"].has(f.card_action()), f.card_action())''')
# the old Dinosaur card upgrades -> the new cards' upgrades (every faction)
rep('"_test_dino_cards", ', '"_test_new_cards", ')
cut_func('_test_dino_cards', open(__file__.replace('p23_tests.py', 'test_new_cards.gd'), encoding='utf8').read())

# the Robots: keep the factory rules and the computer game; the old card upgrades are gone
rep('''	check("robots: Mobilize is Advancements, Recruit, Move; Construct is Construction", g.card_of(0, "mobil").actions == ["advance", "recruit", "move"] and String(g.card_of(0, "cons").name) == "Construction")''',
    '''	check("robots: the new deck (Mobilize is Move, Build, Advancements; Construction)", g.card_of(0, "mobil").actions == ["move", "build", "advance"] and String(g.card_of(0, "cons").name) == "Construction")''')
i = t.index('	# prices: Quick Barracks, Quick Fortress, Home Grid; Overclock')
j = t.index('	# the computer plays a whole Robot game for a while without stopping')
t = t[:i] + '''	# captures: whatever stood there becomes one factory
	var foe: int = -1
	for j in HexGrid.neighbors(m):
		if g.tiles[j].terrain == "plain" and int(g.tiles[j].owner) < 0 and not g.tiles[j].castle:
			foe = j
			break
	var tc: Dictionary = g.tiles[foe]
	tc.owner = 1
	tc.market = 2
	tc.barracks = 1
	tc.bk = 1
	g.add_units(m, "brawler", 2, true)
	g.execute_move(m, foe, {"brawler": 1}, 0)
	check("robots: captured buildings become one factory", int(tc.owner) == 0 and int(tc.market) == 1 and int(tc.barracks) == 1 and int(tc.fort) == 0 and int(tc.cap_by) == 0)
''' + t[j:]

# the Mammals: the old card upgrades are gone; keep the pictures and the Watering Hole
cut_func('_test_mammal_cards', '''func _test_mammal_cards() -> void:
	var g := _mm_game()
	for c in GameData.factions.mammals.cards:
		check("mammal cards: %s has a picture" % c.id, ResourceLoader.exists(String(GameData.factions.mammals.card_art.get(c.id, ""))))
	var sp: int = _mm_spot(g)
	g.tiles[sp].owner = 0
	_pa(g, "build")
	g.players[0].mat = 20
	g.players[0].gold = 50
	check("mammal cards: a Watering Hole goes up in any Build", g.build(sp, "wh"))
''')
open(F, 'w', encoding='utf8').write(t)
print('tests ok')
