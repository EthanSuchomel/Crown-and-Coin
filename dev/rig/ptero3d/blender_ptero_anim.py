# Runs inside Blender after blender_ptero_build.py. Keys the Pterodactyl's actions (all as plain bone rotations):
#  pt_walk  - the flying wingbeat loop (the game's flap): a fast downstroke, the wingtips folding back on the upstroke,
#             the body lifting on each downstroke and the head held steady
#  pt_idle  - a gentler hovering wingbeat
#  pt_attack - rear up with the wings raised, then dive forward and jab the beak down, and flap back up
#  pt_hit   - knocked back with the wings flared, then recovers
# Each wing turns about a hinge along the torso's top side (shoulder to the hip end of the wing root), so the wing root
# stays attached to the body. Angles in degrees: PHI 0 is the wings raised as modelled; 120 is well below the body.
import bpy, math
from mathutils import Quaternion, Vector
sc = bpy.data.scenes['Ptero3D']; arm = sc.objects['PteroRig']; P = arm.pose.bones
PFX = globals().get('PFX', 'pt_')
REST = {b.name: b.matrix_local.copy() for b in arm.data.bones}
def world_rot(n, q_world):
    q0 = REST[n].to_quaternion(); P[n].rotation_mode = 'QUATERNION'; P[n].rotation_quaternion = q0.inverted() @ q_world @ q0
def set_loc(n, v):
    q0 = REST[n].to_quaternion(); P[n].location = q0.inverted() @ Vector(v)
HINGE = {'n': ((4.6, -0.55, 2.3), (1.0, -0.6, 1.6)), 'f': ((4.6, 0.55, 2.3), (1.0, 0.6, 1.6))}
AX = {s: (Vector(a) - Vector(b)).normalized() for s, (a, b) in HINGE.items()}
def wing_q(s, phi):   # near wing: +phi takes the raised wing out to -Y and down; far wing mirrored
    return Quaternion(AX[s], math.radians(phi) * (1 if s == 'n' else -1))
# finger fold: about the wing plane's normal, signed so that + sweeps the wingtip back (toward -X)
FN = {}
for s in 'nf':
    wd = (REST[s + 'Wing'].to_translation() - REST[s + 'Finger'].to_translation()).normalized()
    nrm = wd.cross(Vector((1, 0, 0))).normalized()
    t = REST[s + 'Finger'].to_translation(); tip = Vector(arm.data.bones[s + 'Finger'].tail_local)
    if (Quaternion(nrm, 0.3) @ (tip - t)).x > (tip - t).x: nrm = -nrm
    FN[s] = nrm
def pitch_q(a): return Quaternion((0, 1, 0), -math.radians(a))   # + = nose up, as the side camera sees it
def pose(phi=0.0, fold=0.0, body=(0, 0, 0), neck=0.0, head=0.0, legs=0.0, phi_f=None, fold_f=None):
    for n in P: n.rotation_mode = 'QUATERNION'; n.rotation_quaternion = (1, 0, 0, 0); n.location = (0, 0, 0)
    dx, dz, pt = body; set_loc('root', (dx, 0, dz)); world_rot('root', pitch_q(pt))
    for s, ph, fo in (('n', phi, fold), ('f', phi if phi_f is None else phi_f, fold if fold_f is None else fold_f)):
        world_rot(s + 'Wing', wing_q(s, ph)); world_rot(s + 'Finger', Quaternion(FN[s], math.radians(fo)))
    world_rot('neck', pitch_q(neck)); world_rot('head', pitch_q(head))
    for s in 'nf': world_rot(s + 'Thigh', pitch_q(legs)); world_rot(s + 'Shin', pitch_q(legs * 0.6))
def key(f):
    for n in P: n.keyframe_insert('rotation_quaternion', frame=f); n.keyframe_insert('location', frame=f)
def new_action(name):
    a = bpy.data.actions.get(name)
    if a: bpy.data.actions.remove(a)
    arm.animation_data_create(); a = bpy.data.actions.new(name); arm.animation_data.action = a; return a
def sm(u): u = min(1, max(0, u)); return u * u * (3 - 2 * u)
PHI_UP, PHI_DN = globals().get('PHI_UP', -8), globals().get('PHI_DN', 120)
DOWN = globals().get('DOWN', 0.45)      # share of the beat spent on the downstroke
def beat(t, up=PHI_UP, dn=PHI_DN, fold=28, lift=0.22, pitch=3.0):
    t %= 1.0
    if t < DOWN: u = t / DOWN; phi = up + (dn - up) * sm(u); fo = -4 * math.sin(math.pi * u)
    else: u = (t - DOWN) / (1 - DOWN); phi = dn + (up - dn) * sm(u); fo = fold * math.sin(math.pi * u)
    dz = lift * math.sin(2 * math.pi * (t - 0.12)); pt = pitch * math.sin(2 * math.pi * (t - 0.3))
    return dict(phi=phi, fold=fo, body=(0, dz, pt), neck=-pt * 0.6, head=-pt * 0.4, legs=2.5 * math.sin(2 * math.pi * t))
FLY_N = globals().get('FLY_N', 16)
new_action(PFX + 'walk')
for i in range(FLY_N + 1): pose(**beat(i / FLY_N)); key(i + 1)
new_action(PFX + 'idle')
for i in range(19): pose(**beat(i / 18, dn=95, fold=20, lift=0.15, pitch=2.0)); key(i + 1)
# attack: frame, body dx, dz, pitch, wings phi, fold, neck, head
AK = globals().get('ATTACK_KEYS', [
    (0, 0, 0, 0, PHI_UP, 0, 0, 0),
    (4, -0.4, 0.25, 12, -6, 20, 10, 6),       # rear up, wings raised
    (8, 1.1, -0.45, -22, -10, 38, -18, -14),  # dive forward, beak jabs down (impact)
    (10, 1.0, -0.4, -18, 10, 30, -14, -10),   # hold
    (13, 0.4, -0.1, -4, 110, 0, -4, -2),      # one strong downstroke to climb back
    (16, 0, 0, 0, PHI_UP, 0, 0, 0)])
def lerp(a, b, t): return a + (b - a) * t
new_action(PFX + 'attack')
for i in range(AK[-1][0] + 1):
    for (f0, *a), (f1, *b) in zip(AK, AK[1:]):
        if f0 <= i <= f1:
            t = sm((i - f0) / max(1, f1 - f0)); v = [lerp(x, y, t) for x, y in zip(a, b)]; break
    dx, dz, pt, ph, fo, nk, hd = v
    pose(phi=ph, fold=fo, body=(dx, dz, pt), neck=nk, head=hd, legs=-pt * 0.3); key(i + 1)
new_action(PFX + 'hit')
for i in range(13):
    t = i / 12; k = math.sin(math.pi * min(1, t * 1.7)) * (1 - t)
    pose(phi=PHI_UP + 70 * k, fold=-6 * k, body=(-0.5 * k, 0.15 * k, 14 * k), neck=8 * k, head=10 * k, legs=-8 * k); key(i + 1)
arm.animation_data.action = bpy.data.actions[PFX + 'walk']
for a in bpy.data.actions:
    if a.name.startswith(PFX): a.use_fake_user = True
result = {'actions': [a.name for a in bpy.data.actions if a.name.startswith(PFX)], 'fold_axes': {s: [round(c, 3) for c in v] for s, v in FN.items()}}
