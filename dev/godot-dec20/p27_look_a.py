"""Godot main.gd: the new look, direction A "Warlord's table" (browser 88c8c6f, 3cdca66; plan-dec-2026.md):
- a slim top bar top-left: faction crest, round and whose turn, gold (or magic) with +income a turn, materials (tap to
  buy), castles to win, units;
- the rivals as pills top-right (lit while it's their turn), beside Full / ? / Log / New;
- your hand of 3 cards along the bottom (236 px wide: round picture, name, the 3 actions with the painted icons); tap a
  card and it lifts with a gold "Play this card" button, tap it again to put it back; the reserve pile and Swap in the
  bottom-right corner;
- one bar along the bottom while a card is played: the card, its 3 steps with the current one in gold, the step's notes
  and buttons, Undo and Next. The same bar, in the rival's colour, shows their card on their turn. The unit's card while
  recruiting, and the game-over panel, in the same place.
- the painted icons (art/ui) and pill-shaped troop counts on the board.
On by default on a window at least 900 x 540 (LOOK_A_ON); a smaller window keeps the cards column on the right.
Usage: python3 p27_look_a.py GODOT_FOLDER"""
import sys
R = sys.argv[1].rstrip('/') + '/'


def edit(f, pairs):
    t = open(R + f, encoding='utf8').read()
    for a, b, *n in pairs:
        n = n[0] if n else 1
        assert t.count(a) == n, (f, t.count(a), a[:100])
        t = t.replace(a, b)
    open(R + f, 'w', encoding='utf8').write(t)


M = 'scripts/ui/main.gd'
edit(M, [
    ('''var ai_notes: Array = []          # what the computer's volcano did at the start of its turn, shown when yours begins''',
     '''var ai_notes: Array = []          # what the computer's volcano did at the start of its turn, shown when yours begins
# the new look, direction A (Ethan, 2026-12-20: "A looks so clean I love it!")
const LOOK_A_ON := true
var topbar: PanelContainer = null    # top-left: your faction, the round, gold, materials, castles, units
var topright: HBoxContainer = null   # top-right: the rivals and Full / ? / Log / New
var dock: Control = null             # the bottom: your hand, the card being played, a unit's card, the game's end
var _dock_box: Control = null
var _dock_pile: Control = null
var _a_on: bool = false
var _a_top: float = 0.0
var _a_bot: float = 0.0'''),
    # the new look's nodes, made with the game screen
    ('''	_solo_goal = -1
	solo_t = 0.0
	if not resized.is_connected(_on_resized):''', '''	topbar = PanelContainer.new()
	topbar.add_theme_stylebox_override("panel", _a_wood(10, 7))
	topbar.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(topbar)
	topright = HBoxContainer.new()
	topright.add_theme_constant_override("separation", 6)
	topright.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(topright)
	dock = Control.new()
	dock.set_anchors_preset(Control.PRESET_FULL_RECT)
	dock.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(dock)
	topbar.minimum_size_changed.connect(func(): _layout_board.call_deferred())
	_solo_goal = -1
	solo_t = 0.0
	if not resized.is_connected(_on_resized):'''),
    # refresh: the new look builds its own bars
    ('''	_hex_info()
	for c in side.get_children():
		c.queue_free()
	_side_head()''', '''	_hex_info()
	_a_on = _look_a()
	_a_show(_a_on)
	if _a_on:
		_refresh_a()
		return
	for c in side.get_children():
		c.queue_free()
	_side_head()'''),
    ('''func _layout_board() -> void:
	if g == null or not is_instance_valid(board) or not board.is_inside_tree() or not is_instance_valid(stats_panel):
		return''', '''func _layout_board() -> void:
	if g == null or not is_instance_valid(board) or not board.is_inside_tree() or not is_instance_valid(stats_panel):
		return
	if _a_on:
		_layout_a()
		return'''),
    ('''func _on_resized() -> void:''', '''func _on_resized() -> void:
	if g != null and side != null and is_instance_valid(side) and _look_a() != _a_on:   # the new look comes and goes with the window's size
		refresh()
		return'''),
    ('''	for nd in [side, stats_panel, float_btns]:''', '''	for nd in [side, stats_panel, float_btns, topbar, topright, _dock_box, _dock_pile]:'''),
    # the unit's card in the new look: picture and name beside the four numbers, the buy buttons and Back on one row
    ('''	var head := HBoxContainer.new()
	head.add_theme_constant_override("separation", 12)
	vb.add_child(head)
	head.add_child(_pic("res://art/units/%s.png" % k, Vector2(96, 72)))''', '''	var head := HBoxContainer.new()
	head.add_theme_constant_override("separation", 12)
	var top_row := HBoxContainer.new()   # the new look: the picture and name beside the four numbers
	top_row.add_theme_constant_override("separation", 14)
	if _a_on:
		vb.add_child(top_row)
		top_row.add_child(head)
		head.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	else:
		vb.add_child(head)
	head.add_child(_pic("res://art/units/%s.png" % k, Vector2(96, 72)))'''),
    ('''	hv.add_child(_label(String(U.name), 24, BONE, true))''', '''	hv.add_child(_label(String(U.name), 20 if _a_on else 24, BONE, true))'''),
    ('''	grid.columns = 2
	grid.add_theme_constant_override("h_separation", 8)
	grid.add_theme_constant_override("v_separation", 8)
	vb.add_child(grid)''', '''	grid.columns = 4 if _a_on else 2
	grid.add_theme_constant_override("h_separation", 8)
	grid.add_theme_constant_override("v_separation", 8)
	(top_row if _a_on else vb).add_child(grid)'''),
    ('''		sv.add_child(_label(String(st[1]), 22, st[2], true))''', '''		sv.add_child(_label(String(st[1]), 18 if _a_on else 22, st[2], true))
		if _a_on:
			sp.custom_minimum_size.x = 104'''),
    ('''	var sp2 := Control.new()
	sp2.size_flags_vertical = Control.SIZE_EXPAND_FILL
	vb.add_child(sp2)
	var foot := HBoxContainer.new()
	foot.add_theme_constant_override("separation", 8)
	vb.add_child(foot)''', '''	if not _a_on:
		var sp2 := Control.new()
		sp2.size_flags_vertical = Control.SIZE_EXPAND_FILL
		vb.add_child(sp2)
	var foot := HBoxContainer.new()
	foot.add_theme_constant_override("separation", 8)
	(buy if _a_on else vb).add_child(foot)'''),
])

