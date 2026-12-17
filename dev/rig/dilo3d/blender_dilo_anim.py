# Runs inside Blender after blender_dilo_build.py. Keys the Dilophosaurus's walk, idle, attack (lunge, bite and claw
# grab) and hit as plain bone rotations (mr_walk, mr_idle, mr_attack, mr_hit).
# Legs: digitigrade, three segments plus toes. Each planted foot keeps its ball and toes still on the ground; the
# metatarsus tilts about the ball so the hip-to-heel distance stays what the model has at rest, and the thigh and shin
# are solved by exact two-bone IK in the side plane (knee forward). Both feet step over the same ground spots with the
# same stride.
import bpy, math
from mathutils import Quaternion, Vector

sc = bpy.data.scenes['Dilo3D']; arm = sc.objects['DiloRig']; P = arm.pose.bones
REST = {b.name: b.matrix_local.copy() for b in arm.data.bones}
PFX = globals().get('PFX', 'dl_')
def xz(v): return Vector((v.x, v.z))
def head(n): return xz(REST[n].to_translation())
def tail(n): return xz(arm.data.bones[n].tail_local)
def ang(v): return math.atan2(v.y, v.x)
def rot_world(a): return Quaternion((0, 1, 0), -a)
def set_rot(n, a):
    q0 = REST[n].to_quaternion(); P[n].rotation_mode = 'QUATERNION'
    P[n].rotation_quaternion = P[n].rotation_quaternion @ (q0.inverted() @ rot_world(a) @ q0)
def set_loc(n, dx, dz):
    q0 = REST[n].to_quaternion(); P[n].location = q0.inverted() @ Vector((dx, 0, dz))
def yaw(n, a):   # turn about the vertical (toward the camera is +)
    q0 = REST[n].to_quaternion(); P[n].rotation_quaternion = P[n].rotation_quaternion @ (q0.inverted() @ Quaternion((0, 0, 1), a) @ q0)
def rot2(v, a):
    c, s = math.cos(a), math.sin(a); return Vector((v.x * c - v.y * s, v.x * s + v.y * c))

LEGS = {'near': ('nThigh', 'nShin', 'nMeta', 'nToe'), 'far': ('fThigh', 'fShin', 'fMeta', 'fToe')}
R = {}
for leg, (t, s, m, o) in LEGS.items():
    H, K, A, B, T = head(t), head(s), head(m), head(o), tail(o)
    R[leg] = dict(H=H, K=K, A=A, B=B, L1=(K - H).length, L2=(A - K).length, Lm=(B - A).length, a1=ang(K - H), a2=ang(A - K), am=ang(B - A), at=ang(T - B), hd=(A - H).length)
ROOT = head('root')

def solve(r, hip, target):
    L1, L2 = r['L1'], r['L2']; d = target - hip
    dist = min(max(d.length, abs(L1 - L2) + 1e-4), L1 + L2 - 1e-4)
    c = (L1 * L1 + dist * dist - L2 * L2) / (2 * L1 * dist); a = math.acos(max(-1, min(1, c)))
    knee = hip + L1 * Vector((math.cos(ang(d) + a), math.sin(ang(d) + a)))   # +a: knee forward
    end = hip + d.normalized() * dist
    return ang(knee - hip), ang(end - knee)

def leg_pose(leg, hip, ball, toe_rot, meta_rot=None):
    """ball: where the ball of the foot is; the metatarsus tilts about it so the hip-heel distance is as at rest
    (or meta_rot sets its tilt). toe_rot: the toes' turn from rest (0 = flat on the ground)."""
    r = R[leg]
    if meta_rot is None:
        # two tilts can give the right hip-heel distance; only the one with the heel behind and above the ball
        # (metatarsus pointing down and forward, -89..-3 deg) is a real foot. The other put the heel in front and
        # threw the thigh into the belly on some frames (the glitching leg).
        best = None
        for k in range(-180, 181):
            am = r['am'] + math.radians(k)
            if not math.radians(-89) <= am <= math.radians(-3): continue
            heel = ball - r['Lm'] * Vector((math.cos(am), math.sin(am)))
            err = abs((heel - hip).length - r['hd'])
            if best is None or err < best[0]: best = (err, am)
        am = best[1]
    else:
        am = r['am'] + meta_rot
    heel = ball - r['Lm'] * Vector((math.cos(am), math.sin(am)))
    a1, a2 = solve(r, hip, heel)
    return a1, a2, am, r['at'] + toe_rot

