extends Node
## Not shipped: boards with every faction's home castle and the neutral castles, for the spreading home grounds and
## the blended neutral castle. Screenshots to SHOTS, with the home and castle hex positions printed.
var OUT := ""
func _f(n: int = 4) -> void:
	for q in n:
		await get_tree().process_frame
func _shot(name: String) -> void:
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png(OUT + name + ".png")
	print("shot ", name)
func _ready() -> void:
	OUT = OS.get_environment("SHOTS")
	var main = load("res://scenes/main.tscn").instantiate()
	add_child(main)
	await _f()
	var n := 0
	for setup in [["mammals", ["robots", "dinos"], 3], ["mythical", ["robots", "dinos"], 3], ["dinos", ["mammals"], 2]]:
		main.pref_np = setup[2]
		main.pref_opps = setup[1]
		main.start_game(setup[0])
		await _f(30)
		main._close_overlay()
		await _f(6)
		var b = main.board
		var pts := []
		for t in main.g.tiles:
			if t.castle:
				pts.append([int(t.id), main.g.homes.has(int(t.id)), b.get_global_transform() * b.center(int(t.id))])
		print("castles ", n, " ", pts)
		await _shot("map_%d" % n)
		n += 1
	get_tree().quit()