# ---------- the new look's code, at the end of main.gd ----------
t = open(R + M, encoding='utf8').read().rstrip('\n') + '''


# =====================================================================
# The new look, direction A "Warlord's table" (Ethan, 2026-12-20; the browser's lookA)
# =====================================================================

func _look_a() -> bool:
	return LOOK_A_ON and size.x >= 900.0 and size.y >= 540.0


## Shows the new look's bars or the old cards column and numbers box.
func _a_show(on: bool) -> void:
	if side != null and is_instance_valid(side):
		side.get_parent().get_parent().visible = not on   # the cards column (its margin)
	if stats_panel != null and is_instance_valid(stats_panel):
		stats_panel.visible = not on
	for nd in [topbar, topright, dock]:
		if nd != null and is_instance_valid(nd):
			nd.visible = on
	if on and float_btns != null and is_instance_valid(float_btns):
		float_btns.visible = false
	if not on:
		_solo_goal = -1


## Dark wood with the bronze line, as the mockup's panels.
func _a_wood(mx: float = 12.0, my: float = 10.0) -> PlateBox:
	var p := PlateBox.make([Color(0.161, 0.125, 0.086, 0.97), Color(0.086, 0.067, 0.047, 0.97)], Color("5e4622"), mx, my)
	p.ring = OUTLINE
	p.top_hi = Color(1.0, 0.925, 0.745, 0.07)
	return p


## A dark inset box (an action row on a card, a step on the bar). on: picked out in gold (or col).
func _a_inset(on: bool, col: Color = GOLD, done: bool = false) -> StyleBoxFlat:
	var sb := StyleBoxFlat.new()
	sb.bg_color = Color(0.239, 0.188, 0.122, 0.9) if on else Color(0.09, 0.07, 0.05, 0.75 if not done else 0.45)
	sb.border_color = col if on else Color(0.28, 0.22, 0.14, 0.9)
	sb.set_border_width_all(2 if on else 1)
	sb.set_corner_radius_all(6)
	sb.content_margin_left = 10
	sb.content_margin_right = 12
	sb.content_margin_top = 6
	sb.content_margin_bottom = 6
	return sb


## A round picture in a gold ring (the faction crest, a card's head).
func _a_round(path: String, d: float, ring: Color = GOLD2, fill: Color = Color("1a140d")) -> Control:
	var holder := Panel.new()
	holder.custom_minimum_size = Vector2(d, d)
	holder.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	var sb := StyleBoxFlat.new()
	sb.bg_color = fill
	sb.set_corner_radius_all(int(d / 2.0))
	sb.border_color = ring
	sb.set_border_width_all(2)
	sb.anti_aliasing = true
	holder.add_theme_stylebox_override("panel", sb)
	holder.clip_children = CanvasItem.CLIP_CHILDREN_AND_DRAW
	holder.mouse_filter = Control.MOUSE_FILTER_IGNORE
	if path != "" and ResourceLoader.exists(path):
		var tr := TextureRect.new()
		tr.texture = load(path)
		tr.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
		tr.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_COVERED
		tr.set_anchors_preset(Control.PRESET_FULL_RECT)
		tr.offset_left = 3
		tr.offset_top = 3
		tr.offset_right = -3
		tr.offset_bottom = -3
		tr.mouse_filter = Control.MOUSE_FILTER_IGNORE
		holder.add_child(tr)
	return holder


func _a_head_font(l: Label, size_px: int) -> Label:
	l.add_theme_font_override("font", _font_head)
	l.add_theme_font_size_override("font_size", size_px)
	return l


## A side's colour (its pieces on the map).
func _a_col(pid: int) -> Color:
	return Color(String(g.players[pid].get("color", GameData.factions[g.players[pid].faction].color)))


func _refresh_a() -> void:
	_build_topbar()
	_build_topright()
	_build_dock()
	_layout_a.call_deferred()


# ---- the top bar ----

func _a_stat(hb: HBoxContainer, icon: String, big: String, small: String, col: Color, tap: Callable = Callable()) -> void:
	var row := HBoxContainer.new()
	row.add_theme_constant_override("separation", 7)
	row.mouse_filter = Control.MOUSE_FILTER_IGNORE
	if icon != "":
		var ic := _pic(icon, Vector2(30, 30))
		ic.mouse_filter = Control.MOUSE_FILTER_IGNORE
		row.add_child(ic)
	var vb := VBoxContainer.new()
	vb.add_theme_constant_override("separation", -3)
	vb.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var b := _rich(big, 18)
	b.autowrap_mode = TextServer.AUTOWRAP_OFF
	b.fit_content = true
	b.mouse_filter = Control.MOUSE_FILTER_IGNORE
	vb.add_child(b)
	var s := _label(small, 12, LICHEN)
	s.mouse_filter = Control.MOUSE_FILTER_IGNORE
	vb.add_child(s)
	row.add_child(vb)
	if tap.is_valid():   # the materials: tap to buy
		var btn := Button.new()
		btn.flat = true
		btn.focus_mode = Control.FOCUS_NONE
		btn.mouse_default_cursor_shape = Control.CURSOR_POINTING_HAND
		btn.tooltip_text = "Materials: tap to buy more at your markets"
		var empty := StyleBoxEmpty.new()
		for st in ["normal", "hover", "pressed", "focus"]:
			btn.add_theme_stylebox_override(st, empty)
		btn.add_child(row)
		btn.pressed.connect(tap)
		row.resized.connect(func(): btn.custom_minimum_size = row.get_combined_minimum_size())
		btn.custom_minimum_size = row.get_combined_minimum_size()
		hb.add_child(btn)
	else:
		hb.add_child(row)


func _build_topbar() -> void:
	for c in topbar.get_children():
		topbar.remove_child(c)
		c.queue_free()
	var hb := HBoxContainer.new()
	hb.add_theme_constant_override("separation", 18)
	hb.mouse_filter = Control.MOUSE_FILTER_IGNORE
	topbar.add_child(hb)
	var fac: String = String(g.players[0].faction)
	var crest := HBoxContainer.new()
	crest.add_theme_constant_override("separation", 10)
	crest.mouse_filter = Control.MOUSE_FILTER_IGNORE
	crest.add_child(_a_round("res://art/terrain/castle_%s.png" % fac, 46.0, GOLD2, _a_col(0).darkened(0.55)))
	var nv := VBoxContainer.new()
	nv.add_theme_constant_override("separation", -2)
	nv.mouse_filter = Control.MOUSE_FILTER_IGNORE
	nv.alignment = BoxContainer.ALIGNMENT_CENTER
	nv.add_child(_a_head_font(_label(String(GameData.factions[fac].get("name", g.players[0].name)), 17, BONE, true), 17))
	var whose: String = "Your turn" if (g.current == 0 and g.over < 0) else ("%s' turn" % String(g.players[g.current].name) if g.over < 0 else "Game over")
	nv.add_child(_label("Round %d · %s" % [maxi(1, int(g.turn)), whose], 12, LICHEN))
	crest.add_child(nv)
	hb.add_child(crest)
	var sep := ColorRect.new()
	sep.color = Color(0.37, 0.27, 0.13, 0.7)
	sep.custom_minimum_size = Vector2(1, 34)
	sep.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	hb.add_child(sep)
	var myth: bool = g.is_myth(0)
	_a_stat(hb, "res://art/ui/%s.png" % ("ic_magic" if myth else "ic_gold"), "[color=#efc15a][b]%d[/b][/color]" % int(g.players[0].gold), "+%d a turn" % int(g.income_of(0).total), GOLD)
	if g.uses_mat(0):
		var m: int = g.mat_of(0)
		_a_stat(hb, "res://art/ui/ic_mat.png", "[b]%d[/b]" % m, "material" if m == 1 else "materials", BONE, func(): _open_trade())
	var units: int = 0
	for tt in g.tiles:
		if int(tt.owner) == 0:
			units += int(tt.troops)
	if g.win_castles() > 0:
		var have: int = g.win_count(0) if not g.home_counts() else g.castle_count(0)
		_a_stat(hb, "", "[b]%d[/b] [color=#b9a984]/ %d[/color]" % [have, g.win_castles()], "castles to win", BONE)
	else:
		_a_stat(hb, "", "[b]%d[/b]" % g.castle_count(0), "castles", BONE)
	_a_stat(hb, "", "[b]%d[/b]" % units, "unit" if units == 1 else "units", BONE)
	if not g.siege.is_empty():   # a side holding enough castles: the countdown
		var mine: bool = int(g.siege.pid) == 0
		var txt: String = ("Hold for %d more enemy turns to win!" if mine else ("The %s win in %%d turns: take a castle back!" % String(g.players[int(g.siege.pid)].name))) % int(g.siege.left)
		hb.add_child(_label(txt, 13, GOLD if mine else RED, true))
	topbar.reset_size()


func _build_topright() -> void:
	for c in topright.get_children():
		topright.remove_child(c)
		c.queue_free()
	for q in g.players:
		var pid: int = int(q.id)
		if pid == 0:
			continue
		var pill := PanelContainer.new()
		var lit: bool = g.current == pid and g.over < 0
		var psb := _a_wood(10, 5)
		if lit:
			psb.trim = _a_col(pid)
		pill.add_theme_stylebox_override("panel", psb)
		pill.mouse_filter = Control.MOUSE_FILTER_IGNORE
		var hb := HBoxContainer.new()
		hb.add_theme_constant_override("separation", 8)
		hb.mouse_filter = Control.MOUSE_FILTER_IGNORE
		pill.add_child(hb)
		var dot := Panel.new()
		dot.custom_minimum_size = Vector2(26, 26)
		dot.size_flags_vertical = Control.SIZE_SHRINK_CENTER
		var dsb := StyleBoxFlat.new()
		dsb.bg_color = _a_col(pid)
		dsb.set_corner_radius_all(13)
		dsb.border_color = Color(1, 1, 1, 0.55)
		dsb.set_border_width_all(2)
		dsb.anti_aliasing = true
		dot.add_theme_stylebox_override("panel", dsb)
		var letter := _a_head_font(_label(String(q.name).substr(0, 1), 14, Color.WHITE, true), 14)
		letter.set_anchors_preset(Control.PRESET_FULL_RECT)
		letter.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		letter.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
		dot.add_child(letter)
		hb.add_child(dot)
		var vb := VBoxContainer.new()
		vb.add_theme_constant_override("separation", -3)
		vb.mouse_filter = Control.MOUSE_FILTER_IGNORE
		var out: bool = g.is_out(pid)
		var nm := _rich(("[s]%s[/s]" if out else "[b]%s[/b]") % String(q.name) + ("  [color=#efc15a][font_size=11]playing[/font_size][/color]" if lit else ""), 14)
		nm.autowrap_mode = TextServer.AUTOWRAP_OFF
		nm.fit_content = true
		vb.add_child(nm)
		var units: int = 0
		for tt in g.tiles:
			if int(tt.owner) == pid:
				units += int(tt.troops)
		var cast: String = ("%d / %d castles" % [g.win_count(pid) if not g.home_counts() else g.castle_count(pid), g.win_castles()]) if g.win_castles() > 0 else ("%d castles" % g.castle_count(pid))
		vb.add_child(_label("out" if out else "%s · %d units" % [cast, units], 11, LICHEN))
		hb.add_child(vb)
		topright.add_child(pill)
	for b in _head_buttons():
		b.custom_minimum_size = Vector2(44, 40)
		b.add_theme_font_size_override("font_size", 14)
		topright.add_child(b)
	topright.reset_size()


# ---- the bottom ----

func _build_dock() -> void:
	for c in dock.get_children():
		dock.remove_child(c)
		c.queue_free()
	_dock_box = null
	_dock_pile = null
	if g.over >= 0:
		_dock_box = _a_panel(func(b): _game_over(b), 560.0)
	elif busy or g.current != 0:
		_dock_box = _a_bar(g.current, String(g.play.get("card", "")))
	elif not g.volley.is_empty():
		_dock_box = _a_panel(func(b):
			if g.is_volc_hex(g.volley[0]):
				var vv: Dictionary = g.volc_levels()[g.volc_lv(0) - 1]
				_note_box(b, "[img=30]res://art/terrain/castle_dinos.png[/img] Your volcano is erupting: %d lava bombs for one enemy hex %s. Tap a hex ringed in red to aim it." % [int(vv.dice), "anywhere on the map" if int(vv.reach) >= 99 else "within %d hexes" % int(vv.reach)], GOLD)
			else:
				_note_box(b, "%s Your trebuchet is ready. Tap a hex ringed in red next to it to fire." % _img("advance", 22), GOLD)
			_battle_box(b), 620.0)
	elif not info_unit.is_empty() and g.cur_action() == "recruit" and _sel_mine():
		_dock_box = _a_panel(func(b): _info_card(b), 840.0)
	elif g.play.is_empty():
		_dock_box = _a_hand()
		_dock_pile = _a_pile()
	else:
		_dock_box = _a_bar(0, String(g.play.card))
	if _dock_box != null:
		dock.add_child(_dock_box)
		_dock_box.minimum_size_changed.connect(func(): _layout_board.call_deferred())   # (wrapped text settles after a frame)
	if _dock_pile != null:
		dock.add_child(_dock_pile)


## Something the old column showed (the game's end, a unit's card...), in a wood panel along the bottom.
func _a_panel(fill: Callable, w: float) -> Control:
	var p := PanelContainer.new()
	p.add_theme_stylebox_override("panel", _a_wood(14, 12))
	p.custom_minimum_size.x = minf(w, size.x - 40.0)
	var vb := VBoxContainer.new()
	vb.add_theme_constant_override("separation", 8)
	p.add_child(vb)
	fill.call(vb)
	return p


## One card in your hand: round picture, name, its 3 actions. Tap it to lift it and show "Play this card".
func _a_hand_card(cid: String) -> Control:
	var card: Dictionary = g.card_of(0, cid)
	var up: bool = preview == cid
	var due: bool = g.upgrade_due(0, cid)
	var b := Button.new()
	b.theme_type_variation = "CardDue" if (due or up) else "CardButton"
	b.focus_mode = Control.FOCUS_NONE
	b.mouse_default_cursor_shape = Control.CURSOR_POINTING_HAND
	b.custom_minimum_size = Vector2(236, 0)
	var m := MarginContainer.new()
	for k in ["margin_left", "margin_right", "margin_top", "margin_bottom"]:
		m.add_theme_constant_override(k, 14)
	m.mouse_filter = Control.MOUSE_FILTER_IGNORE
	m.set_anchors_preset(Control.PRESET_FULL_RECT)
	b.add_child(m)
	var vb := VBoxContainer.new()
	vb.add_theme_constant_override("separation", 6)
	vb.mouse_filter = Control.MOUSE_FILTER_IGNORE
	m.add_child(vb)
	var head := HBoxContainer.new()
	head.add_theme_constant_override("separation", 10)
	head.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var art: String = String(GameData.factions[g.players[0].faction].get("card_art", {}).get(cid, ""))
	head.add_child(_a_round(art, 50.0))
	var nm := _a_head_font(_label(String(card.name), 16, BONE, true), 16)
	nm.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	nm.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	nm.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	nm.custom_minimum_size.x = 120
	head.add_child(nm)
	vb.add_child(head)
	var icons: Array = []
	for s in card.actions.size():
		var a: String = card.actions[s]
		var rp := PanelContainer.new()
		rp.add_theme_stylebox_override("panel", _a_inset(false))
		rp.mouse_filter = Control.MOUSE_FILTER_IGNORE
		var row := HBoxContainer.new()
		row.add_theme_constant_override("separation", 8)
		row.mouse_filter = Control.MOUSE_FILTER_IGNORE
		var ic: TextureButton = _act_icon(0, cid, s, 28)
		icons.append(ic)
		row.add_child(ic)
		var r := _rich(String(ACTION_NAMES[a]) + _trophies(g.lvl_of(0, cid, s)), 15)
		r.size_flags_vertical = Control.SIZE_SHRINK_CENTER
		r.autowrap_mode = TextServer.AUTOWRAP_OFF
		r.fit_content = true
		r.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		r.mouse_filter = Control.MOUSE_FILTER_IGNORE
		row.add_child(r)
		rp.add_child(row)
		vb.add_child(rp)
	if due:
		vb.add_child(_label("▲ Playing it now upgrades an action", 12, GOLD))
	if up:   # lifted: play it
		var play := _button("Play this card", func(): _play(cid), true)
		play.custom_minimum_size.y = 40
		play.add_theme_font_size_override("font_size", 17)
		vb.add_child(play)
	_ignore_mouse(m)
	for ic in icons:   # the action icons still take taps: they open the action's explanation
		ic.mouse_filter = Control.MOUSE_FILTER_STOP
	if up:
		(vb.get_child(vb.get_child_count() - 1) as Control).mouse_filter = Control.MOUSE_FILTER_STOP
	b.pressed.connect(func():
		preview = "" if preview == cid else cid
		sel = -1
		refresh())
	m.resized.connect(func(): b.custom_minimum_size.y = m.get_combined_minimum_size().y)
	b.custom_minimum_size.y = m.get_combined_minimum_size().y
	return b


func _a_hand() -> Control:
	var hb := HBoxContainer.new()
	hb.add_theme_constant_override("separation", 18)
	hb.alignment = BoxContainer.ALIGNMENT_CENTER
	hb.mouse_filter = Control.MOUSE_FILTER_IGNORE
	for cid in g.players[0].hand:
		var c: String = String(cid)
		var wrap := MarginContainer.new()
		wrap.add_theme_constant_override("margin_bottom", 18 if preview == c else 0)
		wrap.size_flags_vertical = Control.SIZE_SHRINK_END
		wrap.mouse_filter = Control.MOUSE_FILTER_IGNORE
		wrap.add_child(_a_hand_card(c))
		hb.add_child(wrap)
	return hb


## The reserve pile and the once-a-game Swap, bottom-right.
func _a_pile() -> Control:
	var vb := VBoxContainer.new()
	vb.add_theme_constant_override("separation", 8)
	vb.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var pile := PanelContainer.new()
	pile.add_theme_stylebox_override("panel", _a_wood(12, 10))
	pile.custom_minimum_size = Vector2(78, 84)
	pile.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	var names: Array = []
	for cid in g.players[0].reserve:
		names.append(String(g.card_of(0, cid).name))
	pile.tooltip_text = "In reserve: " + ", ".join(names)
	var pv := VBoxContainer.new()
	pv.alignment = BoxContainer.ALIGNMENT_CENTER
	pv.add_theme_constant_override("separation", -2)
	pv.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var n := _a_head_font(_label(str(g.players[0].reserve.size()), 24, BONE, true), 24)
	n.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	pv.add_child(n)
	var l := _label("in reserve", 11, LICHEN)
	l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	pv.add_child(l)
	pile.add_child(pv)
	vb.add_child(pile)
	if g.can_swap(0) and not busy:
		var sw := _plate_button("⇄ Swap a card", func(): _open_swap(), "iron", false, 13, 10, 5)
		vb.add_child(sw)
	return vb


func _a_next_text() -> String:
	var last: bool = g.last_step_now()
	var t: String = "End turn" if last else "Next action"
	if g.rg_due(0):
		t = "Next: move units"
	elif g.rg_on():
		t = "Done, end turn" if last else "Done, next action"
	elif g.regrouping():
		t = "Done regrouping"
	elif g.fx_on() and String(g.play.fx.ph) == "pick" and g.play.fx.done.size() < int(g.play.fx.n):
		t = "Skip: end turn" if last else "Skip"
	return t


## The bar along the bottom while a card is played: yours (with its notes, buttons, Undo and Next) or the rival's (in
## its colour, with what it just did).
func _a_bar(pid: int, cid: String) -> Control:
	var p := PanelContainer.new()
	p.add_theme_stylebox_override("panel", _a_wood(14, 10))
	p.custom_minimum_size.x = minf(1030.0, size.x - 40.0)
	var vb := VBoxContainer.new()
	vb.add_theme_constant_override("separation", 8)
	p.add_child(vb)
	var row := HBoxContainer.new()
	row.add_theme_constant_override("separation", 10)
	vb.add_child(row)
	var col: Color = GOLD if pid == 0 else _a_col(pid).lightened(0.3)
	if cid == "":
		row.add_child(_label("The %s are choosing a card…" % String(g.players[pid].name), 17, col, true))
		return p
	var card: Dictionary = g.card_of(pid, cid)
	var head := HBoxContainer.new()
	head.add_theme_constant_override("separation", 10)
	var art: String = String(GameData.factions[g.players[pid].faction].get("card_art", {}).get(cid, ""))
	head.add_child(_a_round(art, 46.0, GOLD2 if pid == 0 else _a_col(pid)))
	var hv := VBoxContainer.new()
	hv.add_theme_constant_override("separation", -2)
	hv.alignment = BoxContainer.ALIGNMENT_CENTER
	hv.add_child(_label("PLAYING" if pid == 0 else ("%s' CARD" % String(g.players[pid].name).to_upper()), 11, col))
	hv.add_child(_a_head_font(_label(String(card.name), 17, BONE, true), 17))
	hv.custom_minimum_size.x = 150
	head.add_child(hv)
	row.add_child(head)
	var step: int = int(g.play.get("step", 0))
	for s in card.actions.size():
		var a: String = card.actions[s]
		var on: bool = s == step
		var done: bool = s < step
		var chip := PanelContainer.new()
		chip.add_theme_stylebox_override("panel", _a_inset(on, col, done))
		chip.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		var ch := HBoxContainer.new()
		ch.add_theme_constant_override("separation", 8)
		ch.add_child(_act_icon(pid, cid, s, 26))
		var r := _rich(("[b]%s[/b]" % ACTION_NAMES[a]) + _trophies(g.lvl_of(pid, cid, s)), 15)
		r.autowrap_mode = TextServer.AUTOWRAP_OFF
		r.fit_content = true
		r.size_flags_vertical = Control.SIZE_SHRINK_CENTER
		r.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		ch.add_child(r)
		chip.add_child(ch)
		chip.modulate = Color(1, 1, 1, 0.5) if done else Color.WHITE
		row.add_child(chip)
	if pid == 0:
		if not undo_stack.is_empty():
			var ub := _button("↶ Undo", func(): _undo())
			ub.custom_minimum_size = Vector2(80, 40)
			ub.size_flags_vertical = Control.SIZE_SHRINK_CENTER
			row.add_child(ub)
		var nb := _button(_a_next_text(), func(): _next_action(), true)
		nb.custom_minimum_size = Vector2(130, 42)
		nb.add_theme_font_size_override("font_size", 16)
		nb.size_flags_vertical = Control.SIZE_SHRINK_CENTER
		row.add_child(nb)
		# the step's notes and buttons, under the steps
		var under := VBoxContainer.new()
		under.add_theme_constant_override("separation", 6)
		if not notes.is_empty():
			var nbx := VBoxContainer.new()
			for n in notes:
				nbx.add_child(_rich(n, 14))
			under.add_child(nbx)
		var controls := VBoxContainer.new()
		controls.add_theme_constant_override("separation", 6)
		under.add_child(controls)
		_action_controls(controls)
		_battle_box(under)
		if controls.get_child_count() == 0:
			controls.queue_free()
		if under.get_child_count() > 0:
			vb.add_child(under)
		else:
			under.queue_free()
	else:
		var line: String = String(g.log_lines[0]) if not g.log_lines.is_empty() else ""
		if line != "":
			vb.add_child(_label(line, 14, LICHEN))
		_battle_box(vb)
	return p


## Places the bars: the top bar top-left, the rivals and buttons top-right, the bottom in the middle, and fits the map
## between them.
func _layout_a() -> void:
	var W: float = size.x
	var H: float = size.y
	topbar.reset_size()
	topbar.size = topbar.get_combined_minimum_size()
	topbar.position = Vector2(12, 10)
	topright.reset_size()
	topright.size = topright.get_combined_minimum_size()
	topright.position = Vector2(W - topright.size.x - 12, 10)
	_a_top = maxf(topbar.position.y + topbar.size.y, topright.position.y + topright.size.y) + 8.0
	_a_bot = 10.0
	if _dock_box != null and is_instance_valid(_dock_box):
		var bs: Vector2 = _dock_box.get_combined_minimum_size()
		_dock_box.size = bs
		var lift: float = 0.0
		_dock_box.position = Vector2(roundf((W - bs.x) / 2.0), roundf(H - bs.y - 10.0 - lift))
		_a_bot = bs.y + 18.0
	if _dock_pile != null and is_instance_valid(_dock_pile):
		var ps: Vector2 = _dock_pile.get_combined_minimum_size()
		_dock_pile.size = ps
		_dock_pile.position = Vector2(W - ps.x - 14.0, H - ps.y - 10.0)
	var fit := Rect2(10, _a_top, W - 20.0, maxf(120.0, H - _a_top - _a_bot))
	var v: Array = board.fit_view(fit, 0.0)
	bub_area = Rect2(0, _a_top, W, maxf(80.0, H - _a_top - _a_bot))
	hexinfo.position = Vector2(12, _a_top + 2.0)
	board.set_base(float(v[0]), Vector2(v[1]))
'''
open(R + M, 'w', encoding='utf8').write(t + '\n')