S = 0.01
# the model's tail curves round toward the camera (2 m at the tip); Ethan wants it straight behind the body. Each tail
# bone turns back by its share of the curve, measured from the bones (12, 17, 29 and 41 deg off straight back)
TAIL_STRAIGHT = globals().get('TAIL_STRAIGHT', {})
JAW0 = globals().get('JAW0', 0.0)   # turn that closes the model's open mouth (Ethan: mouth closed, open only to bite)
JAWS = globals().get('JAWS', 1.0)   # jaw lengthening when shut (only for a model made with its mouth open)
JAWOPEN = globals().get('JAWOPEN', 0.5)   # this model was made with its mouth shut: the turn (rad) that opens it (op 1)
def pose(body, legs, extra=None, yaws=None):
    """body: (dx, dz, pitch); legs: {leg: (ball dx, ball dz, toe_rot[, meta_rot])} offsets of each ball from rest."""
    bx, bz, pitch = body
    for n in P:
        n.rotation_mode = 'QUATERNION'; n.rotation_quaternion = (1, 0, 0, 0); n.location = (0, 0, 0); n.scale = (1, 1, 1)
    set_loc('root', bx, bz); set_rot('root', pitch)
    cp, sp = math.cos(pitch), math.sin(pitch)
    for leg, (t, s, m, o) in LEGS.items():
        r = R[leg]; v = r['H'] - ROOT
        hip = ROOT + Vector((v.x * cp - v.y * sp + bx, v.x * sp + v.y * cp + bz))
        lv = legs.get(leg, (0, 0, 0))
        ball = r['B'] + Vector((lv[0], lv[1]))
        a1, a2, am, at = leg_pose(leg, hip, ball, lv[2], lv[3] if len(lv) > 3 else None)
        d1 = a1 - r['a1']; d2 = a2 - r['a2']; dm = am - r['am']; dt = at - r['at']
        set_rot(t, d1 - pitch); set_rot(s, d2 - d1); set_rot(m, dm - d2); set_rot(o, dt - dm)
    op = (extra or {}).pop('jaw_open', 0.0)
    set_rot('jaw', JAW0 * (1 - op) - op * JAWOPEN); P['jaw'].scale = (1, 1 + (JAWS - 1) * max(0.0, 1 - op), 1)
    for n, a in (extra or {}).items(): set_rot(n, a)
    for n, a in (yaws or {}).items(): yaw(n, a)
    for n, a in TAIL_STRAIGHT.items(): yaw(n, a)

def key(f):
    for n in P:
        n.keyframe_insert('rotation_quaternion', frame=f); n.keyframe_insert('location', frame=f); n.keyframe_insert('scale', frame=f)
def new_action(name):
    a = bpy.data.actions.get(name)
    if a: bpy.data.actions.remove(a)
    arm.animation_data_create(); a = bpy.data.actions.new(name); a.use_fake_user = True; arm.animation_data.action = a
    return a
def smooth(t): return t * t * (3 - 2 * t)

# ---------------- walk ----------------
A = globals().get('STRIDE', 80) * S            # half stride (m): each foot travels 2A per cycle
LIFT = globals().get('LIFTPX', 45) * S
STANCE = 0.58
CENTER = globals().get('CENTER', 5.75)         # where the balls of both feet are centred under the body (x)
NF = 24
def foot(phi):
    """ball x offset from CENTER, lift, toe curl and whether planted, at phase phi (0 = touch-down)."""
    phi %= 1
    if phi < STANCE:
        u = phi / STANCE; return A - 2 * A * u, 0.0, 0.0
    u = (phi - STANCE) / (1 - STANCE); e = smooth(u)
    return -A + 2 * A * e, LIFT * math.sin(math.pi * u) ** 0.8, -math.radians(28) * math.sin(math.pi * u)
new_action(PFX + 'walk')
for i in range(NF):
    phi = i / NF; legs = {}
    for leg, ph in (('near', 0.0), ('far', 0.5)):
        x, z, toe = foot(phi + ph)
        legs[leg] = (CENTER + x - R[leg]['B'].x, z, toe)
    bob = -0.07 * math.cos(4 * math.pi * phi) - 0.06            # lowest when both feet are down
    sway = math.sin(2 * math.pi * phi)
    extra = {'chest': -0.015 * math.cos(4 * math.pi * phi), 'neck': 0.03 * math.cos(4 * math.pi * phi + 0.6), 'head': 0.02 * math.cos(4 * math.pi * phi + 1.0),
             'tail1': 0.025 * math.cos(4 * math.pi * phi + 0.8), 'tail2': 0.03 * math.cos(4 * math.pi * phi + 1.4), 'tail3': 0.035 * math.cos(4 * math.pi * phi + 2.0), 'tail4': 0.04 * math.cos(4 * math.pi * phi + 2.6),
             'nArm': 0.12 * sway, 'fArm': -0.12 * sway, 'nFore': 0.05 * sway, 'fFore': -0.05 * sway}
    yaws = {'tail1': 0.04 * sway, 'tail2': 0.05 * math.sin(2 * math.pi * phi - 0.6), 'tail3': 0.06 * math.sin(2 * math.pi * phi - 1.2), 'tail4': 0.07 * math.sin(2 * math.pi * phi - 1.8)}
    pose((0, bob, -0.02), legs, extra, yaws); key(i + 1)
