# Runs inside Blender after blender_alamo_build.py. Keys the Alamosaurus walk, idle, attack (front-foot stomp) and hit.
# The core (legs, walk) is the Triceratops/Stegosaurus quadruped script.
# The legs use exact two-bone IK in the side plane: each foot is planted on the ground and steps forward,
# and the knees and elbows keep the bend direction the art has. Everything is keyed as plain bone rotations,
# so the actions export to Godot as they are.
import bpy, math
from mathutils import Quaternion, Vector

sc = bpy.data.scenes[globals().get('SCENE', 'Triceratops')]
arm = sc.objects[globals().get('ARM', 'TrikeRig')]
PFX = globals().get('PFX', '')
P = arm.pose.bones
REST = {b.name: b.matrix_local.copy() for b in arm.data.bones}

def xz(v):
    return Vector((v.x, v.z))

def head(n):
    return xz(REST[n].to_translation())

def ang(v):
    return math.atan2(v.y, v.x)

def rot_world(a):          # a turn of `a` radians counter-clockwise as seen by the side camera
    return Quaternion((0, 1, 0), -a)

def set_rot(n, a_local):
    q0 = REST[n].to_quaternion()
    P[n].rotation_mode = 'QUATERNION'
    P[n].rotation_quaternion = q0.inverted() @ rot_world(a_local) @ q0

def set_loc(n, dx, dz):
    q0 = REST[n].to_quaternion()
    P[n].location = q0.inverted() @ Vector((dx, 0, dz))

LEGS = {   # upper, lower, foot, joint names for hip/knee/ankle
    'nearHind': ('nThigh', 'nShin', 'nFoot'), 'farHind': ('fThigh', 'fShin', 'fFoot'),
    'nearFront': ('nUp', 'nFore', 'nPaw'), 'farFront': ('fUp', 'fFore', 'fPaw'),
}
REST_LEG = {}
for leg, (u, l, f) in LEGS.items():
    H, K, A = head(u), head(l), head(f)
    TOEV = xz(arm.data.bones[f].tail_local) - A        # ankle -> toe tip, at rest
    # knee side for solve(): +1 bends the joint forward (hind knees), -1 back (front elbows)
    side = globals().get('KNEE', {}).get(leg, 1 if leg.endswith('Hind') else -1)
    REST_LEG[leg] = dict(H=H, K=K, A=A, L1=(K - H).length, L2=(A - K).length, restd=(A - H).length, a1=ang(K - H), a2=ang(A - K), side=side, toe=TOEV)
ROOT = head('root')

def solve(leg, hip, target):
    r = REST_LEG[leg]; L1, L2 = r['L1'], r['L2']
    d = target - hip; dist = min(max(d.length, abs(L1 - L2) + 1e-4), L1 + L2 - 1e-4)
    c = (L1 * L1 + dist * dist - L2 * L2) / (2 * L1 * dist)
    a = math.acos(max(-1, min(1, c)))
    base = ang(d)
    knee = hip + L1 * Vector((math.cos(base + r['side'] * a), math.sin(base + r['side'] * a)))
    end = hip + d.normalized() * dist
    return ang(knee - hip), ang(end - knee)

