"""Godot: the battle's Ready bar, the zoom into the battle and the arena screen's new look (browser 2026-12-20;
battle-transition-and-arena-look.md, patch_ready_bar.py).
- Ready bar: when a battle comes up, a wood-and-gold bar along the bottom (in the hand's place): where it's fought, who
  attacks whom, both armies as unit pictures with counts, VS, and one gold Ready button. The two hexes are picked out on
  the board (gold ring on your side, red on theirs, crossed swords on the border, the rest dimmed).
- Then the bars and cards slide off, and the camera zooms toward the two hexes in one move, turning only if it must
  (at most 60 degrees; the side on the arena's left is on the left), until their shared border runs from the bottom of
  the screen to the top. The battlefield opens out of the border as a soft strip that widens until it covers the screen,
  its bars fade in, a 0.7 s pause, and the armies move. Afterwards it runs in reverse.
- Arena screen: the battlefield's ground fills the whole screen (the board's own hex grass, lined up with the field) with
  a soft vignette; the top and bottom bars in the game's dark wood, gold for the chosen order.
Usage: python3 p28_battle_zoom.py GODOT_FOLDER"""
import sys
R = sys.argv[1].rstrip('/') + '/'


def edit(f, pairs):
    t = open(R + f, encoding='utf8').read()
    for a, b, *n in pairs:
        n = n[0] if n else 1
        assert t.count(a) == n, (f, t.count(a), a[:100])
        t = t.replace(a, b)
    open(R + f, 'w', encoding='utf8').write(t)


# ---------------- board_view.gd: the two hexes picked out ----------------
B = 'scripts/ui/board_view.gd'
edit(B, [
    ('''var dim_except: int = -1         # darken the board except this hex''',
     '''var dim_except: int = -1         # darken the board except this hex
var fight_pair: Array = []       # [your hex, their hex] while a battle's Ready bar is up (2026-12-20)
var _swords: Texture2D = null'''),
    ('''	# 6. rings: where you can go, the selected hex''', '''	# 5b. a battle coming up: the rest dimmed, a gold ring on your side, red on theirs, crossed swords on the border
	if fight_pair.size() == 2:
		var sh2: Color = OUTLINE
		sh2.a = 0.5
		for t in live:
			if not fight_pair.has(int(t.id)):
				draw_colored_polygon(_hex_points(center(int(t.id)), HR * u), sh2)
		var ca: Vector2 = center(int(fight_pair[0]))
		var cb: Vector2 = center(int(fight_pair[1]))
		draw_polyline(_closed(_hex_points(ca, (HR - 1.2) * u)), Color(0, 0, 0, 0.55), 4.6 * u)
		draw_polyline(_closed(_hex_points(cb, (HR - 1.2) * u)), Color(0, 0, 0, 0.55), 4.6 * u)
		draw_polyline(_closed(_hex_points(ca, (HR - 1.2) * u)), Color("efc15a"), 2.6 * u)
		draw_polyline(_closed(_hex_points(cb, (HR - 1.2) * u)), Color("e0574c"), 2.6 * u)
		if _swords == null and ResourceLoader.exists("res://art/ui/swords.png"):
			_swords = load("res://art/ui/swords.png")
		if _swords != null:
			var mid: Vector2 = (ca + cb) / 2.0
			var s: float = 11.0 * u
			draw_circle(mid, s * 0.62, Color(0.06, 0.04, 0.02, 0.85))
			draw_texture_rect(_swords, Rect2(mid - Vector2(s, s) / 2.0, Vector2(s, s)), false)

	# 6. rings: where you can go, the selected hex'''),
])