pose((0, -0.06 - 0.07, -0.02), {leg: (CENTER + foot(ph)[0] - R[leg]['B'].x, foot(ph)[1], foot(ph)[2]) for leg, ph in (('near', 0.0), ('far', 0.5))})
# ---------------- idle: the model's own stance, breathing, tail sway, jaw ----------------
new_action(PFX + 'idle')
for i in range(36):
    t = i / 36 * 2 * math.pi
    pose((0, -0.02 * (1 - math.cos(t)), 0), {}, {'chest': 0.012 * math.sin(t), 'neck': -0.03 * math.sin(t + 0.5), 'head': 0.03 * math.sin(t + 1.0),
         'tail1': 0.015 * math.sin(t - 0.5), 'tail2': 0.02 * math.sin(t - 1.0), 'tail3': 0.03 * math.sin(t - 1.5), 'tail4': 0.04 * math.sin(t - 2.0),
         'nArm': 0.03 * math.sin(t), 'fArm': 0.03 * math.sin(t + 0.4)},
         {'tail2': 0.03 * math.sin(t), 'tail3': 0.04 * math.sin(t - 0.6), 'tail4': 0.05 * math.sin(t - 1.2)})
    key(i + 1)
# ---------------- attack: venom spit ----------------
new_action(PFX + 'attack')
# rear back with the head raised and the crest up, mouth starting to open; then the head and neck snap forward and
# the jaws open wide to spit (frames 9-11, where the game launches the venom), hold, and settle back
# frame: body dx (m), dz, pitch (+ = nose down), neck, head, jaw (0 shut, 1 open), arms reach, tail lift
KEYS = globals().get('ATTACK_KEYS', [
    (1, 0, 0, 0, 0, 0, 0, 0, 0),
    (6, -0.3, -0.03, -0.08, -0.28, -0.12, 0.35, -0.25, 0.1),     # rear back, head high, mouth parting
    (9, 0.32, -0.06, 0.05, 0.06, -0.3, 1.0, 0.2, -0.08),         # snap forward, skull level, jaws wide: spit
    (11, 0.36, -0.07, 0.06, 0.08, -0.28, 1.0, 0.22, -0.1),       # hold while the venom flies
    (14, 0.18, -0.04, 0.03, 0.04, -0.12, 0.35, 0.1, -0.05),
    (17, 0.05, -0.01, 0.01, 0.01, -0.02, 0.0, 0.02, 0.0),
    (20, 0, 0, 0, 0, 0, 0, 0, 0)])
# the feet stay planted: the body lunges over them (balls stay put, the toes stay flat)
for i in range(1, KEYS[-1][0] + 1):
    for (f0, *a), (f1, *b) in zip(KEYS, KEYS[1:]):
        if f0 <= i <= f1:
            t = smooth((i - f0) / max(1, f1 - f0)); v = [u + (w - u) * t for u, w in zip(a, b)]; break
    dx, dz, pitch, nk, hd, jw, reach, tl = v
    # (set_rot turns counter-clockwise as the camera sees it, so nose-down / jaw-open are negative turns)
    pose((dx, dz, -pitch), {}, {'neck': -nk, 'head': -hd, 'jaw_open': jw, 'nArm': reach, 'fArm': reach * 0.9, 'nFore': reach * 0.5, 'fFore': reach * 0.45,
                              'nHand': reach * 0.3, 'fHand': reach * 0.3, 'tail1': tl + pitch * 0.5, 'tail2': tl * 0.6, 'tail3': tl * 0.4})
    key(i)
# ---------------- hit: knocked back ----------------
new_action(PFX + 'hit')
for i in range(12):
    u = i / 11; k = math.sin(math.pi * min(1, u * 1.6)) * (1 - u) ** 0.5
    pose((-0.25 * k, -0.04 * k, 0.08 * k), {}, {'neck': 0.12 * k, 'head': 0.1 * k, 'tail1': 0.06 * k, 'tail2': 0.08 * k, 'nArm': -0.2 * k, 'fArm': -0.2 * k})
    key(i + 1)
arm.animation_data.action = bpy.data.actions[PFX + 'walk']
result = {'legs': {k: {kk: round(vv, 3) for kk, vv in v.items() if isinstance(vv, float)} for k, v in R.items()}}
