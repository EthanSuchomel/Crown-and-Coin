extends Node
## Not shipped: the Ready bar and the zoom into a battle and back. Screenshots to SHOTS.
var OUT := ""
var main
var t0 := 0
func _f(n: int = 1) -> void:
	for q in n:
		await get_tree().process_frame
func _shot(name: String) -> void:
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png(OUT + name + ".png")
	print("shot ", name, " at ", Time.get_ticks_msec() - t0, " ms")
func _wait(s: float) -> void:
	await get_tree().create_timer(s).timeout
func _find_screen(n: Node):
	for c in n.get_children():
		if c.get_script() != null and String(c.get_script().resource_path).ends_with("arena_screen.gd"):
			return c
		var r = _find_screen(c)
		if r != null:
			return r
	return null
func _find_button(n: Node, txt: String):
	for c in n.get_children():
		if c is Button and String(c.text).contains(txt):
			return c
		var r = _find_button(c, txt)
		if r != null:
			return r
	return null
func _ready() -> void:
	OUT = OS.get_environment("SHOTS")
	main = load("res://scenes/main.tscn").instantiate()
	add_child(main)
	await _f(3)
	main.pref_np = 2
	main.pref_opps = ["robots"]
	main.start_game("dinos")
	await _f(10)
	main._close_overlay()
	var g = main.g
	var home: int = g.homes[0]
	var foe: int = -1
	var dirs: Array = []
	for j in HexGrid.neighbors(home):
		if g.tiles[j].terrain == "plain" and not g.tiles[j].castle:
			dirs.append(j)
	foe = int(dirs[int(OS.get_environment("DIR")) % dirs.size()]) if OS.get_environment("DIR") != "" else int(dirs[0])
	g.tiles[foe].owner = 1
	g.add_units(foe, "brawler", 5, false)
	g.add_units(foe, "rarch", 3, false)
	g.add_units(home, "mega", 4, true)
	for c in g.faction_of(0).cards:
		var i: int = (c.actions as Array).find("move")
		if i >= 0:
			g.play = {"card": String(c.id), "step": i, "moves": 0, "free_bk": false, "al_bought": 0, "al_free": 0}
			break
	main.refresh()
	await _f(6)
	t0 = Time.get_ticks_msec()
	main._go_move(home, foe, {"mega": 4, "galli": 2})
	await _wait(0.6)
	await _shot("b1_ready")
	main.ready_pressed.emit()
	await _wait(0.2)
	await _shot("b2_slide")
	await _wait(0.6)
	await _shot("b3_zoom")
	await _wait(0.8)
	await _shot("b4_zoomed")
	await _wait(0.5)
	await _shot("b5_band")
	await _wait(1.0)
	await _shot("b6_arena")
	var screen = _find_screen(main)
	print("screen ", screen != null, " flip ", screen.flip if screen else null)
	if screen != null:
		screen.speed = 4.0
		var n := 0
		while not screen.ended and n < 3000:
			await _f()
			n += 1
		await _wait(0.3)
		await _shot("b7_end")
		var b = _find_button(screen, "")
		var cont = null
		for txt in ["Continue", "Back", "OK", "Done"]:
			cont = _find_button(screen, txt)
			if cont != null:
				break
		print("continue button ", cont.text if cont else "none")
		if cont != null:
			cont.pressed.emit()
	await _wait(0.5)
	await _shot("b8_closing")
	await _wait(0.8)
	await _shot("b9_zoomout")
	await _wait(1.5)
	await _shot("b10_back")
	print("owner of foe hex ", g.tiles[foe].owner, " busy ", main.busy)
	get_tree().quit()