# ---------------- arena_view.gd: flipped display, ground everywhere, vignette ----------------
V = 'scripts/arena/arena_view.gd'
edit(V, [
    ('''	for folder in ["res://art/arena", "res://art/arena3d"]:   # arena3d: the 3D-rendered unit sheets (2026-12-20)
		var dir := DirAccess.open(folder)
		if dir == null:
			continue
		for f in dir.get_files():
			var name: String = f.trim_suffix(".import").trim_suffix(".remap")
			if name.ends_with(".png") or name.ends_with(".jpg") or name.ends_with(".webp"):
				var key: String = name.get_basename()
				if not _tex.has(key):
					_tex[key] = load(folder + "/" + name)''', '''	if CACHE.is_empty():   # the pictures stay loaded between battles (the 3D sheets load when first wanted, or ahead)
		for path in art_paths():
			CACHE[String(path).get_file().get_basename()] = load(path)
	_tex = CACHE'''),
    ('''func tex(key: String) -> Texture2D:
	return _tex.get(key, null)''', '''## Every picture in art/arena (paths), to load ahead in the background.
static func art_paths() -> Array:
	var out: Array = []
	var dir := DirAccess.open("res://art/arena")
	if dir != null:
		for f in dir.get_files():
			var name: String = f.trim_suffix(".import").trim_suffix(".remap")
			if (name.ends_with(".png") or name.ends_with(".jpg") or name.ends_with(".webp")) and not out.has("res://art/arena/" + name):
				out.append("res://art/arena/" + name)
	return out


func tex(key: String) -> Texture2D:
	if not _tex.has(key) and key.begins_with("s3_"):   # a 3D sheet: loaded the first time it's wanted (Crown & Coin asks for them ahead)
		var path: String = "res://art/arena3d/%s.webp" % key
		_tex[key] = load(path) if ResourceLoader.exists(path) else null
	return _tex.get(key, null)


## The 3D sheets a battle with these units needs (both colours), to load ahead in the background.
static func sheet_paths(keys: Array) -> Array:
	var out: Array = []
	for k in keys:
		var T: Dictionary = ArenaBattle.TYPES.get(String(k), {})
		if not T.has("fsize"):
			continue
		var names: Array = [String(T.art)] if not T.has("sheets3") else (T.sheets3 as Dictionary).keys().map(func(m): return String(T.art) + "_" + String(m))
		if T.has("cannon3"):
			names.append(String(T.cannon3))
		for nm in names:
			for side in ["blue", "red"]:
				var p: String = "res://art/arena3d/%s_%s.webp" % [nm, side]
				if not out.has(p) and ResourceLoader.exists(p):
					out.append(p)
	return out'''),
    ('''var battle = null
var _tex: Dictionary = {}''', '''var battle = null
var flip: bool = false   # shown mirrored (Blue on the right), so each side fights on its own side of the board (2026-12-20)
var _g_start: Vector2 = Vector2.ZERO   # the hex grass's tiling: its first tile's corner and scale (lined up with the field)
var _g_sc: float = 1.0
var _vig: GradientTexture2D = null
static var CACHE: Dictionary = {}   # every arena picture, kept between battles (2026-12-20)
var _tex: Dictionary = {}'''),
    ('''	draw_rect(r, Color("33673a"))
	var grass: Texture2D = tex("grass")''', '''	draw_rect(Rect2(Vector2.ZERO, size), Color("2e6a2a"))
	draw_rect(r, Color("33673a"))
	var grass: Texture2D = tex("grass")
	var hexg: Texture2D = tex("grass_hex")   # the board's own hex grass (2026-12-20): the whole screen is battlefield'''),
    ('''	elif grass != null:
		var tile_px: float = r.size.x / 6.0''', '''	elif hexg != null:
		var tpx: float = r.size.x * 0.75   # one tile 3/4 of the field wide, lined up with the field's corner
		var sc2: float = tpx / hexg.get_size().x
		var o: Vector2 = r.position + shake_off
		_g_start = o - (o / (hexg.get_size() * sc2)).ceil() * hexg.get_size() * sc2
		_g_sc = sc2
		_ground(Rect2(Vector2.ZERO, size))
	elif grass != null:
		var tile_px: float = r.size.x / 6.0'''),
    ('''	var edge := Color("121a15")
	draw_rect(Rect2(0, 0, r.position.x, size.y), edge)
	draw_rect(Rect2(r.end.x, 0, size.x - r.end.x, size.y), edge)
	draw_rect(Rect2(0, 0, size.x, r.position.y), edge)
	draw_rect(Rect2(0, r.end.y, size.x, size.y - r.end.y), edge)''', '''	var edge := Color("121a15")
	var margins: Array = [Rect2(0, 0, r.position.x, size.y), Rect2(r.end.x, 0, size.x - r.end.x, size.y), Rect2(0, 0, size.x, r.position.y), Rect2(0, r.end.y, size.x, size.y - r.end.y)]
	if tex("grass_hex") != null and battle.map != "mountain":   # the same ground beyond the field: the whole screen is battlefield
		for m in margins:
			_ground(m)
			if battle.map == "trees" or battle.map == "ferns":
				draw_rect(m, Color(14.0 / 255.0, 34.0 / 255.0, 12.0 / 255.0, 0.35))
	else:
		for m in margins:
			draw_rect(m, edge)'''),
    ('''	_base = Transform2D(Vector2(-1, 0), Vector2(0, 1), Vector2(2.0 * cx, 0)) if battle.HOLD == 1 else Transform2D.IDENTITY''',
     '''	_base = Transform2D(Vector2(-1, 0), Vector2(0, 1), Vector2(2.0 * cx, 0)) if ((battle.HOLD == 1) != flip) else Transform2D.IDENTITY'''),
])
t = open(R + V, encoding='utf8').read()
# the vignette: drawn last, over everything on the field
i = t.index('\nfunc _z(f) -> float:')
j = t.rfind('\n\n\n', 0, i + 1)
t = t[:j] + '''
	_draw_vignette()


## The board's hex grass in a part of the screen, lined up with the field's tiling.
func _ground(m: Rect2) -> void:
	var hexg: Texture2D = tex("grass_hex")
	if hexg == null or m.size.x <= 0 or m.size.y <= 0:
		return
	draw_set_transform(_g_start, 0.0, Vector2(_g_sc, _g_sc))
	var q := Rect2((m.position - _g_start) / _g_sc, m.size / _g_sc)
	draw_texture_rect_region(hexg, q, q)
	draw_set_transform(Vector2.ZERO)


## A soft dark frame round the screen (2026-12-20).
func _draw_vignette() -> void:
	draw_set_transform_matrix(Transform2D.IDENTITY)
	if _vig == null:
		_vig = GradientTexture2D.new()
		_vig.fill = GradientTexture2D.FILL_RADIAL
		_vig.fill_from = Vector2(0.5, 0.5)
		_vig.fill_to = Vector2(1.0, 0.5)
		_vig.width = 256
		_vig.height = 256
		var gr := Gradient.new()
		gr.offsets = PackedFloat32Array([0.0, 0.62, 1.0])
		gr.colors = PackedColorArray([Color(0, 0, 0, 0), Color(0, 0, 0, 0.05), Color(0, 0, 0, 0.5)])
		_vig.gradient = gr
	draw_texture_rect(_vig, Rect2(-size * 0.08, size * 1.16), false)''' + t[j:]
