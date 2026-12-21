extends Node
## Not shipped: 3D-rendered arena units. Runs three battles, records which sheet frames every unit shows, and takes
## screenshots. SHOTS = folder.
const ArenaScreen = preload("res://scripts/arena/arena_screen.gd")
var OUT := ""
func _f(n: int = 1) -> void:
	for q in n:
		await get_tree().process_frame
func _shot(name: String) -> void:
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png(OUT + name + ".png")
	print("shot ", name)
func _ready() -> void:
	OUT = OS.get_environment("SHOTS")
	var cases := [
		["dvr", {"mega": 8, "dilo": 6, "ptero": 4, "bow": 4, "alamo": 1, "galli": 8, "quetz": 2}, {"brawler": 8, "rarch": 10, "rknight": 6, "rlong": 3, "ltank": 1}, ["Dinosaurs", "Robots"], "open"],
		["mvm", {"ape": 8, "porc": 6, "rhino": 3, "eleph": 1, "bat": 6, "gbat": 2}, {"minion": 14, "mage2": 2, "minotaur": 3, "griffin": 2, "dragon": 1}, ["Mammals", "Mythical"], "open"],
		["mvd", {"minion": 10, "mage3": 2, "minotaur": 2, "griffin": 2, "dragon": 1}, {"galli": 6, "mega": 4, "bow": 3, "ptero": 4}, ["Mythical", "Dinosaurs"], "trees"]]
	for cs in cases:
		var layer := CanvasLayer.new()
		add_child(layer)
		var screen = ArenaScreen.new()
		layer.add_child(screen)
		screen.start([cs[1], cs[2]], 0, {"title": cs[0], "map": cs[4], "hold": 0, "factions": cs[3]})
		await _f(3)
		if screen._overlay != null:
			screen._overlay.queue_free()
			screen._overlay = null
		screen.running = true
		screen.speed = 1.0
		var seen: Dictionary = {}
		var t0 := Time.get_ticks_msec()
		var shots := {1.2: "a", 4.0: "b", 8.0: "c", 14.0: "d"}
		while screen.battle.clock < 40.0 and not screen.battle.over:
			await _f()
			for f in screen.battle.F:
				if f.T.has("fsize") and not f.dead:
					var fr: Array = screen.view._last3.get(f.id, ["", -1])
					if not seen.has(f.key):
						seen[f.key] = {}
					seen[f.key][str(fr[0]) + ":" + str(fr[1])] = true
			for s in shots.keys():
				if screen.battle.clock >= s and shots[s] != "":
					await _shot("%s_%s" % [cs[0], shots[s]])
					shots[s] = ""
		print("battle ", cs[0], " clock ", screen.battle.clock, " over ", screen.battle.over, " ms ", Time.get_ticks_msec() - t0)
		for k in seen:
			var ks: Array = seen[k].keys()
			ks.sort()
			print("  ", k, " ", ks.size(), " poses: ", " ".join(PackedStringArray(ks)))
		layer.queue_free()
		await _f(2)
	get_tree().quit()