def pose(t_body, feet, extra=None):
    """t_body: (dx, dz, pitch) of the hips; feet: {leg: (dx, dz, toe)} offsets of each ankle from rest."""
    bx, bz, pitch = t_body
    for n in P:
        n.rotation_mode = 'QUATERNION'; n.rotation_quaternion = (1, 0, 0, 0); n.location = (0, 0, 0)
    set_loc('root', bx, bz); set_rot('root', pitch)
    cp, sp = math.cos(pitch), math.sin(pitch)
    def body_pt(p):   # where a point carried by the hips ends up
        v = p - ROOT
        return ROOT + Vector((v.x * cp - v.y * sp + bx, v.x * sp + v.y * cp + bz))
    chest_extra = (extra or {}).get('chest', 0.0)
    if chest_extra:
        set_rot('chest', chest_extra)
    for leg, (u, l, f) in LEGS.items():
        r = REST_LEG[leg]
        hip = body_pt(r['H'])
        if leg.endswith('Front') and chest_extra:
            c = body_pt(head('chest')); v = hip - c; cc, ss = math.cos(chest_extra), math.sin(chest_extra)
            hip = c + Vector((v.x * cc - v.y * ss, v.x * ss + v.y * cc))
        dx, dz, toe = feet.get(leg, (0, 0, 0))
        tgt = r['A'] + Vector((dx, dz))
        tgt, toe = heel_roll(r, hip, tgt, toe)
        a1, a2 = solve(leg, hip, tgt)
        parent_rot = pitch + (chest_extra if leg.endswith('Front') else 0)
        d1 = a1 - r['a1']; d2 = a2 - r['a2']
        set_rot(u, d1 - parent_rot); set_rot(l, d2 - d1); set_rot(f, toe - d2)
    ex2 = dict(extra or {}); ex2['head'] = ex2.get('head', 0.0) + HEAD_UP; ex2['jaw'] = ex2.get('jaw', 0.0) + JAW_SHUT
    for n, a in ex2.items():
        if n != 'chest' and n in P:
            set_rot(n, a)
    for n, a in HEAD_YAW.items():      # turn the neck and head toward the camera, like the sprite's 3/4 head
        q0 = REST[n].to_quaternion()
        P[n].rotation_quaternion = P[n].rotation_quaternion @ (q0.inverted() @ Quaternion((0, 0, 1), a) @ q0)

def rot2(v, a):
    c, s_ = math.cos(a), math.sin(a)
    return Vector((v.x * c - v.y * s_, v.x * s_ + v.y * c))

def heel_roll(r, hip, tgt, toe):
    """If the leg can't reach the planted ankle, lift the heel: pivot the foot on its toes so the ankle comes
    closer to the hip (instead of the foot floating or sliding)."""
    reach = max(0.975 * (r['L1'] + r['L2']), r['restd'] + 1e-3)   # the model's own stance always counts as reachable
    if (tgt - hip).length <= reach:
        return tgt, toe
    tip = tgt + rot2(r['toe'], toe)
    best = (tgt, toe, (tgt - hip).length)
    for k in range(1, 60):
        for sgn in (1, -1):
            e = sgn * 0.02 * k
            ank = tip - rot2(r['toe'], toe + e)
            d = (ank - hip).length
            if d <= reach:
                return ank, toe + e
            if d < best[2]:
                best = (ank, toe + e, d)
    return best[0], best[1]

def key(frame):
    for n in P:
        n.keyframe_insert('rotation_quaternion', frame=frame)
        n.keyframe_insert('location', frame=frame)

def new_action(name):
    act = bpy.data.actions.get(name)
    if act:
        bpy.data.actions.remove(act)
    arm.animation_data_create()
    act = bpy.data.actions.new(name)
    arm.animation_data.action = act
    return act

S = 0.01
# Ethan (2026-12-16): the head looked awkward: it drooped with the mouth half open. It is tilted up a little and the
# lower jaw turned up to shut the mouth, in every pose
HEAD_UP = math.radians(globals().get('HEAD_UP_DEG', 12)); JAW_SHUT = math.radians(globals().get('JAW_SHUT_DEG', 7))
NEUTRAL = globals().get('NEUTRAL', {})      # where each planted foot sits, as an offset from the model's rest ankle
CROUCH = globals().get('CROUCH', 0.0)        # lowers the body a little while walking so the legs can reach a long stride
HEAD_YAW = globals().get('HEAD_YAW', {})      # neck/head turn toward the camera (radians about the vertical)
A, LIFT, STANCE = globals().get('STRIDE', 26) * S, globals().get('LIFTPX', 15) * S, 0.62
PHASE = {'nearHind': 0.0, 'nearFront': 0.25, 'farHind': 0.5, 'farFront': 0.75}   # lateral-sequence walk
LIFTS = globals().get('LIFTS', {})           # per-leg swing height (m)
AMP = globals().get('AMP', {})               # per-leg half stride (m), overriding A
def foot(phi, leg=None):
    # a leg with a longer stride stays planted for longer, so its foot moves back at the same speed as the others
    # (no sliding); it then swings forward faster
    LIFT_L = LIFTS.get(leg, LIFT)
    A = AMP.get(leg, globals()['A']); STANCE_L = min(0.85, STANCE * A / globals()['A'])
    phi %= 1.0
    if phi < STANCE_L:
        return (A - 2 * A * phi / STANCE_L, 0.0, 0.0)
    s = (phi - STANCE_L) / (1 - STANCE_L); e = s * s * (3 - 2 * s)
    # the toes peel off pointing down, swing up level, and tip up a little just before the foot plants
    toe = -0.55 * math.sin(math.pi * min(1, s * 1.6)) * (1 - s) + 0.22 * math.sin(math.pi * s) * s
    return (-A + 2 * A * e, LIFT_L * math.sin(math.pi * s), toe)

