"""Godot: the browser's map changes of 2026-12-20.
- Home grounds spread out over the hexes round the home castle and fade into the grass (browser 73624ec, db9d0d4):
  art/terrain/gnd_spread_<faction>.png (from dev/board-polish/castle_ground/spread.py; the Robots have the Dinosaurs'
  volcanic ground, the Mammals Ethan's savanna), baked into the ground just above the grass and under the coast,
  forests, mountains and lakes, cut to the island's land. Grass is drawn under the home hex too.
- Neutral castles without their own outer grass and hex outline, every wall kept, a soft shadow at the walls' foot
  (browser f0ac941): art/terrain/hex_castle_neutral_blend.png (dev/board-polish/castle_neutral/cutout.py), drawn a
  little bigger than the hex, centred on it.
Usage: python3 p24_ground_castle.py GODOT_FOLDER"""
import sys
R = sys.argv[1].rstrip('/') + '/'
KX, KY = 246 / 222, 284 / 256   # castle_neutral_soft.json: w/tw, h/th


def edit(f, pairs):
    t = open(R + f, encoding='utf8').read()
    for a, b in pairs:
        assert t.count(a) == 1, (f, t.count(a), a[:100])
        t = t.replace(a, b)
    open(R + f, 'w', encoding='utf8').write(t)


B = 'scripts/ui/board_view.gd'
edit(B, [
    ('''		names["gnd_" + f] = "res://art/terrain/gnd_%s.png" % f   # castle hex grounds (the ones that exist)''',
     '''		names["gnd_" + f] = "res://art/terrain/gnd_%s.png" % f   # castle hex grounds (the ones that exist)
		names["gspread_" + f] = "res://art/terrain/gnd_spread_%s.png" % f   # ...spreading round the home castle (2026-12-20)'''),
    ('''	for k in ["grass_0", "grass_1", "grass_2", "mountain", "forest", "fern", "water", "castle_neutral"]:''',
     '''	names["hex_castle_neutral_blend"] = "res://art/terrain/hex_castle_neutral_blend.png"   # the walls on the map's own grass (2026-12-20)
	for k in ["grass_0", "grass_1", "grass_2", "mountain", "forest", "fern", "water", "castle_neutral"]:'''),
    ('''		elif whole == "hex_castle_neutral" and soft_ok and tex("hex_castle_neutral_soft") != null:''',
     '''		elif whole == "hex_castle_neutral" and tex("hex_castle_neutral_blend") != null:
			# the neutral castle without its own grass and hex outline, on the map's ground; a little bigger than the hex
			# so the shadow at the walls' foot falls past its edge (Ethan, 2026-12-20: "better blend the edges")
			var cs := Vector2(gr0 * sqrt(3.0) * %.5f, 2.0 * gr0 * %.5f)
			_draw_rect_tex(tex("hex_castle_neutral_blend"), Rect2(c - cs * 0.5 * u, cs * u))
		elif whole == "hex_castle_neutral" and soft_ok and tex("hex_castle_neutral_soft") != null:''' % (KX, KY)),
    ('''		var gnd: String = _castle_gnd(t)
		if gnd != "":
			var gr: float = HR + 0.3''',
     '''		var gnd: String = _castle_gnd(t)
		if gnd != "" and not (baked and _home_spread(t) != ""):   # (the spreading home ground is in the baked picture)
			var gr: float = HR + 0.3'''),
    ('''var k: String = "m" if t.terrain == "mountain" else ("w" if t.terrain == "water" else ("f" if _whole_tile(t) == "hex_forest" else ("c" if _castle_gnd(t) != "" else "g")))''',
     '''var k: String = "m" if t.terrain == "mountain" else ("w" if t.terrain == "water" else ("f" if _whole_tile(t) == "hex_forest" else (("c" + _castle_gnd(t)) if _castle_gnd(t) != "" else "g")))'''),
    ('''## The ground tile for a castle's hex (browser castleGnd)''',
     '''## The home ground that spreads over the hexes round a home castle and fades into the grass (browser, 2026-12-20):
## the castle owner's, 5 hex inradii across, centred on the home hex. "" for any other hex or if the picture is missing.
func _home_spread(t: Dictionary) -> String:
	if not t.castle or not game.homes.has(int(t.id)) or int(t.owner) < 0:
		return ""
	var key: String = "gspread_" + String(game.players[int(t.owner)].faction)
	return key if _tex.has(key) else ""


## The ground tile for a castle's hex (browser castleGnd)'''),
])

T = 'scripts/ui/terrain_bake.gd'
edit(T, [
    ('''			if g != null and board._castle_gnd(t) == "":   # no grass patch under a castle's own ground (2026-11-22)
				grass.draw_texture_rect(g, Rect2(c2 - tile_size * PX / 2.0, tile_size * PX), false))''',
     '''			if g != null and (board._castle_gnd(t) == "" or board._home_spread(t) != ""):   # grass under a home's spreading ground too (2026-12-20)
				grass.draw_texture_rect(g, Rect2(c2 - tile_size * PX / 2.0, tile_size * PX), false))
	# 1a. the home grounds, spreading over the hexes round each home castle and fading into the grass (2026-12-20),
	# cut to the island's land (the browser's #hgnd layer, clipped to #landclip)
	var land := Node2D.new()
	land.clip_children = CanvasItem.CLIP_CHILDREN_ONLY
	root.add_child(land)
	land.draw.connect(func():
		for t in live:
			land.draw_colored_polygon(board._hex_points(board._grid_pos(int(t.id)) * PX, (HR + 0.3) * PX), Color.WHITE))
	var hg := Node2D.new()
	land.add_child(hg)
	hg.draw.connect(func():
		var s: float = 2.5 * sqrt(3.0) * (HR + 0.3) * PX
		for t in live:
			var k: String = board._home_spread(t)
			if k != "" and board.tex(k) != null:
				var c3: Vector2 = board._grid_pos(int(t.id)) * PX
				hg.draw_texture_rect(board.tex(k), Rect2(c3 - Vector2(s, s) / 2.0, Vector2(s, s)), false))'''),
])
print('ground and castle ok')
