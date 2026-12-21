extends Node
## Not shipped: the new look (direction A). Screenshots to SHOTS.
var OUT := ""
var main
func _f(n: int = 4) -> void:
	for q in n:
		await get_tree().process_frame
func _shot(name: String) -> void:
	await _f(4)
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
	main.start_game(OS.get_environment("FAC") if OS.get_environment("FAC") != "" else "dinos")
	await _f(10)
	main._close_overlay()
	await _f(4)
	var g = main.g
	await _shot("a1_hand")
	var c0: String = String(g.players[0].hand[0])
	if not (g.card_of(0, c0).actions as Array).has("recruit"):
		for c in g.faction_of(0).cards:
			if (c.actions as Array).has("recruit") and not g.players[0].hand.has(String(c.id)):
				g.players[0].reserve.erase(String(c.id))
				g.players[0].reserve.append(c0)
				g.players[0].hand[0] = String(c.id)
				c0 = String(c.id)
				break
	main.preview = c0
	main.refresh()
	await _shot("a2_pick")
	main._play(c0)
	await _f(4)
	if main.overlay != null:
		main._close_overlay()
		main._start_card(c0, 0)
	await _shot("a3_play")
	# a Recruit step at the home castle
	var card: Dictionary = g.card_of(0, String(g.play.card))
	var ri: int = (card.actions as Array).find("recruit")
	print("playing ", g.play.get("card", "?"), " ", card.actions, " ri ", ri, " c0 ", c0)
	if ri >= 0:
		g.play.step = ri
		g.players[0].gold = 40
		main._on_hex(g.homes[0])
		await _shot("a4_recruit")
		main.info_unit = {"k": g.basic_of(0), "via": "basic"}
		main.refresh()
		await _shot("a4b_uinfo")
		main.info_unit = {}
		main.sel = -1
	# end the turn: the rival's bar
	var n := 0
	while g.current == 0 and n < 6:
		main._next_action(true)
		n += 1
		await _f(2)
	await get_tree().create_timer(2.5).timeout
	await _shot("a5_rival")
	print("current ", g.current)
	get_tree().quit()