WALK_N = 24
NECK = ['neck', 'neck2', 'neck3']
STRAIGHT = globals().get('STRAIGHT', 0.997)   # planted legs at this share of their rest hip-ankle length
def walk_pose(phi):
    tw = 2 * math.pi * 2 * phi
    feet = {}
    for leg, p in PHASE.items():     # the walk's feet swing around NEUTRAL; idle, attack and hit keep the model's stance
        dx, dz, toe = foot(phi - p, leg); nx, nz = NEUTRAL.get(leg, (0, 0))
        feet[leg] = (dx + nx, dz + nz, toe)
    # pillar legs stay (nearly) straight: the hips ride at the height the planted hind feet hold them at, the
    # shoulders at the height the planted front feet hold them at (each planted leg at STRAIGHT x its rest length),
    # so the body rises over each planted foot like an elephant's instead of the knees folding
    def need(legs):
        vals = []
        for leg in legs:
            r = REST_LEG[leg]; dx, dz, toe = feet[leg]
            if dz > 1e-4: continue
            ax = r['A'].x + dx; L = r['restd'] * STRAIGHT; hx = r['H'].x
            vals.append(r['A'].y + math.sqrt(max(0.0, L * L - (hx - ax) ** 2)) - r['H'].y)
        if not vals: return None
        # WALK_HEIGHT 'max': the hips ride as high as the most upright planted leg allows, so no planted leg ever
        # folds at the knee; a leg further out lifts its heel and rolls onto its toes instead (heel_roll)
        return max(vals) if globals().get('WALK_HEIGHT') == 'max' else sum(vals) / len(vals)
    dh = need(('nearHind', 'farHind')); df = need(('nearFront', 'farFront'))
    dh = dh if dh is not None else df; df = df if df is not None else dh
    span = REST_LEG['nearFront']['H'].x - REST_LEG['nearHind']['H'].x
    body = (0.0, CROUCH + dh, math.atan2(df - dh, span))
    extra = {f'tail{k}': math.radians(1.6) * math.sin(tw - 0.7 * k) for k in range(1, 5)}
    HS, NS = globals().get('WALK_HEAD_DEG', 1.3), globals().get('WALK_NECK_DEG', 1.2)
    extra['head'] = math.radians(HS) * math.sin(tw - 1.2)
    for k, nb in enumerate(NECK):   # the long neck sways a little against each step
        extra[nb] = math.radians(NS) * math.sin(tw - 0.6 - 0.5 * k)
    # v2 (Ethan 2026-12-17: "lessen the head bob"): the body's walking pitch would swing the long neck like a lever,
    # so the base of the neck turns back against it (NECK_COUNTER share) and the head stays steady
    extra['neck'] = extra.get('neck', 0.0) - globals().get('NECK_COUNTER', 0.0) * body[2]
    return body, feet, extra

new_action(PFX + 'walk')
for i in range(WALK_N + 1):
    b, f, e = walk_pose(i / WALK_N)
    pose(b, f, e); key(i + 1)