open(R + V, 'w', encoding='utf8').write(t)

# ---------------- arena_screen.gd: no start panel when Crown & Coin zooms in; flip; the bars' look ----------------
S = 'scripts/arena/arena_screen.gd'
edit(S, [
    ('''var _overlay: Control = null''', '''var _overlay: Control = null
var anim: bool = false     # Crown & Coin zooms into the battle and starts it itself (go())
var flip: bool = false     # Blue on the right (the board's sides)
var _bars: Array = []      # the top and bottom bars, faded in as the battlefield opens'''),
    ('''	battle.ai_level = String(info.get("ai_level", "medium"))
	_build()
	_refresh_bar()
	_show_start()''', '''	battle.ai_level = String(info.get("ai_level", "medium"))
	anim = bool(info.get("anim", false))
	flip = bool(info.get("flip", false))
	_build()
	_refresh_bar()
	if not anim:
		_show_start()


## Starts the battle (after Crown & Coin's zoom and the pause).
func go() -> void:
	running = true


func set_bars_alpha(a: float) -> void:
	for b in _bars:
		if is_instance_valid(b):
			b.modulate.a = a'''),
    # the bars in the game's wood
    ('''	var col := VBoxContainer.new()
	col.add_theme_constant_override("separation", 6)
	margin.add_child(col)
	# title bar
	var top := HBoxContainer.new()
	col.add_child(top)''', '''	var col := VBoxContainer.new()
	col.add_theme_constant_override("separation", 6)
	margin.add_child(col)
	if anim:   # the ground fills the screen behind the bars (2026-12-20)
		bg.color = Color("2e6a2a")
		margin.add_theme_constant_override("margin_left", 0)
		margin.add_theme_constant_override("margin_right", 0)
		margin.add_theme_constant_override("margin_top", 0)
		margin.add_theme_constant_override("margin_bottom", 0)
		col.add_theme_constant_override("separation", 0)
	# title bar
	var top_wrap := PanelContainer.new()
	top_wrap.add_theme_stylebox_override("panel", _wood_bar(true) if anim else StyleBoxEmpty.new())
	col.add_child(top_wrap)
	var top_col := VBoxContainer.new()
	top_col.add_theme_constant_override("separation", 4)
	top_wrap.add_child(top_col)
	_bars.append(top_wrap)
	var top := HBoxContainer.new()
	top_col.add_child(top)'''),
    ('''	var res_row := HBoxContainer.new()
	col.add_child(res_row)''', '''	var res_row := HBoxContainer.new()
	top_col.add_child(res_row)'''),
    ('''	var bar := Control.new()
	bar.custom_minimum_size.y = 26
	col.add_child(bar)''', '''	var bar := Control.new()
	bar.custom_minimum_size.y = 26
	top_col.add_child(bar)'''),
    ('''		if t == 0:
			fill.anchor_left = 0.0
			fill.anchor_right = 0.5
		else:''', '''		if (t == 0) != flip:
			fill.anchor_left = 0.0
			fill.anchor_right = 0.5
		else:'''),
    ('''		if t == 0:
			num.anchor_left = 0.0
			num.anchor_right = 0.0''', '''		if (t == 0) != flip:
			num.anchor_left = 0.0
			num.anchor_right = 0.0'''),
    ('''	view.TEAM_COL = TEAM_COL.duplicate()
	view.battle = battle''', '''	view.TEAM_COL = TEAM_COL.duplicate()
	view.battle = battle
	view.flip = flip'''),
    ('''	var orders := HBoxContainer.new()
	orders.add_theme_constant_override("separation", 0)
	col.add_child(orders)
	var names: Array = ["flee", "hold", "attack"]
	if me == 1:
		names.reverse()''', '''	var orders := HBoxContainer.new()
	orders.add_theme_constant_override("separation", 0 if not anim else 8)
	var bot_wrap := PanelContainer.new()
	bot_wrap.add_theme_stylebox_override("panel", _wood_bar(false) if anim else StyleBoxEmpty.new())
	bot_wrap.add_child(orders)
	col.add_child(bot_wrap)
	_bars.append(bot_wrap)
	var names: Array = ["flee", "hold", "attack"]
	if (me == 1) != flip:
		names.reverse()'''),
])
t = open(R + S, encoding='utf8').read().rstrip('\n') + '''


## The game's dark wood bar (Crown & Coin's look), across the top or the bottom of the battle screen.
func _wood_bar(top: bool) -> StyleBoxFlat:
	var sb := StyleBoxFlat.new()
	sb.bg_color = Color(0.118, 0.094, 0.067, 0.94)
	sb.border_color = Color("5e4622")
	sb.border_width_bottom = 2 if top else 0
	sb.border_width_top = 0 if top else 2
	sb.content_margin_left = 14
	sb.content_margin_right = 14
	sb.content_margin_top = 8
	sb.content_margin_bottom = 8
	sb.shadow_color = Color(0, 0, 0, 0.45)
	sb.shadow_size = 6
	return sb
'''
open(R + S, 'w', encoding='utf8').write(t + '\n')

