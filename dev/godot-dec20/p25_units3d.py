"""Godot arena: the 3D-rendered unit sheets (browser 2026-12-09 .. 2026-12-20; dino-3d-in-games.md, robots-3d-in-games.md,
mammals-mythical-3d-in-games.md). Every Dinosaur, the Brawler, Archer, Knight, Longbow and Laser Tank, the six Mammals
and the five Mythical units fight with their 3D-rendered sheets (the Drone and Gunship stay drawn, as in the browser).
- arena_battle.gd: TYPES take the browser's numbers for these units (picture size and place, frames, walk stride,
  attack steps, muzzles, mouth, staff...); art_pt() (the browser's artPt) puts shots, the Mage's lightning, the Dragon's
  breath, the trumpet rings and the Laser Tank's cannon on the new pictures; the Archer fires from the arm that punches
  out; the Griffin's bite and claw take turns; the Dragon's breath frames play for 1 s after each breath.
- arena_view.gd: the sheets (art/arena3d/s3_*.webp, rows of at most 8192 px) and the browser's frame choice for each
  unit (walk by distance walked, attack steps, Rhino Charge gallop, War Trumpet, Griffin and Dragon sheets for hover,
  soar, walk, bite, claw, air claw, breath and swipe); shadows and stun stars where the browser puts them.
Usage: python3 p25_units3d.py GODOT_FOLDER BROWSER_TYPES_JSON UNITS3D_JSON GODOT_TYPES_JSON
(the TYPES JSONs: the browser arena.html's TYPES and Godot's ArenaBattle.TYPES, dumped with JSON.stringify)"""
import sys, json, re
R = sys.argv[1].rstrip('/') + '/'
BT = json.load(open(sys.argv[2]))
U3 = json.load(open(sys.argv[3]))

# frame sizes of the sheets (dev/godot-dec20/art3d.py)
FS = {'galli': ('pachy', 428, 202), 'dilo': ('dilo', 428, 161), 'mega': ('mega', 428, 185), 'bow': ('trike', 432, 226),
      'quetz': ('stego', 432, 277), 'alamo': ('alamo', 428, 240), 'ptero': ('ptero', 450, 370),
      'robot': ('brawler', 172, 210), 'rarch': ('archer', 234, 258), 'rknight': ('knight', 284, 276),
      'rlong': ('longbow', 270, 230), 'rtank': ('ltank', 452, 289),
      'ape': ('ape', 162, 153), 'porc': ('porc', 150, 121), 'rhino': ('rhino', 304, 174), 'eleph': ('eleph', 470, 288),
      'bat': ('bat', 216, 143), 'gbat': ('gbat', 304, 288), 'minion': ('minion', 82, 75), 'mage': ('mage', 148, 133),
      'mage0': ('mage', 148, 133), 'mage1': ('mage', 148, 133), 'mage2': ('mage', 148, 133), 'mage3': ('mage', 148, 133),
      'minotaur': ('minotaur', 230, 278), 'griffin': ('griffin', 482, 384), 'dragon': ('dragon', 530, 426)}
# the old drawn robots' picture shape (fw, fh): their shadow and stun stars stay on the old field spot
OLD_ROBOT = {'robot': (166, 158), 'rarch': (144, 154), 'rknight': (258, 243), 'rlong': (216, 187), 'rtank': (330, 204)}
COPY = ['artW', 'artDx', 'artAR', 'artDrop', 'ratio', 'aimFrac', 'sheet', 'runFrames', 'runCycle', 'atkFrames', 'atk2Frames',
        'atkSteps', 'stride', 'bob', 'bobRate', 'lungeFwd', 'lungeDur', 'strikeAt', 'shotAt', 'staff', 'staffRest', 'mouth',
        'mouthLand', 'muzzle', 'pivot', 'cannonN', 'glowX', 'ring', 'trumpetFrames', 'chgFrames', 'chgN', 'chgStride',
        'flapSheet', 'flapN', 'sheets3', 'walkSheet', 'noRecoil']


def edit(f, pairs):
    t = open(R + f, encoding='utf8').read()
    for a, b, *n in pairs:
        n = n[0] if n else 1
        assert t.count(a) == n, (f, t.count(a), a[:100])
        t = t.replace(a, b)
    open(R + f, 'w', encoding='utf8').write(t)