# idle: slow breathing, the long neck sways gently and the head looks about a little
new_action(PFX + 'idle')
for i in range(37):
    t = 2 * math.pi * i / 36
    ex = {'tail1': math.radians(1) * math.sin(t - .5), 'tail2': math.radians(1.4) * math.sin(t - 1), 'tail3': math.radians(1.8) * math.sin(t - 1.5),
          'tail4': math.radians(2.2) * math.sin(t - 2.0), 'neck': math.radians(1.2) * math.sin(t), 'neck2': math.radians(1.6) * math.sin(t - 0.5),
          'neck3': math.radians(2.0) * math.sin(t - 1.0), 'head': math.radians(3) * math.sin(t - 1.5)}
    pose((0, -1.5 * S * (1 - math.cos(t)) / 2, 0), {}, ex)
    key(i + 1)

# attack: the stomp. It rocks back onto its hind legs and rears, the near front foot high (the far one partway) with
# the neck raised, then slams both down ahead as the body lunges forward and the neck swings down, holds, and steps the foot back.
new_action(PFX + 'attack')
def lerp(a, b, t): return a + (b - a) * t
# frame, body dx (m), dz (m), pitch (deg, + = front up), foot dx (m), foot dz (m), neck (deg, + = up), tail (deg)
KEYS = globals().get('STOMP_KEYS', [
    (0, 0, 0, 0, 0, 0, 0, 0),
    (7, -0.35, 0.02, 7, 0.6, 0.9, 8, -4),      # rock back, near front foot up high, neck raised
    (10, -0.3, 0.05, 9, 0.85, 1.15, 10, -6),    # top of the lift: upper arm swung forward, the foot hanging below
    (13, 0.3, -0.12, -3, 0.85, 0.0, -9, 5),     # slam: the foot hits the ground ahead, body lunges, neck swings down
    (16, 0.25, -0.1, -2.5, 0.85, 0.0, -7, 4),    # hold
    (20, 0.12, -0.04, -1, 0.4, 0.35, -2, 1),    # step the foot back
    (24, 0, 0, 0, 0, 0, 0, 0)])
SWING = globals().get('STOMP_SWING')
if SWING:
    # v2 stomp (Ethan 2026-12-17: the old one "looks goofy and turns the legs into jello"): the body rears up on its
    # hind legs (pitch about the hips) and each front leg swings forward from the shoulder as one near-straight column
    # (only a small bend at the elbow), then both slam down ahead. Each key: frame, body dx, dz, pitch (deg), near arm
    # swing (deg forward), its length share (1 = straight), far arm swing, its share, neck (deg), tail (deg)
    NF = SWING[-1][0]
    for i in range(NF + 1):
        for (f0, *a), (f1, *b) in zip(SWING, SWING[1:]):
            if f0 <= i <= f1:
                t = (i - f0) / max(1, f1 - f0); t = t * t * (3 - 2 * t)
                bx, bz, pitch, sw, k, swf, kf, nk, tl = [lerp(u, v, t) for u, v in zip(a, b)]
                break
        pr = math.radians(pitch); cp, sp = math.cos(pr), math.sin(pr)
        if globals().get('STOMP_AUTO_BZ', True):
            # the hips ride at the height that keeps the planted hind legs straight (STRAIGHT x their rest length),
            # so the hind knees never fold as the body rocks back and lunges forward
            rh = REST_LEG['nearHind']; L = rh['restd'] * STRAIGHT
            bz = math.sqrt(max(0.0, L * L - (rh['H'].x + bx - rh['A'].x) ** 2)) - (rh['H'].y - rh['A'].y)
        feet = {}
        for leg, swing, share in (('nearFront', sw, k), ('farFront', swf, kf)):
            r = REST_LEG[leg]; v = r['H'] - ROOT
            hip = ROOT + Vector((v.x * cp - v.y * sp + bx, v.x * sp + v.y * cp + bz))
            arm_v = (r['A'] - r['H']) * share
            tgt = hip + rot2(arm_v, math.radians(swing) + pr)
            if tgt.y < r['A'].y:
                # the foot would go into the ground: land it with the leg still straight (swing it forward until the
                # straight leg just reaches the ground) instead of squashing it, which folded the leg on landing
                dy = hip.y - r['A'].y; Lc = arm_v.length
                if Lc > dy:
                    tgt = Vector((hip.x + math.sqrt(Lc * Lc - dy * dy), r['A'].y))
                else:
                    tgt = Vector((tgt.x, r['A'].y))
            lifted = tgt.y - r['A'].y > 0.03
            # one bend direction for the whole stomp: flipping it as the foot left or touched the ground made the
            # leg flick (the jelly look, Ethan 2026-12-17)
            r['side'] = globals().get('STOMP_SIDE', 1)
            toe = globals().get('STOMP_TOE', -0.2) * min(1, (tgt.y - r['A'].y) / 0.4) if lifted else 0.0
            feet[leg] = (tgt.x - r['A'].x, tgt.y - r['A'].y, toe)
        ex = {'neck': math.radians(nk) * 0.4, 'neck2': math.radians(nk) * 0.35, 'neck3': math.radians(nk) * 0.25, 'head': -math.radians(nk) * 0.3,
              'tail1': math.radians(tl) * 0.4, 'tail2': math.radians(tl) * 0.6, 'tail3': math.radians(tl) * 0.8, 'tail4': math.radians(tl)}
        pose((bx, bz, pr), feet, ex)
        key(i + 1)
