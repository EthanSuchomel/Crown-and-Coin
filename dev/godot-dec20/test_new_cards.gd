## The new cards' upgrades (Ethan, 2026-11-24; the browser's NU_UPS). Every faction plays the same five cards, and
## the upgrades go by the card's place in the deck. The same checks as the browser's dev/card-upgrades-v2/checks.js.
func _nu_setup(f: String, o: String = "") -> GameState:
	var g := GameState.new()
	g.new_game(f, [], o if o != "" else ("robots" if f == "dinos" else "dinos"))
	g.current = 0
	for p in g.players:
		p.ai = false
	return g


func _nu_play(g: GameState, n: int, a: String, lv: int) -> void:
	var c: Dictionary = g.faction_of(0).cards[n - 1]
	var i: int = (c.actions as Array).find(a)
	var u: Array = [0, 0, 0]
	u[i] = lv
	g.players[0].up[String(c.id)] = u
	g.play = {"card": String(c.id), "step": i, "moves": 0, "free_bk": false, "al_bought": 0, "al_free": 0}


func _nu_troops(g: GameState, pid: int) -> int:
	var n: int = 0
	for t in g.tiles:
		if int(t.owner) == pid:
			n += int(t.troops)
	return n


func _test_new_cards() -> void:
	check("new cards: card upgrades are on, with the new cards' own", GameState.ups_on() and GameState.new_ups())
	# ----- card 1 Move -----
	var g := _nu_setup("dinos")
	_nu_play(g, 1, "move", 1)
	check("new cards: C1 Move L1, 3 moves", g.moves_limit(0) == 3, str(g.moves_limit(0)))
	var h: int = g.homes[0]
	var two: Array = g.move_targets(h, g.cur_lvl()).filter(func(j): return HexGrid.distance(h, j) == 2 and int(g.tiles[j].owner) == -1)
	check("new cards: C1 Move L1, can reach an empty hex 2 away", two.size() > 0, str(two.size()))
	if not two.is_empty():
		var r: Dictionary = g.execute_move(h, int(two[0]), {"galli": 1}, g.cur_lvl())
		check("new cards: C1 Move L1, Long March claims both hexes", r.has("mid") and int(g.tiles[int(r.mid)].owner) == 0 and int(g.tiles[int(two[0])].owner) == 0, str(r.get("mid", -1)))
	_nu_play(g, 1, "move", 2)
	check("new cards: C1 Move L2, Climb", g.cur_lvl() == 1)
	_nu_play(g, 1, "move", 3)
	check("new cards: C1 Move L3, 4 moves", g.moves_limit(0) == 4, str(g.moves_limit(0)))
	g.play.moves = 3
	check("new cards: C1 Move L3, the last move must attack (Charge)", g.charge_only(0))
	# ----- card 1 Build -----
	g = _nu_setup("dinos")
	var home: Dictionary = g.tiles[g.homes[0]]
	_nu_play(g, 1, "build", 3)
	g.players[0].gold = 0
	var m0: int = g.mat_of(0)
	g.nu_action_start(0)
	check("new cards: C1 Build L3, Supplies +3 materials", g.mat_of(0) == m0 + 3, str(g.mat_of(0) - m0))
	check("new cards: C1 Build L1, the first market is free", g.build_cost("market", home) == 0)
	check("new cards: C1 Build L2, the first barracks is free", g.build_cost("barracks", home) == 0)
	g.nu_built(0, "market", 0)
	check("new cards: C1 Build L1, then markets cost again", g.build_cost("market", home) > 0, str(g.build_cost("market", home)))
	# ----- card 1 Advancements -----
	g = _nu_setup("dinos")
	var pl: Dictionary = g.players[0]
	_nu_play(g, 1, "advance", 1)
	var g0: int = int(pl.gold)
	var mm: int = g.mat_of(0)
	g.nu_action_start(0)
	check("new cards: C1 Adv L1, +2 materials", g.mat_of(0) - mm == 2 and int(pl.gold) == g0)
	_nu_play(g, 1, "advance", 2)
	g0 = int(pl.gold)
	mm = g.mat_of(0)
	g.nu_action_start(0)
	check("new cards: C1 Adv L2, +2 materials and +5 gold", g.mat_of(0) - mm == 2 and int(pl.gold) - g0 == 5)
	_nu_play(g, 1, "advance", 3)
	g0 = int(pl.gold)
	mm = g.mat_of(0)
	g.nu_action_start(0)
	check("new cards: C1 Adv L3, +4 materials and +10 gold", g.mat_of(0) - mm == 4 and int(pl.gold) - g0 == 10)
	# ----- card 2 Build -----
	g = _nu_setup("dinos")
	home = g.tiles[g.homes[0]]
	pl = g.players[0]
	_nu_play(g, 2, "build", 2)
	var base: int = int(GameData.rules.buildings.cost_by_level.market[0])
	var bb: int = int(GameData.rules.buildings.cost_by_level.barracks[0])
	check("new cards: C2 Build L1, markets 1 gold less", g.build_cost("market", home) == base - 1, "%d vs %d" % [g.build_cost("market", home), base])
	check("new cards: C2 Build L2, barracks 1 material less", g.build_cost("barracks", home) == bb - 1, "%d vs %d" % [g.build_cost("barracks", home), bb])
	_nu_play(g, 2, "build", 3)
	home.market = 2
	g0 = int(pl.gold)
	g.nu_action_end(0)
	check("new cards: C2 Build L3, Market Day pays 1 a market", int(pl.gold) - g0 == 2, str(int(pl.gold) - g0))
	# ----- card 2 Advancements -----
	g = _nu_setup("dinos")
	pl = g.players[0]
	_nu_play(g, 2, "advance", 1)
	var cl: Array[int] = g.nu_claimable(0)
	check("new cards: C2 Adv L1, hexes to claim", cl.size() > 0, str(cl.size()))
	check("new cards: C2 Adv L1, Border Claim", g.nu_claim(0, cl[0]) and int(g.tiles[cl[0]].owner) == 0)
	check("new cards: C2 Adv L1, only once an action", not g.nu_claim(0, g.nu_claimable(0)[0]))
	_nu_play(g, 2, "advance", 2)
	g0 = int(pl.gold)
	check("new cards: C2 Adv L2, Early Harvest pays now", g.nu_early(0) and int(pl.gold) > g0, str(int(pl.gold) - g0))
	g.turn += 1
	g.play = {"card": String(g.faction_of(0).cards[3].id), "step": 0, "moves": 0}
	g0 = int(pl.gold)
	g._resolve_instant("harvest")
	check("new cards: C2 Adv L2, the next Harvest gives nothing", int(pl.gold) == g0, str(int(pl.gold) - g0))
	g0 = int(pl.gold)
	g._resolve_instant("harvest")
	check("new cards: C2 Adv L2, the one after pays again", int(pl.gold) > g0)
	_nu_play(g, 2, "advance", 3)
	var tb: Dictionary = {}
	for t in g.tiles:
		if int(t.owner) == 0 and not t.castle:
			tb = t
			break
	tb.barracks = 1
	tb.bk = 0
	pl.mat = 0
	check("new cards: C2 Adv L3, a free barracks upgrade", g.upgrade_barracks(int(tb.id)) and int(tb.bk) == 1)
	# ----- card 2 Recruit -----
	for f in ["dinos", "robots", "mammals", "mythical"]:
		g = _nu_setup(f)
		home = g.tiles[g.homes[0]]
		var tt: Dictionary = {}
		for t in g.tiles:
			if int(t.owner) == -1 and t.terrain == "plain" and not t.castle:
				tt = t
				break
		tt.owner = 0
		tt.barracks = 1
		tt.army = {}
		tt.ready = {}
		g.sync_tile(tt)
		_nu_play(g, 2, "recruit", 3)
		var n0: int = int(home.troops)
		var nt: int = int(tt.troops)
		g.nu_action_start(0)
		check("new cards: C2 Recruit L3 (%s), home +basic%s" % [f, " +Griffin" if f == "mythical" else ""], int(home.troops) - n0 == (2 if f == "mythical" else 1), str(int(home.troops) - n0))
		var ok_b: bool = int(tt.troops) == nt if f == "mythical" else (int(tt.army.get(String(GameState.NU_SET[f]), 0)) == 1 and int(tt.army.get(g.basic_of(0), 0)) == 1)
		check("new cards: C2 Recruit L3 (%s), barracks units" % f, ok_b, str(tt.army))
	# ----- card 3 Recruit -----
	for lv in [1, 2, 3]:
		g = _nu_setup("robots")
		_nu_play(g, 3, "recruit", lv)
		var b0: int = int(g.tiles[g.homes[0]].army.get("brawler", 0))
		g.nu_action_start(0)
		check("new cards: C3 Recruit L%d, %d Brawlers at home" % [lv, int(GameState.NU_MUSTER[lv])], int(g.tiles[g.homes[0]].army.get("brawler", 0)) - b0 == int(GameState.NU_MUSTER[lv]))
	# ----- card 3 Fortify: the home castle's regroup reach -----
	g = _nu_setup("dinos")
	var seen: Dictionary = {g.homes[0]: true}
	var fr: Array = [g.homes[0]]
	for d in 5:
		var nx: Array = []
		for c in fr:
			for n in HexGrid.neighbors(c):
				if not seen.has(n) and g.tiles[n].terrain == "plain":
					seen[n] = true
					nx.append(n)
					g.tiles[n].owner = 0
		fr = nx
	var reach: Array = []
	for lv in [0, 1, 2]:
		_nu_play(g, 3, "fortify", lv)
		g.fx_begin(0)
		reach.append(g.move_targets(g.homes[0], 0).size())
	check("new cards: C3 Fortify, the home castle's reach grows (2, 3, all)", int(reach[0]) < int(reach[1]) and int(reach[1]) < int(reach[2]), str(reach))
	# ----- card 3 Move: Sneak Attack, Volley -----
	g = _nu_setup("robots", "dinos")
	_nu_play(g, 3, "move", 2)
	check("new cards: C3 Move L2, Sneak Attack", bool(g.atk_opts(0, 0, 0, 1).surprise))
	_nu_play(g, 3, "move", 3)
	check("new cards: C3 Move L3, Volley", bool(g.atk_opts(0, 0, 0, 1).get("volley", false)))
	var fb0: Dictionary = CombatRules.fight({"rarch": 12}, {"galli": 10}, {"avg": true})
	var fb1: Dictionary = CombatRules.fight({"rarch": 12}, {"galli": 10}, {"avg": true, "volley": true})
	check("new cards: C3 Move L3, a volley helps the shooters", CombatRules.count(fb1.att_lost) <= CombatRules.count(fb0.att_lost), "%d vs %d lost" % [CombatRules.count(fb1.att_lost), CombatRules.count(fb0.att_lost)])
	# ----- card 4 Harvest -----
	g = _nu_setup("dinos")
	pl = g.players[0]
	var hx: int = int(g.income_of(0).hexes)
	_nu_play(g, 4, "harvest", 3)
	g0 = int(pl.gold)
	mm = g.mat_of(0)
	g._resolve_instant("harvest")
	var plain: int = roundi(float(Economy.harvest_gold(g.mods_of(0), 0, hx, false)) * g.gold_mult(0))
	check("new cards: C4 Harvest L3, 2 gold a hex and Quarry", int(pl.gold) - g0 == plain + 2 * hx and g.mat_of(0) - mm == hx / 3, "%d = %d + 2 x %d" % [int(pl.gold) - g0, plain, hx])
	g = _nu_setup("mythical")
	var c4: String = String(g.faction_of(0).cards[3].id)
	var i0: int = int(g.income_of(0).total)
	g.players[0].up[c4] = [1, 0, 0]
	var i1: int = int(g.income_of(0).total)
	g.players[0].up[c4] = [2, 0, 0]
	var i2: int = int(g.income_of(0).total)
	check("new cards: C4 Harvest (Mythical), castle magic +1, then +3", i1 - i0 == 1 and i2 - i0 == 3, "%d %d %d" % [i0, i1, i2])
	# ----- card 4 Build -----
	g = _nu_setup("dinos")
	pl = g.players[0]
	_nu_play(g, 4, "build", 3)
	g0 = int(pl.gold)
	mm = g.mat_of(0)
	g.nu_action_start(0)
	check("new cards: C4 Build L2+L3, +3 materials and +10 gold", g.mat_of(0) - mm == 3 and int(pl.gold) - g0 == 10)
	var ta: Dictionary = {}
	var tj: int = -1
	for t in g.tiles:
		if int(t.owner) != -1 or t.terrain != "plain" or t.castle:
			continue
		for j in HexGrid.neighbors(int(t.id)):
			if g.tiles[j].terrain == "plain" and not g.tiles[j].castle and int(g.tiles[j].owner) == -1:
				tj = j
				break
		if tj >= 0:
			ta = t
			break
	ta.owner = 0
	ta.market = 1
	g.tiles[tj].owner = 0
	check("new cards: C4 Build L1, Relocate a market", g.nu_move_b(0, int(ta.id), "market", tj) and int(g.tiles[tj].market) == 1 and int(ta.market) == 0)
	# ----- card 4 Advancements -----
	g = _nu_setup("dinos")
	check("new cards: C4 Adv, without Scouts no units shown", not g.nu_see(0))
	_nu_play(g, 4, "advance", 3)
	check("new cards: C4 Adv L1, Scouts", g.nu_see(0))
	var own: Dictionary = g.tiles[g.homes[0]]
	check("new cards: C4 Adv L2, Rally Cry", g.nu_buff(0, int(own.id)) and g.buff_on(own))
	var foe: Dictionary = g.tiles[g.homes[1]]
	check("new cards: C4 Adv L3, Freeze", g.nu_freeze(0, int(foe.id)) and int(foe.frz) == 2)
	g.play = {}
	g.current = 1
	g.begin_turn()
	var rd: int = 0
	for k in foe.ready:
		rd += int(foe.ready[k])
	check("new cards: C4 Adv L3, a frozen army can't move", rd == 0 and int(foe.frz) == 1, "%d ready, %d turns" % [rd, int(foe.frz)])
	# ----- card 5 -----
	g = _nu_setup("dinos")
	var hm: int = g.homes[0]
	var e: int = -1
	var en: int = -1
	for j in HexGrid.neighbors(hm):
		if g.tiles[j].terrain == "plain" and not g.tiles[j].castle and int(g.tiles[j].owner) == -1:
			if e < 0:
				e = j
			elif en < 0:
				en = j
	g.tiles[en].owner = 1   # an enemy hex next to the home castle: it's on the border
	_nu_play(g, 5, "fortify", 3)
	var n0b: int = _nu_troops(g, 0)
	g.fx_begin(0)   # Border Wall
	var n1b: int = _nu_troops(g, 0)
	check("new cards: C5 Fortify L3, Border Wall: 2 on each border hex", n1b > n0b and (n1b - n0b) % 2 == 0, str(n1b - n0b))
	check("new cards: C5 Fortify L1, Outpost: a regroup can claim an empty hex", g.move_targets(hm, 0).has(e))
	g = _nu_setup("dinos")
	_nu_play(g, 5, "harvest", 3)
	mm = g.mat_of(0)
	g._resolve_instant("harvest")
	check("new cards: C5 Harvest L3, +10 materials", g.mat_of(0) - mm == 10, str(g.mat_of(0) - mm))
	g = _nu_setup("dinos")
	var cs: Dictionary = {}
	for t in g.tiles:
		if t.castle and int(t.owner) == -1:
			cs = t
			break
	cs.owner = 0
	var a0: int = int(g.income_of(0).total)
	g.players[0].up = {String(g.faction_of(0).cards[4].id): [0, 0, 3]}
	check("new cards: C5 Adv L3, Castle Vaults +20 gold a captured castle", int(g.income_of(0).total) - a0 == 20, str(int(g.income_of(0).total) - a0))
	# ----- the Mythical's cheaper units -----
	g = _nu_setup("mythical")
	var mt: Dictionary = g.tiles[g.homes[0]]
	var mg0: int = g.mage_price(0)
	var mn0: int = g.conv_price(mt, "minotaur")
	var gr0: int = g.conv_price(mt, "griffin")
	g.players[0].up = {String(g.faction_of(0).cards[1].id): [3, 0, 0]}
	check("new cards: Mythical card 2 Build makes Minotaurs, Griffins and Mages 1 magic cheaper", g.conv_price(mt, "minotaur") == mn0 - 1 and g.conv_price(mt, "griffin") == gr0 - 1 and g.mage_price(0) == mg0 - 1)
	# ----- texts -----
	var texts: bool = true
	for f in ["dinos", "robots", "mammals", "mythical"]:
		for c in GameData.factions[f].cards:
			for a in c.actions:
				if g.dcard(String(c.id), a).size() != 3:
					texts = false
	check("new cards: 3 upgrade texts for every action of every card", texts)
	g = _nu_setup("mythical")
	var c1: String = String(g.faction_of(0).cards[0].id)
	g.players[0].favor = {c1: 1}
	check("new cards: Mythical cards earn upgrades", g.upgrade_due(0, c1))
	# ----- the computer plays every faction with every card fully upgraded -----
	for f in ["dinos", "robots", "mammals", "mythical"]:
		var ga := GameState.new()
		ga.new_game(f, [], "mammals" if f == "dinos" else "dinos")
		ga.players[0].ai = true
		ga.begin_turn()
		var turns: int = 0
		while turns < 100 and ga.over < 0:
			if turns == 16:
				for c in GameData.factions[f].cards:
					ga.players[0].up[String(c.id)] = [3, 3, 3]
			AIPlayer.take_turn(ga)
			turns += 1
		check("new cards: the computer plays fully upgraded %s cards" % f, turns > 16, "%d turns" % turns)
		print("      upgraded %s computer: %d turns, winner %d, hexes %d" % [f, turns, ga.over, ga.tiles.filter(func(t): return int(t.owner) == 0).size()])