# ---------------- arena_battle.gd: TYPES ----------------
A = 'scripts/arena/arena_battle.gd'
t = open(R + A, encoding='utf8').read()
GT = json.loads(open(sys.argv[4]).read()) if len(sys.argv) > 4 else None   # (Godot's own TYPES, as JSON, for the merge)
for key, (name, fw, fh) in FS.items():
    m = re.search(r'\n\t"' + key + r'": \{', t)
    assert m, key
    i = m.start() + 1
    j = t.index('{', i)
    d = 0
    for p in range(j, len(t)):
        if t[p] == '{':
            d += 1
        elif t[p] == '}':
            d -= 1
            if d == 0:
                break
    old = GT[key]
    new = dict(old)
    b = BT[key]
    for k in COPY:
        if k in b:
            new[k] = b[k]
    if 'gun' in b:   # Godot keeps the muzzles as a list; the Archer's arms take turns
        new['gun'] = b['gun']['muzzles']
        if b['gun'].get('alt'):
            new['gunAlt'] = True
    for k in ('legs', 'sheetRows'):
        new.pop(k, None)
    new['art'] = 's3_' + name
    new['fsize'] = [fw, fh]
    u = U3.get('mage' if key.startswith('mage') else key)
    if u:
        new['shadow3'] = u['shadow']
        new['stun3'] = u['stun']
        if 'mouthMean' in u:   # the Dragon's fire-run flame starts at its mouth
            new['blow3'] = [u['mouthMean'][0], u['mouthMean'][1], 0.859 * 1.06 * 21.35 / u['artW']]
    if key in OLD_ROBOT:
        ow, oh = OLD_ROBOT[key]
        new['shadowBox'] = round(float(old['w']) * oh / ow, 4)
    if key == 'rtank':
        new['cannon3'] = 's3_ltankc'
    t = t[:i] + '"' + key + '": ' + json.dumps(new, ensure_ascii=False) + t[p + 1:]
open(R + A, 'w', encoding='utf8').write(t)