else:
 NF = KEYS[-1][0]
 for i in range(NF + 1):
     for (f0, *a), (f1, *b) in zip(KEYS, KEYS[1:]):
         if f0 <= i <= f1:
             t = (i - f0) / max(1, f1 - f0); t = t * t * (3 - 2 * t)
             bx, bz, pitch, fx, fz, nk, tl = [lerp(u, v, t) for u, v in zip(a, b)]
             break
     toe = -0.5 * min(1, fz / 0.6) if fz > 0 else 0.0          # the foot hangs as it lifts and lands flat
     # lifted, the elbow bends forward (upper arm swung forward and up, the foot hanging below it); folded back it hid
     # the foot under the shoulder. With the foot down the leg is straight, so the switch doesn't show.
     REST_LEG['nearFront']['side'] = 1 if fz > 0.02 else -1
     REST_LEG['farFront']['side'] = 1 if fz * 0.45 > 0.02 else -1
     ex = {'neck': math.radians(nk) * 0.4, 'neck2': math.radians(nk) * 0.35, 'neck3': math.radians(nk) * 0.25, 'head': -math.radians(nk) * 0.3,
           'tail1': math.radians(tl) * 0.4, 'tail2': math.radians(tl) * 0.6, 'tail3': math.radians(tl) * 0.8, 'tail4': math.radians(tl)}
     # it rears: the far front foot comes up too (less), and both slam down together
     pose((bx, bz, math.radians(pitch)), {'nearFront': (fx, fz, toe), 'farFront': (fx * 0.55, fz * 0.45, toe * 0.6)}, ex)
     key(i + 1)

REST_LEG['nearFront']['side'] = -1; REST_LEG['farFront']['side'] = -1
# hit: knocked back a little, the neck whips back and recovers
new_action(PFX + 'hit')
for i in range(13):
    t = i / 12; k = math.sin(math.pi * min(1, t * 1.6)) * (1 - t)
    pose((-0.12 * k, -0.03 * k, math.radians(2) * k), {}, {'neck': math.radians(4) * k, 'neck2': math.radians(5) * k, 'neck3': math.radians(4) * k,
                                                         'head': math.radians(6) * k, 'tail1': math.radians(-3) * k})
    key(i + 1)

arm.animation_data.action = bpy.data.actions[PFX + 'walk']
sc.frame_start, sc.frame_end = 1, WALK_N
for act in bpy.data.actions:
    if act.name.startswith(PFX): act.use_fake_user = True
result = {'actions': [a.name for a in bpy.data.actions if a.name.startswith(PFX)], 'legs': {k: [round(v['L1'], 3), round(v['L2'], 3), v['side']] for k, v in REST_LEG.items()}}
