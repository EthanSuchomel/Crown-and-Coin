# Runs inside Blender after blender_build.py. Keys the Triceratops walk (and attack, hit, idle) on the rig.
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
    for n, a in (extra or {}).items():
        if n != 'chest':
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
def walk_pose(phi):
    tw = 2 * math.pi * 2 * phi
    body = (0.0, CROUCH - 2.5 * S * math.cos(tw), math.radians(0.7) * math.sin(tw))   # only the walk crouches; idle keeps the model's stance
    feet = {}
    for leg, p in PHASE.items():     # the walk's feet swing around NEUTRAL; idle, attack and hit keep the model's stance
        dx, dz, toe = foot(phi - p, leg); nx, nz = NEUTRAL.get(leg, (0, 0))
        feet[leg] = (dx + nx, dz + nz, toe)
    extra = {f'tail{k}': math.radians(1.6) * math.sin(tw - 0.7 * k) for k in range(1, 5)}
    extra['head'] = math.radians(1.3) * math.sin(tw - 1.2)
    return body, feet, extra

new_action(PFX + 'walk')
for i in range(WALK_N + 1):
    b, f, e = walk_pose(i / WALK_N)
    pose(b, f, e); key(i + 1)

# idle: slow breathing and a small head turn
new_action(PFX + 'idle')
for i in range(37):
    t = 2 * math.pi * i / 36
    pose((0, -1.2 * S * (1 - math.cos(t)) / 2, 0), {}, {'head': math.radians(1.5) * math.sin(t), 'tail1': math.radians(1) * math.sin(t - .5),
                                                     'tail2': math.radians(1.2) * math.sin(t - 1), 'tail3': math.radians(1.5) * math.sin(t - 1.5)})
    key(i + 1)

if globals().get('ATTACK', 'horns') == 'horns':
    # attack: rear back, then charge the horns low and hook up
    new_action(PFX + 'attack')
    KEYS = [(0, 0, 0, 0, 0), (6, -10, 3, math.radians(5), math.radians(8)), (10, 14, -6, math.radians(-4), math.radians(-14)),
            (13, 16, -6, math.radians(-4), math.radians(6)), (20, 0, 0, 0, 0)]
    def lerp(a, b, t): return a + (b - a) * t
    for i in range(21):
        for (f0, x0, z0, p0, h0), (f1, x1, z1, p1, h1) in zip(KEYS, KEYS[1:]):
            if f0 <= i <= f1:
                t = (i - f0) / max(1, f1 - f0); t = t * t * (3 - 2 * t)
                x, z, p, h = lerp(x0, x1, t) * S, lerp(z0, z1, t) * S, lerp(p0, p1, t), lerp(h0, h1, t)
                break
        pose((x, z, p), {}, {'chest': -p * 0.5, 'neck': h * 0.6, 'head': h * 0.6, 'tail1': -p})
        key(i + 1)
else:
    # Stegosaurus tail strike: plant the front, lift the spiked tail high, then whip it down and round so the spikes
    # sweep low across the ground behind and beside it, and swing it back up. Tail bones turn in the side plane (lift)
    # and about the vertical (the sweep toward the camera).
    new_action(PFX + 'attack')
    def lerp(a, b, t): return a + (b - a) * t
    # frame, lift (deg, + = tail up), sweep (deg about vertical), body pitch (deg), body dx (px)
    KEYS = globals().get('TAIL_KEYS', [(0, 0, 0, 0, 0), (6, 14, -6, -2, 4), (9, -6, 22, 1.5, -3), (11, -16, 38, 2, -5),
                                       (13, -12, 30, 1.5, -4), (20, 0, 0, 0, 0)])
    NF = KEYS[-1][0]
    for i in range(NF + 1):
        for (f0, *a), (f1, *b) in zip(KEYS, KEYS[1:]):
            if f0 <= i <= f1:
                t = (i - f0) / max(1, f1 - f0); t = t * t * (3 - 2 * t)
                lift, sweep, pitch, dx = [lerp(u, v, t) for u, v in zip(a, b)]
                break
        share = [0.15, 0.25, 0.3, 0.3]
        pose((dx * S, 0, math.radians(pitch)), {}, {f'tail{k + 1}': math.radians(lift) * share[k] for k in range(4)})
        for k in range(4):   # the sweep about the vertical, added on top
            n = f'tail{k + 1}'; q0 = REST[n].to_quaternion()
            P[n].rotation_quaternion = P[n].rotation_quaternion @ (q0.inverted() @ Quaternion((0, 0, 1), math.radians(sweep) * share[k]) @ q0)
        key(i + 1)

# hit: knocked back a little
new_action(PFX + 'hit')
for i in range(13):
    t = i / 12; k = math.sin(math.pi * min(1, t * 1.6)) * (1 - t)
    pose((-8 * S * k, -2 * S * k, math.radians(3) * k), {}, {'head': math.radians(6) * k, 'tail1': math.radians(-3) * k})
    key(i + 1)

arm.animation_data.action = bpy.data.actions[PFX + 'walk']
sc.frame_start, sc.frame_end = 1, WALK_N
for act in bpy.data.actions:
    if act.name.startswith(PFX): act.use_fake_user = True
result = {'actions': [a.name for a in bpy.data.actions], 'legs': {k: [round(v['L1'], 3), round(v['L2'], 3), v['side']] for k, v in REST_LEG.items()}}