edit(A, [
    ('''	var alt2: bool = false          # Palaeoloxodon: stomp, then head swing, in turn''',
     '''	var alt2: bool = false          # Palaeoloxodon: stomp, then head swing, in turn (3D Griffin: bite, then claw)
	var breath_at: float = -9.0     # 3D Dragon: when it last breathed fire (its breath frames play for 1 s)'''),
    ('''				if T.has("atk2Frames"):
					f.alt2 = not f.alt2''', '''				if T.has("atk2Frames") or T.has("sheets3"):
					f.alt2 = not f.alt2''', 2),
    ('''func rest_aim() -> float:
	var T: Dictionary = TYPES.rtank
	return rad_to_deg(atan2((float(T.muzzle[1]) - float(T.pivot[1])) * float(T.w) * float(T.ratio), (float(T.muzzle[0]) - float(T.pivot[0])) * float(T.w)))


func _pivot_pt(f: Unit) -> Vector2:
	return''', '''func rest_aim() -> float:
	var T: Dictionary = TYPES.rtank
	var hy: float = float(T.artW) * float(T.artAR) if T.has("artDx") else float(T.w) * float(T.ratio)
	return rad_to_deg(atan2((float(T.muzzle[1]) - float(T.pivot[1])) * hy, (float(T.muzzle[0]) - float(T.pivot[0])) * float(T.get("artW", T.w))))


## 3D-rendered units (artDx): a point of the picture (frame fractions, as drawn facing right) on the field (browser artPt).
func art_pt(f: Unit, px: float, py: float) -> Vector2:
	var T: Dictionary = f.T
	var aw: float = float(T.artW)
	var H: float = aw * float(T.artAR)
	return Vector2(f.x + f.face * (float(T.artDx) - aw / 2.0 + aw * px), f.y - f.alt + float(T.artDrop) * H - H * (1.0 - py))


func _pivot_pt(f: Unit) -> Vector2:
	if f.T.has("artDx"):
		return art_pt(f, float(f.T.pivot[0]), float(f.T.pivot[1]))
	return'''),
    ('''	var vx: float = (float(T.muzzle[0]) - float(T.pivot[0])) * float(T.w)
	var vy: float = (float(T.muzzle[1]) - float(T.pivot[1])) * f.h''',
     '''	var vx: float = (float(T.muzzle[0]) - float(T.pivot[0])) * float(T.get("artW", T.w))
	var vy: float = (float(T.muzzle[1]) - float(T.pivot[1])) * (float(T.artW) * float(T.artAR) if T.has("artDx") else f.h)'''),
    ('''		for mz in f.T.gun:
			_shoot_from(f, f.x + f.face * (float(mz[0]) - 0.5) * float(f.T.w), f.y - f.alt - f.h * (1.0 - float(mz[1])), t, 1.0, "laser", st)
		return
	var sa = f.T.get("shotAt", null)
	var sx: float = f.x + f.face * ((float(sa[0]) - 0.5) if sa != null else 0.35) * float(f.T.get("artW", f.T.w))
	var sy: float = f.y - f.alt - f.h * ((1.0 - float(sa[1])) if sa != null else 0.55)''',
     '''		if f.T.get("gunAlt", false):   # 3D Archer: both lasers from the arm that punches out (the arms take turns)
			var am: Array = f.T.gun[1 if f.arm == "l" else 0]
			var ap: Vector2 = art_pt(f, float(am[0]), float(am[1]))
			_shoot_from(f, ap.x, ap.y, t, 1.0, "laser", st)
			_shoot_from(f, ap.x, ap.y + 0.15, t, 1.0, "laser", st)
			return
		for mz in f.T.gun:
			var mp: Vector2 = art_pt(f, float(mz[0]), float(mz[1])) if f.T.has("artDx") else Vector2(f.x + f.face * (float(mz[0]) - 0.5) * float(f.T.w), f.y - f.alt - f.h * (1.0 - float(mz[1])))
			_shoot_from(f, mp.x, mp.y, t, 1.0, "laser", st)
		return
	var sa = f.T.get("shotAt", null)
	var sx: float = f.x + f.face * ((float(sa[0]) - 0.5) if sa != null else 0.35) * float(f.T.get("artW", f.T.w))
	var sy: float = f.y - f.alt - f.h * ((1.0 - float(sa[1])) if sa != null else 0.55)
	if sa != null and f.T.has("artDx"):   # 3D: from the quills on its picture
		var sp3: Vector2 = art_pt(f, float(sa[0]), float(sa[1]))
		sx = sp3.x
		sy = sp3.y'''),
    ('''func _staff_pt(f: Unit) -> Vector2:
	var st: Array = f.T.staff
	return''', '''func _staff_pt(f: Unit, rest: bool = false) -> Vector2:
	var st: Array = f.T.staffRest if (rest and f.T.has("staffRest")) else f.T.staff
	if f.T.has("artDx"):   # 3D: the orb, held out at the cast (at rest for the Minotaur-morph zap)
		return art_pt(f, float(st[0]), float(st[1]))
	return'''),
    ('''	fx.append({"type": "zap", "pts": [_staff_pt(f), _aim_pt(m)], "team": f.team})''',
     '''	fx.append({"type": "zap", "pts": [_staff_pt(f, true), _aim_pt(m)], "team": f.team})'''),
    ('''	f.fire_at = clock + float(B.rate)
	# the picture: from its mouth along the cone''', '''	f.fire_at = clock + float(B.rate)
	f.breath_at = clock   # 3D Dragon: its fire-breath frames play for 1 s
	# the picture: from its mouth along the cone'''),
    ('''	var my: float = f.y - f.alt - f.h * (1.0 - float(M[1]))
	var far: float = L''', '''	var my: float = f.y - f.alt - f.h * (1.0 - float(M[1]))
	if f.T.has("artDx"):   # 3D: its mouth on the picture
		var MP: Vector2 = art_pt(f, float(M[0]), float(M[1]))
		mx = MP.x
		my = MP.y
	var far: float = L'''),
    ('''	fx.append({"type": "roar", "x": f.x + f.face * float(f.T.w) * (0.708 - 0.5), "y": f.y - f.h * 0.84})''',
     '''	var RP: Vector2 = art_pt(f, float(f.T.ring[0]), float(f.T.ring[1])) if (f.T.has("ring") and f.T.has("artDx")) else Vector2(f.x + f.face * float(f.T.w) * (0.708 - 0.5), f.y - f.h * 0.84)   # 3D: from its raised trunk
	fx.append({"type": "roar", "x": RP.x, "y": RP.y})'''),
])

