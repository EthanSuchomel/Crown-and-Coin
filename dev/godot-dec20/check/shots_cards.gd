extends Node
## Not shipped: the new card upgrades on screen (the upgrade picker, Border Claim / Early Harvest, Scouts, Rally Cry,
## Freeze). Screenshots to SHOTS. Run: SHOTS=/tmp/x/ xvfb-run -s "-screen 0 1280x800x24" godot --path . --rendering-driver opengl3 res://check_cards.tscn
var OUT := ""
var main
func _f(n: int = 4) -> void:
	for q in n:
		await get_tree().process_frame
func _shot(name: String) -> void:
	await _f(3)
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png(OUT + name + ".png")
	print("shot ", name)
func _ready() -> void:
	OUT = OS.get_environment("SHOTS")
	main = load("res://scenes/main.tscn").instantiate()
	add_child(main)
	await _f()
	main.pref_np = 2
	main.pref_opps = ["robots"]
	main.start_game("dinos")
	await _f(8)
	var g = main.g
	g.players[0].gold = 60
	# Pack Call (card 2): Advancements at level 2, one favor in hand: playing it earns the 3rd level
	var c2: String = String(g.faction_of(0).cards[1].id)
	var c4: String = String(g.faction_of(0).cards[3].id)
	g.players[0].hand = [c2, c4, String(g.faction_of(0).cards[0].id)]
	g.players[0].up[c2] = [0, 2, 0]
	g.players[0].favor[c2] = 1
	main.refresh()
	await _shot("c0_hand")
	main._play(c2)
	await _shot("c1_upgrade_picker")
	main._close_overlay()
	main._start_card(c2, 1)
	await _f(4)
	await _shot("c2_build_step")
	main._next_action(true)
	await _f(4)
	print("action now ", g.cur_action(), " lvl ", g.lvl_of(0, c2, 1))
	await _shot("c3_advance_buttons")
	main.nu_mode = {"m": "claim"}
	main.refresh()
	await _shot("c4_claim_rings")
	var cl: Array = g.nu_claimable(0)
	if not cl.is_empty():
		main._on_hex(int(cl[0]))
		await _shot("c5_claimed")
	# Call of the Wild / The Hunt (card 4) with its Advancements at 3: Scouts, Rally Cry, Freeze
	g.players[0].up[c4] = [0, 0, 3]
	var fh: int = g.homes[1]
	g.play = {"card": c4, "step": 2, "moves": 0, "free_bk": false, "al_bought": 0, "al_free": 0}
	main.sel = fh
	main.refresh()
	await _shot("c6_card4_advance_scouts")
	main.sel = g.homes[0]
	main.refresh()
	await _shot("c7_rally_here")
	g.players[0].up[c4] = [0, 0, 0]
	main.sel = fh
	main.refresh()
	await _shot("c8_no_scouts")
	get_tree().quit()