# ---------------- main.gd: the Ready bar and the zoom ----------------
M = 'scripts/ui/main.gd'
edit(M, [
    ('''var _a_on: bool = false''', '''var _a_on: bool = false
signal ready_pressed
var _a_slide: float = 0.0   # the bars and cards slid off for a battle (0 in place .. 1 off the screen)
var _ready_box: Control = null'''),
    # the dock shows the Ready bar while it's up
    ('''	_dock_box = null
	_dock_pile = null
	if g.over >= 0:''', '''	_dock_box = null
	_dock_pile = null
	if _ready_box != null and is_instance_valid(_ready_box):
		if _ready_box.get_parent() != null:
			_ready_box.get_parent().remove_child(_ready_box)
		_dock_box = _ready_box
		dock.add_child(_dock_box)
		return
	if g.over >= 0:'''),
    # the slide: the bars and cards leave the screen, and the map keeps its place meanwhile
    ('''	topbar.position = Vector2(12, 10)
	topright.reset_size()
	topright.size = topright.get_combined_minimum_size()
	topright.position = Vector2(W - topright.size.x - 12, 10)''', '''	topbar.position = Vector2(12, 10 - _a_slide * (topbar.size.y + 30.0))
	topright.reset_size()
	topright.size = topright.get_combined_minimum_size()
	topright.position = Vector2(W - topright.size.x - 12, 10 - _a_slide * (topright.size.y + 30.0))'''),
    ('''		_dock_box.position = Vector2(roundf((W - bs.x) / 2.0), roundf(H - bs.y - 10.0 - lift))''',
     '''		_dock_box.position = Vector2(roundf((W - bs.x) / 2.0), roundf(H - bs.y - 10.0 - lift + _a_slide * (bs.y + 30.0)))'''),
    ('''		_dock_pile.position = Vector2(W - ps.x - 14.0, H - ps.y - 10.0)''',
     '''		_dock_pile.position = Vector2(W - ps.x - 14.0, H - ps.y - 10.0 + _a_slide * (ps.y + 30.0))'''),
    ('''	var fit := Rect2(10, _a_top, W - 20.0, maxf(120.0, H - _a_top - _a_bot))''',
     '''	if _a_slide > 0.0:   # (a battle: the map stays put while the bars slide)
		return
	var fit := Rect2(10, _a_top, W - 20.0, maxf(120.0, H - _a_top - _a_bot))'''),
    # _fight: Ready, zoom in, the battle, zoom out
    ('''	# the battle gets its own layer over the whole window
	var layer := CanvasLayer.new()
	layer.layer = 10
	add_child(layer)
	var screen = ArenaScreen.new()
	screen.theme = theme
	layer.add_child(screen)
	var fa: int = int(fight.att)
	var fd: int = int(fight.def)
	var rival: int = fd if fa == 0 else fa
	screen.start(g.fight_armies(fight), g.arena_team(0, rival), {"title": "Battle %s" % map_names.get(map, "in the open"), "sub": sub, "map": play_map, "hold": g.arena_team(fd, fa), "mods": g.arena_mods(fight), "cols": _arena_cols(fa, fd), "factions": _arena_factions(fa, fd), "ai_level": String(g.players[rival].get("diff", "medium"))}, _font_bold)
	var result: Dictionary = await screen.finished
	layer.queue_free()
	if g == null:
		return {}
	var r: Dictionary = g.finish_fight(fight, result)''', '''	var fa: int = int(fight.att)
	var fd: int = int(fight.def)
	var rival: int = fd if fa == 0 else fa
	# the Ready bar (2026-12-20), then the zoom into the battle
	await _ready_bar(fight, map_names.get(map, "in the open"))
	if g == null:
		return {}
	var cam: Dictionary = _battle_cam(fight)
	await _battle_slide(1.0)
	await _battle_zoom(cam, true)
	# the battle gets its own layer over the whole window, opening out of the border
	var layer := CanvasLayer.new()
	layer.layer = 10
	add_child(layer)
	var mask := Control.new()   # the soft strip the battlefield opens through
	mask.set_anchors_preset(Control.PRESET_FULL_RECT)
	mask.size = size
	mask.clip_children = CanvasItem.CLIP_CHILDREN_ONLY
	mask.set_meta("w", 0.0)
	mask.draw.connect(func(): _band_draw(mask))
	layer.add_child(mask)
	var screen = ArenaScreen.new()
	screen.theme = theme
	mask.add_child(screen)
	screen.start(g.fight_armies(fight), g.arena_team(0, rival), {"title": "Battle %s" % map_names.get(map, "in the open"), "sub": sub, "map": play_map, "hold": g.arena_team(fd, fa), "mods": g.arena_mods(fight), "cols": _arena_cols(fa, fd), "factions": _arena_factions(fa, fd), "ai_level": String(g.players[rival].get("diff", "medium")), "anim": true, "flip": bool(cam.flip)}, _font_bold)
	screen.set_bars_alpha(0.0)
	await _band(mask, screen, true)
	await get_tree().create_timer(0.7).timeout   # the arena holds still a moment
	screen.go()
	var result: Dictionary = await screen.finished
	await _band(mask, screen, false)
	layer.queue_free()
	if g == null:
		return {}
	var r: Dictionary = g.finish_fight(fight, result)
	board.queue_redraw()
	await _battle_zoom(cam, false)
	await _battle_slide(0.0)'''),
])
t = open(R + M, encoding='utf8').read().rstrip('\n') + '''


# =====================================================================
# Battles (2026-12-20): the Ready bar and the zoom into the arena
# =====================================================================

## A wood-and-gold bar along the bottom: where it's fought, who attacks whom, both armies, VS and Ready. The two hexes
## are picked out on the board. Returns when Ready is pressed.
func _ready_bar(fight: Dictionary, where: String) -> void:
	var fa: int = int(fight.att)
	var fd: int = int(fight.def)
	var armies: Array = g.fight_armies(fight)
	var ta: int = g.arena_team(fa, fd)
	var p := PanelContainer.new()
	p.add_theme_stylebox_override("panel", _a_wood(16, 10) if _a_on else _iron_panel(12))
	p.custom_minimum_size.x = minf(1030.0, size.x - 40.0)
	var row := HBoxContainer.new()
	row.add_theme_constant_override("separation", 14)
	p.add_child(row)
	var tv := VBoxContainer.new()
	tv.add_theme_constant_override("separation", -2)
	tv.custom_minimum_size.x = 170
	tv.add_child(_label(where.capitalize(), 11, GOLD))
	var who: String = ("You attack the %s" % String(g.players[fd].name)) if fa == 0 else ("The %s attack you" % String(g.players[fa].name))
	var wl := _label(who, 17, BONE, true)
	wl.add_theme_font_override("font", _font_head)
	tv.add_child(wl)
	row.add_child(tv)
	for side_i in 2:
		var pid: int = fa if side_i == 0 else fd
		var army: Dictionary = armies[ta] if side_i == 0 else armies[1 - ta]
		var box := PanelContainer.new()
		var sb := StyleBoxFlat.new()
		sb.bg_color = Color(0.09, 0.07, 0.05, 0.8)
		sb.border_color = GOLD if pid == 0 else Color("e0574c")
		sb.set_border_width_all(2)
		sb.set_corner_radius_all(6)
		sb.set_content_margin_all(6)
		box.add_theme_stylebox_override("panel", sb)
		box.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		var r := _rich(_army_icons(army) if CombatRules.count(army) > 0 else "—", 15)
		r.fit_content = true
		r.size_flags_vertical = Control.SIZE_SHRINK_CENTER
		box.add_child(r)
		row.add_child(box)
		if side_i == 0:
			var vs := _label("VS", 18, GOLD, true)
			vs.add_theme_font_override("font", _font_head)
			vs.size_flags_vertical = Control.SIZE_SHRINK_CENTER
			row.add_child(vs)
	var go := _button("Ready", func(): ready_pressed.emit(), true)
	go.custom_minimum_size = Vector2(120, 44)
	go.add_theme_font_size_override("font_size", 19)
	go.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	row.add_child(go)
	# the battle's 3D unit sheets start loading now, in the background, so the arena opens without a stall
	var keys: Array = []
	for am in armies:
		for k in ArenaScreen.ArenaBattle.arena_counts(am):
			keys.append(k)
			if String(k).begins_with("mage"):
				keys.append_array(["mage0", "mage1", "mage2", "mage3"])
	var ahead: Array = ArenaScreen.ArenaView.sheet_paths(keys)
	if ArenaScreen.ArenaView.CACHE.is_empty():
		ahead.append_array(ArenaScreen.ArenaView.art_paths())
	for path in ahead:
		if ResourceLoader.load_threaded_get_status(path) == ResourceLoader.THREAD_LOAD_INVALID_RESOURCE:
			ResourceLoader.load_threaded_request(path)
	board.fight_pair = [int(fight.from), int(fight.to)] if fa == 0 else [int(fight.to), int(fight.from)]
	bubbles.visible = false
	_ready_box = p
	if _a_on:
		_build_dock()
		_layout_a()
	else:
		add_child(p)
		p.reset_size()
		p.position = Vector2(roundf((size.x - p.get_combined_minimum_size().x) / 2.0), size.y - p.get_combined_minimum_size().y - 12.0)
	board.queue_redraw()
	await ready_pressed
	_ready_box = null
	board.fight_pair = []
	board.queue_redraw()
	if is_instance_valid(p):
		if _a_on:
			_a_slide = 0.0001   # keep the map where it is while the bar goes
			_dock_box = null
		p.queue_free()
	bubbles.visible = true


## The camera for a battle: the pivot between the two hexes, the turn (at most 60 degrees: Blue's hex on the left, or
## the arena is shown flipped) and the zoom that makes their shared border run from the bottom of the screen to the top.
func _battle_cam(fight: Dictionary) -> Dictionary:
	var fa: int = int(fight.att)
	var fd: int = int(fight.def)
	var a_c: Vector2 = board.center(int(fight.from))
	var d_c: Vector2 = board.center(int(fight.to))
	var ta: int = g.arena_team(fa, fd)
	var L: Vector2 = a_c if ta == 0 else d_c
	var Rr: Vector2 = d_c if ta == 0 else a_c
	var v: Vector2 = Rr - L
	var th: float = -atan2(v.y, v.x)
	var flip: bool = false
	if absf(th) > PI / 2.0 + 0.01:
		th = th - PI if th > 0 else th + PI
		flip = true
	var M: Vector2 = (a_c + d_c) / 2.0
	var u0: float = board.radius() / board.HR   # pixels per board unit now
	var z: float = size.y / (board.HR * u0)
	return {"M": M, "th": th, "z": maxf(1.0, z), "flip": flip}


func _cam_step(e: float, cam: Dictionary) -> void:
	var M: Vector2 = cam.M
	board.pivot_offset = M
	var s: float = exp(log(float(cam.z)) * e)
	board.scale = Vector2(s, s)
	board.rotation = float(cam.th) * e
	board.position = (size / 2.0 - M) * e


## One continuous zoom toward the two hexes (and back out).
func _battle_zoom(cam: Dictionary, into: bool) -> void:
	hexinfo.visible = false
	bubbles.visible = false
	var tw := create_tween()
	tw.tween_method(func(e): _cam_step(e, cam), 0.0 if into else 1.0, 1.0 if into else 0.0, 1.6 if into else 1.2).set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_IN_OUT)
	await tw.finished
	if not into:
		board.scale = Vector2.ONE
		board.rotation = 0.0
		board.position = Vector2.ZERO
		board.pivot_offset = Vector2.ZERO
		hexinfo.visible = true
		bubbles.visible = true


## The bars and cards slide off before a battle (1) and back after it (0).
func _battle_slide(to: float) -> void:
	var tw := create_tween()
	if _a_on:
		tw.tween_method(func(v):
			_a_slide = v
			_layout_a(), _a_slide, to, 0.35).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN_OUT)
	else:
		for nd in [side.get_parent().get_parent() if side != null else null, stats_panel, float_btns]:
			if nd != null and is_instance_valid(nd):
				tw.parallel().tween_property(nd, "modulate:a", 1.0 - to, 0.3)
	await tw.finished
	if to <= 0.0:
		_a_slide = 0.0
		refresh()


## The battlefield opens out of the border as a soft strip that widens until it covers the screen (into), or closes
## back onto it. Its bars fade in as it passes the edges.
func _band(mask: Control, screen, into: bool) -> void:
	var full: float = size.x * 1.35
	if not into:
		mask.clip_children = CanvasItem.CLIP_CHILDREN_ONLY
		var tf := create_tween()
		tf.tween_method(func(a): screen.set_bars_alpha(a), 1.0, 0.0, 0.25)
		await tf.finished
	var tw := create_tween()
	tw.tween_method(func(w):
		mask.set_meta("w", w)
		mask.queue_redraw(), 0.0 if into else full, full if into else 0.0, 0.9 if into else 0.6).set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_OUT if into else Tween.EASE_IN)
	await tw.finished
	if into:
		mask.clip_children = CanvasItem.CLIP_CHILDREN_DISABLED
		var tb := create_tween()
		tb.tween_method(func(a): screen.set_bars_alpha(a), 0.0, 1.0, 0.3)
		await tb.finished


var _band_tex: GradientTexture2D = null
func _band_draw(mask: Control) -> void:
	if _band_tex == null:
		_band_tex = GradientTexture2D.new()
		_band_tex.width = 256
		_band_tex.height = 4
		var gr := Gradient.new()
		gr.offsets = PackedFloat32Array([0.0, 0.18, 0.82, 1.0])
		gr.colors = PackedColorArray([Color(1, 1, 1, 0), Color(1, 1, 1, 1), Color(1, 1, 1, 1), Color(1, 1, 1, 0)])
		_band_tex.gradient = gr
	var w: float = float(mask.get_meta("w", 0.0))
	if w <= 0.5:
		return
	mask.draw_texture_rect(_band_tex, Rect2(size.x / 2.0 - w / 2.0, -10.0, w, size.y + 20.0), false)
'''
open(R + M, 'w', encoding='utf8').write(t + '\n')
print('battle zoom ok')