# ---------------- arena_view.gd ----------------
V = 'scripts/arena/arena_view.gd'
edit(V, [
    ('''	var dir := DirAccess.open("res://art/arena")
	if dir != null:
		for f in dir.get_files():
			var name: String = f.trim_suffix(".import").trim_suffix(".remap")
			if name.ends_with(".png") or name.ends_with(".jpg"):
				var key: String = name.get_basename()
				if not _tex.has(key):
					_tex[key] = load("res://art/arena/" + name)''',
     '''	for folder in ["res://art/arena", "res://art/arena3d"]:   # arena3d: the 3D-rendered unit sheets (2026-12-20)
		var dir := DirAccess.open(folder)
		if dir == null:
			continue
		for f in dir.get_files():
			var name: String = f.trim_suffix(".import").trim_suffix(".remap")
			if name.ends_with(".png") or name.ends_with(".jpg") or name.ends_with(".webp"):
				var key: String = name.get_basename()
				if not _tex.has(key):
					_tex[key] = load(folder + "/" + name)'''),
    ('''## The Griffin or Dragon glides on its soaring pose''', '''## A 3D-rendered unit's sheet and frame, as the browser Arena's draw() picks them: [sheet ("" or the Griffin's and
## Dragon's hover / soar / walk / bite / claw / airclaw / breath / swipe), frame]. A fallen unit keeps its last pose.
var _last3: Dictionary = {}
func _frame3(f) -> Array:
	var T: Dictionary = f.T
	if f.dead:
		return _last3.get(f.id, ["hover" if T.has("sheets3") else "", 0])
	var over: bool = battle.over
	var clock: float = battle.clock
	var RF: int = int(T.get("runFrames", 1))
	var stun: bool = f.stun > 0
	var walk_fr: int = 0   # the walk: by the distance walked (so the feet don't slide), or by time
	if RF > 0:
		walk_fr = (1 + int(floor(f.odo / float(T.stride) * RF)) % RF) if T.has("stride") else (1 + int(floor(f.phase / 9.0 / float(T.get("runCycle", 0.5)) * RF)) % RF)
	var q: float = f.lunge / float(T.lungeDur) if f.lunge >= 0 else 0.0
	var ak: int = 0   # the attack frame: the first of atkSteps that the lunge hasn't reached
	if T.has("atkSteps"):
		var S: Array = T.atkSteps
		ak = S.size()
		for i in S.size():
			if q < float(S[i]):
				ak = i
				break
	var out: Array = ["", 0]
	if T.has("beam"):   # Laser Tank: the treads roll by the distance driven
		out[1] = walk_fr if (f.walking and not over) else 0
	elif T.has("sheets3"):   # Griffin and Dragon: a sheet for each move
		var S3: Dictionary = T.sheets3
		var so: bool = _soaring(f)
		var atk: bool = f.lunge >= 0 and not over and not stun
		if f.grounded:
			if atk:
				out = ["swipe" if S3.has("swipe") else ("claw" if f.alt2 else "bite"), ak]
			else:
				out = ["walk", (1 + int(floor(f.odo / float(T.stride) * 16.0)) % 16) if (f.walking and not over and not stun) else 0]
		elif S3.has("breath") and (_blowing(f) or clock - f.breath_at < 1.0):
			out = ["breath", int(floor((clock + f.phase if _blowing(f) else clock - f.breath_at) * 16.0)) % 16]
		elif atk and S3.has("airclaw"):
			out = ["airclaw", ak]
		else:
			if f.wph < 0:
				f.wph = f.phase
			var sh: String = "soar" if so else "hover"
			var per: float = float(T.soar.period) if so else float(T.flap)
			out = [sh, int(floor((clock + f.wph) / per * float(S3[sh]))) % int(S3[sh])]
	elif T.get("flapSheet", false):   # Pterodactyl and Bats: the wing beat on its own steady clock; the dive or bite as it attacks
		var FN: int = int(T.get("flapN", T.sheet))
		if T.has("atkFrames") and f.lunge >= 0 and not over and not stun:
			out[1] = int(T.atkFrames) + ak
		else:
			if f.wph < 0:
				f.wph = f.phase
			out[1] = int(floor((clock + f.wph) / float(T.flap) * FN)) % FN
	elif T.get("walkSheet", false):   # Dinosaurs, Mammals, Minion, Mage, Minotaur
		if f.shout_t > 0 and T.has("trumpetFrames") and not over:   # Palaeoloxodon: the War Trumpet (raise, trumpet, lower)
			var T0: int = int(T.trumpetFrames[0])
			var s_: float = float(T.trumpet.dur) - f.shout_t
			out[1] = T0 if s_ < 0.12 else (T0 + 1 if s_ < 0.24 else (T0 + 4 if f.shout_t <= 0.16 else T0 + 2 + int(floor((s_ - 0.24) / 0.3)) % 2))
		elif f.lunge >= 0 and T.has("atkFrames") and not over and not stun:
			out[1] = (int(T.atk2Frames) if (T.has("atk2Frames") and f.alt2) else int(T.atkFrames)) + ak
		elif f.rcharge and T.has("chgFrames") and not over and not stun:   # Rhino Charge: its gallop
			out[1] = int(T.chgFrames) + int(floor(f.odo / float(T.chgStride) * float(T.chgN))) % int(T.chgN)
		elif f.walking and not over and f.lunge < 0 and not stun:
			out[1] = walk_fr
	elif T.get("swing", false):   # Robot Knight: the 9-frame cut
		if f.lunge >= 0 and T.has("atkFrames"):
			out[1] = int(T.atkFrames) + ak
		elif f.walking and not over:
			out[1] = walk_fr
	elif T.has("gun"):   # Archer: both arms bent, then one straightens, fires and bends back; Longbow: aim and fire
		if f.lunge >= 0 and T.get("gunAlt", false):
			var qa: float = f.lunge - float(T.strikeAt)
			var b: int = 2 + RF + (4 if f.arm == "l" else 0)
			out[1] = (1 + RF) if qa < -0.07 else (b if qa < 0 else (b + 1 if qa < 0.07 else (b + 2 if qa < 0.15 else b + 3)))
		elif f.lunge >= 0:
			var qg: float = f.lunge - float(T.strikeAt)
			out[1] = (1 + RF) if qg < 0 else ((2 + RF) if qg < 0.07 else ((3 + RF) if qg < 0.15 else (1 + RF)))
		elif f.walking and not over:
			out[1] = walk_fr
		else:
			out[1] = (1 + RF) if (f.engaged and not over) else 0
	elif f.lunge >= 0:   # Brawler: a near-arm or far-arm jab
		out[1] = 1 + RF + (3 if f.arm == "l" else 0) + (0 if q < 0.33 else (1 if q < 0.66 else 2))
	elif f.walking and not over:
		out[1] = walk_fr
	_last3[f.id] = out
	return out


## A 3D-rendered unit's picture and where it's drawn, relative to its feet (before flipping), as the browser places it.
func _sprite3(f) -> Dictionary:
	var T: Dictionary = f.T
	var fr: Array = _frame3(f)
	var sh: String = String(fr[0])
	var t: Texture2D = tex(String(T.art) + ("_" + sh if sh != "" else "") + "_" + SIDE[f.team])
	if t == null:
		return {}
	var fw: float = float(T.fsize[0])
	var fh: float = float(T.fsize[1])
	var cols: int = maxi(1, roundi(t.get_size().x / fw))   # (long sheets are stored in rows of at most 8192 px)
	var k: int = int(fr[1])
	var region := Rect2(fw * (k % cols), fh * (k / cols), fw, fh)
	var aw: float = float(T.artW)
	if T.has("artDx"):   # the picture's middle on its body's (artDx), moved down artDrop so the feet stand where the drawn ones did
		var H: float = aw * float(T.artAR)
		return {"tex": t, "region": region, "rect": Rect2(float(T.artDx) - aw / 2.0, float(T.artDrop) * H - H, aw, H), "box_h": H, "dw": aw, "dh": H, "H": H}
	# Dinosaurs and the Pterodactyl: the unit box starts at x - w/2 and is artW wide; the picture 6% wider, centred on it
	var shift: float = f.face * (aw - float(T.w)) / 2.0
	var dw: float = aw * 1.06
	var dh: float = dw * fh / fw
	return {"tex": t, "region": region, "rect": Rect2(shift - dw / 2.0, 0.03 * aw - dh, dw, dh), "box_h": dh - 0.06 * aw, "dw": dw, "dh": dh}


## The Dragon on its fire run, blowing fire from the middle of the field on.
func _blowing(f) -> bool:
	return f.T.has("swoop") and not f.swoop.is_empty() and int(f.swoop.st) == 1 and not f.dead and not battle.over and not (f.stun > 0) and (f.x - AW / 2.0) * (1 if f.team == battle.HOLD else -1) > -16.0


## The Griffin or Dragon glides on its soaring pose'''),
    # _draw_unit: the 3D sprite, its shadow and stars
    ('''	var T: Dictionary = f.T
	var sp: Dictionary = _sprite(f)
	if sp.is_empty():
		return
	var w: float = float(T.get("artW", T.w))''', '''	var T: Dictionary = f.T
	var s3: bool = T.has("fsize")   # a 3D-rendered sheet (2026-12-20)
	var sp: Dictionary = _sprite3(f) if s3 else _sprite(f)
	if sp.is_empty():
		return
	var w: float = float(T.get("artW", T.w))'''),
    ('''		var sx0: float = -w / 2.0 + w * l
		var sx1: float = w / 2.0 - w * rr
		var col: Color = TEAM_COL[f.team]
		col.a = shadow_a
		_ellipse(feet + Vector2((sx0 + sx1) / 2.0, bot - sh_h / 2.0) * px, Vector2((sx1 - sx0) / 2.0, sh_h / 2.0) * px, col)''',
     '''		var sx0: float = -w / 2.0 + w * l
		var sx1: float = w / 2.0 - w * rr
		if s3 and T.has("shadow3"):   # 3D Mammals and Mythical: under the body, on the ground line
			var S3: Dictionary = T.shadow3
			var H3: float = float(sp.H)
			var cx: float = f.face * float(T.artDx)
			sx0 = cx - float(S3.w) * w / 2.0
			sx1 = cx + float(S3.w) * w / 2.0
			sh_h = float(S3.h) * H3
			bot = -float(S3.bottom) * H3
		elif s3 and T.has("shadowBox"):   # 3D Robots: on the old drawn robot's spot
			var ow: float = float(T.w)
			sx0 = -ow / 2.0 + ow * l
			sx1 = ow / 2.0 - ow * rr
			sh_h = float(T.shadowBox) * (0.11 if flying else 0.13)
			bot = float(T.shadowBox) * (0.03 if flying else 0.06)
		elif s3:   # 3D Dinosaurs: the unit box is artW wide from x - w/2
			sx0 += (w - float(T.w)) / 2.0
			sx1 += (w - float(T.w)) / 2.0
		var col: Color = TEAM_COL[f.team]
		col.a = shadow_a
		_ellipse(feet + Vector2((sx0 + sx1) / 2.0, bot - sh_h / 2.0) * px, Vector2((sx1 - sx0) / 2.0, sh_h / 2.0) * px, col)'''),
    ('''	elif f.shout_t > 0 and tex("eshout_" + SIDE[f.team]) != null:''',
     '''	elif f.shout_t > 0 and not T.has("trumpetFrames") and tex("eshout_" + SIDE[f.team]) != null:'''),
    ('''	if f.stun > 0 and not f.dead and not battle.over:
		_draw_stars(base + Vector2(f.face * w * 0.28, -box_h * 0.98) * px, px, w)''',
     '''	if f.stun > 0 and not f.dead and not battle.over:
		if s3 and T.has("stun3"):   # 3D: over its head, where the browser puts them
			var st3: Dictionary = T.stun3
			var H4: float = float(sp.H)
			_draw_stars(base + Vector2(f.face * (float(T.artDx) - w / 2.0 + float(st3.cx) * w), -float(st3.bottom) * H4 - 0.2 * float(st3.w) * w) * px, px, float(T.w))
		elif s3 and T.has("shadowBox"):
			_draw_stars(base + Vector2(f.face * float(T.w) * 0.28, -float(T.shadowBox) * 0.98) * px, px, float(T.w))
		else:
			_draw_stars(base + Vector2(f.face * w * 0.28, -box_h * 0.98) * px, px, w)'''),
    # the Laser Tank's 3D cannon
    ('''	var rect: Rect2 = sp.rect
	draw_texture_rect_region(sp.tex, rect, sp.region, mod)
	var cannon: Texture2D = tex("rtc_" + SIDE[f.team])''', '''	var rect: Rect2 = sp.rect
	draw_texture_rect_region(sp.tex, rect, sp.region, mod)
	if f.T.has("cannon3"):   # 3D cannon: 8 frames crackling while idle (12 a second), 6 blazing while the beam fires (14 a second)
		var c3: Texture2D = tex(String(f.T.cannon3) + "_" + SIDE[f.team])
		if c3 != null:
			var CN: Array = f.T.cannonN
			var fire_c: bool = f.beam_on and not battle.over and not (f.stun > 0)
			var c: int = (int(CN[0]) + int(floor(battle.clock * 14.0)) % int(CN[1])) if fire_c else (int(floor((battle.clock + f.phase) * 12.0)) % int(CN[0]))
			var fw3: float = float(f.T.fsize[0])
			var fh3: float = float(f.T.fsize[1])
			var cc: int = maxi(1, roundi(c3.get_size().x / fw3))
			var pv: Vector2 = rect.position + rect.size * Vector2(float(f.T.pivot[0]), float(f.T.pivot[1]))
			_draw_rotated(c3, rect, Rect2(fw3 * (c % cc), fh3 * (c / cc), fw3, fh3), pv, deg_to_rad(battle.cannon_rot(f)), mod)
		return
	var cannon: Texture2D = tex("rtc_" + SIDE[f.team])'''),
    # the Dragon's fire-run flame from its 3D mouth
    ('''	var R: Rect2 = sp.rect
	var bw: float = 0.859 * R.size.x
	var bh: float = bw * 276.0 / 340.0
	var bx: float = R.position.x + 0.10 * R.size.x
	var by: float = R.position.y + 0.499 * R.size.y''', '''	var R: Rect2 = sp.rect
	var bw: float = 0.859 * R.size.x
	var bh: float = bw * 276.0 / 340.0
	var bx: float = R.position.x + 0.10 * R.size.x
	var by: float = R.position.y + 0.499 * R.size.y
	if sp.has("blow3"):   # 3D Dragon: the flame starts at its mouth, the same size on the field as before
		var B3: Array = sp.blow3
		bw = float(B3[2]) * R.size.x
		bh = bw * 276.0 / 340.0
		bx = R.position.x + (float(B3[0]) - 0.975 * float(B3[2])) * R.size.x
		by = R.position.y + float(B3[1]) * R.size.y - 0.029 * bh'''),
    ('''		if T.has("swoop") and not f.swoop.is_empty() and int(f.swoop.st) == 1 and not f.dead and not battle.over and not (f.stun > 0) and (f.x - AW / 2.0) * (1 if f.team == battle.HOLD else -1) > -16.0:
			_draw_blow(sp, mod)''', '''		if _blowing(f):
			if T.has("blow3"):
				sp.blow3 = T.blow3
			_draw_blow(sp, mod)'''),
    # the shield wall's glowing line at the 3D Knights' shields
    ('''		x = x / ks.size() + W.face * float(W.T.w) * 0.3''', '''		x = x / ks.size() + W.face * float(W.T.w) * 0.3
		if W.T.has("glowX"):   # 3D Knights: on their shields
			x = 0.0
			for k in ks:
				x += battle.art_pt(k, float(W.T.glowX), 0.0).x
			x /= ks.size()'''),
])
# ---------------- the self-test ----------------
edit('scripts/rules/test_rules.gd', [
    ('''	check("arena: the Rhino's and Palaeoloxodon's walk frames follow the ground they cover", is_equal_approx(float(ArenaBattle.TYPES.rhino.get("stride", 0)), 4.962) and is_equal_approx(float(ArenaBattle.TYPES.eleph.get("stride", 0)), 4.14))''',
     '''	check("arena: the Rhino's and Palaeoloxodon's walk frames follow the ground they cover (3D sheets)", is_equal_approx(float(ArenaBattle.TYPES.rhino.get("stride", 0)), 3.075) and is_equal_approx(float(ArenaBattle.TYPES.eleph.get("stride", 0)), 4.663))
	var missing: Array = []
	for k in ArenaBattle.TYPES:
		var T3: Dictionary = ArenaBattle.TYPES[k]
		if not T3.has("fsize"):
			continue
		var names: Array = [String(T3.art)] if not T3.has("sheets3") else (T3.sheets3 as Dictionary).keys().map(func(m): return String(T3.art) + "_" + String(m))
		if T3.has("cannon3"):
			names.append(String(T3.cannon3))
		for nm in names:
			for side in ["blue", "red"]:
				if not ResourceLoader.exists("res://art/arena3d/%s_%s.webp" % [nm, side]):
					missing.append("%s_%s" % [nm, side])
	check("arena: every 3D-rendered unit has its sheets (art/arena3d)", missing.is_empty(), str(missing))'''),
])
print('units3d ok')