# ---------- board: pill-shaped troop counts ----------
B = 'scripts/ui/board_view.gd'
edit(B, [
    ('''		var w2: float = maxf(hh, 3.6 + label.length() * 4.3)''', '''		var w2: float = maxf(hh * 1.5, 6.0 + label.length() * 4.3)   # a pill (the new look, 2026-12-20)'''),
    ('''		draw_rect(r2.grow(0.5 * u), Color(OUTLINE, alpha))
		draw_rect(r2, fill)
		draw_rect(Rect2(r2.position + Vector2(0.8, 0.8) * u, Vector2(w2 - 1.6, 1.0) * u), Color(1, 1, 1, 0.35 * alpha))''',
     '''		var pill := StyleBoxFlat.new()
		pill.bg_color = fill
		pill.border_color = Color(OUTLINE, alpha)
		pill.set_border_width_all(maxi(1, int(0.6 * u)))
		pill.set_corner_radius_all(int(hh / 2.0 * u + 0.6 * u))
		pill.anti_aliasing = true
		pill.expand_margin_left = 0.5 * u
		pill.expand_margin_right = 0.5 * u
		pill.expand_margin_top = 0.5 * u
		pill.expand_margin_bottom = 0.5 * u
		draw_style_box(pill, r2)
		var shine := StyleBoxFlat.new()
		shine.bg_color = Color(1, 1, 1, 0.22 * alpha)
		shine.set_corner_radius_all(int(hh / 2.0 * u))
		draw_style_box(shine, Rect2(r2.position + Vector2(1.6, 0.9) * u, Vector2(w2 - 3.2, 1.6) * u))'''),
])
print('look A ok')
