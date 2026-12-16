# Runs inside Blender (scene Stego3D, rig StegoRig, after blender_stego_build.py). Keys the Stegosaurus "big swing"
# attack in full 3D and bakes it to plain bone rotations as st_attack (so it renders and exports like the others).
#
# The swing (Ethan, 2026-12-15): the whole tail swings from behind the Stegosaurus round to in front of it, and the
# whole body goes into it. Wind-up: it crouches and cocks the tail away to the far side. Swing: the hips swing round
# toward the camera (the body turns about its planted front feet), the back legs step round with them, and the tail
# whips round in front of the body until the spikes are out past the head. Then it follows through and steps back.
#
# How: the legs use Blender IK (each ankle follows a target that stays planted on the ground, poles keep knees
# forward and elbows back) and each foot copies its target's turn, so planted feet don't slide or twist. The body,
# neck, head and tail are turned bone by bone. Everything is then baked to keyframes and the helpers removed.
import bpy, math
from mathutils import Vector, Matrix

sc = bpy.data.scenes['Stego3D']; bpy.context.window.scene = sc
arm = sc.objects['StegoRig']; P = arm.pose.bones; B = arm.data.bones
low = sc.objects['StegoLow']
NAME = globals().get('ACTION', 'st_attack')
PIVOT = Vector(globals().get('PIVOT', (6.6, -0.3, 0.0)))      # the body turns about the planted front feet
LEGS = {'nH': ('nThigh', 'nShin', 'nFoot', 'root', 1), 'fH': ('fThigh', 'fShin', 'fFoot', 'root', 1),
        'nF': ('nUp', 'nFore', 'nPaw', 'chest', -1), 'fF': ('fUp', 'fFore', 'fPaw', 'chest', -1)}
TAILS = ['tail1', 'tail2', 'tail3', 'tail4']
# key poses: frame: (body turn deg (+ = hips toward the camera), chest turn back (share of body turn), crouch m,
#                    body pitch deg (+ = nose down), tail yaw deg (+ = round toward the camera and forward),
#                    tail lift deg (+ = up), head look-back (share of the body turn the neck/head undo))
KEYS = globals().get('SWING_KEYS', [
    (1, 0, 0.0, 0.0, 0, 0, 0, 0.0),
    (7, -8, 0.3, -0.14, 2, -40, 15, 0.6),      # wind-up: crouch, tail raised and cocked away to the far side
    (10, 18, 0.3, -0.10, 1, 30, -10, 0.7),     # the swing starts: hips and tail come round
    (12, 48, 0.3, -0.04, 0, 130, -35, 0.85),   # the tail comes round in front of the body, dropping level
    (13, 58, 0.3, -0.02, -1, 170, -45, 0.9),   # impact: the spikes reach the neck and head
    (15, 62, 0.3, -0.02, -1, 185, -45, 0.9),   # follow-through
    (19, 58, 0.3, -0.04, 0, 175, -40, 0.9),    # hold
    (25, 20, 0.3, -0.06, 0, 50, -15, 0.6),     # coming back
    (30, 0, 0.0, 0.0, 0, 0, 0, 0.0)])
TAIL_SHARE = globals().get('TAIL_SHARE', [0.35, 0.3, 0.2, 0.15])   # most of the turn near the base: a long sweeping arc
LIFT_SHARE = [0.4, 0.3, 0.2, 0.1]
# back feet: (leg, lift-off frame, landing frame, body turn they land at) — they step round with the hips, then back
STEPS = globals().get('STEPS', [('nH', 8, 12, 58), ('fH', 9, 13, 58), ('nH', 21, 26, 0), ('fH', 23, 28, 0)])
STEP_H = globals().get('STEP_H', 0.4)
N = KEYS[-1][0]

def smooth(t): return t * t * (3 - 2 * t)
def at(f):
    for (f0, *a), (f1, *b) in zip(KEYS, KEYS[1:]):
        if f0 <= f <= f1:
            t = smooth((f - f0) / max(1, f1 - f0)); return [u + (v - u) * t for u, v in zip(a, b)]
    return list(KEYS[-1][1:])
def spin(p, deg):   # a ground point turned with the body about the pivot
    return PIVOT + Matrix.Rotation(math.radians(deg), 3, 'Z') @ (Vector(p) - PIVOT)

# ---- clean up helpers from an earlier run, rest pose ----
for o in [o for o in sc.objects if o.name.startswith('swing_')]: bpy.data.objects.remove(o)
for pb in P:
    for c in list(pb.constraints):
        if c.name.startswith('swing_'): pb.constraints.remove(c)
    pb.rotation_mode = 'QUATERNION'; pb.rotation_quaternion = (1, 0, 0, 0); pb.location = (0, 0, 0)
if arm.animation_data: arm.animation_data.action = None
arm.animation_data_create()
mods = [(m, m.show_viewport) for m in low.modifiers]
for m, _ in mods: m.show_viewport = False          # fast: don't deform the 63k mesh while keying and baking
bpy.context.view_layer.update()

def new_empty(name, mat, parent_bone=None):
    e = bpy.data.objects.new(name, None); e.empty_display_size = 0.25; sc.collection.objects.link(e)
    if parent_bone:
        e.parent = arm; e.parent_type = 'BONE'; e.parent_bone = parent_bone
    bpy.context.view_layer.update(); e.matrix_world = mat; bpy.context.view_layer.update()
    return e

TGT, REST_A, FOOT_M = {}, {}, {}
for leg, (u, l, f, par, side) in LEGS.items():
    FOOT_M[leg] = arm.matrix_world @ B[f].matrix_local          # the foot's rest place and turn
    REST_A[leg] = FOOT_M[leg].to_translation()
    TGT[leg] = new_empty('swing_ik_' + leg, FOOT_M[leg].copy())
    knee = arm.matrix_world @ B[l].head_local
    pole = new_empty('swing_pole_' + leg, Matrix.Translation(knee + Vector((1.6 * side, 0, 0))), par)
    ik = P[l].constraints.new('IK'); ik.name = 'swing_ik'; ik.target = TGT[leg]; ik.pole_target = pole; ik.chain_count = 2
    cr = P[f].constraints.new('COPY_ROTATION'); cr.name = 'swing_foot'; cr.target = TGT[leg]
    # the pole angle that keeps the rest pose exactly: try them all, keep the best
    best = None
    for k in range(-180, 180, 5):
        ik.pole_angle = math.radians(k); bpy.context.view_layer.update()
        err = ((arm.matrix_world @ P[l].head) - knee).length
        if best is None or err < best[1]: best = (k, err)
    for k in [best[0] + d * 0.5 for d in range(-10, 11)]:
        ik.pole_angle = math.radians(k); bpy.context.view_layer.update()
        err = ((arm.matrix_world @ P[l].head) - knee).length
        if err < best[1]: best = (k, err)
    ik.pole_angle = math.radians(best[0])
    TGT[leg]['pole_err'] = best[1]

def turn(n, deg, axis=(0, 0, 1)):
    if abs(deg) < 1e-6: return
    bpy.context.view_layer.update()
    M = P[n].matrix.copy(); h = M.to_translation()
    P[n].matrix = Matrix.Translation(h) @ Matrix.Rotation(math.radians(deg), 4, Vector(axis)) @ Matrix.Translation(-h) @ M

def body(f):
    yaw, chest_back, dz, pitch, tyaw, tlift, look = at(f)
    for pb in P:
        pb.rotation_quaternion = (1, 0, 0, 0); pb.location = (0, 0, 0)
    bpy.context.view_layer.update()
    R0 = B['root'].matrix_local; h = R0.to_translation()
    M = (Matrix.Translation(PIVOT) @ Matrix.Rotation(math.radians(yaw), 4, 'Z') @ Matrix.Translation(-PIVOT)
         @ Matrix.Translation((0, 0, dz)) @ Matrix.Translation(h) @ Matrix.Rotation(math.radians(pitch), 4, 'Y') @ Matrix.Translation(-h) @ R0)
    P['root'].matrix = M
    turn('chest', -yaw * chest_back)                         # the front half turns less: the spine bends into the swing
    back = -yaw * (1 - chest_back) * look                     # the neck and head keep looking at the enemy
    turn('neck', back * 0.5); turn('head', back * 0.5)
    for k, n in enumerate(TAILS):
        turn(n, tyaw * TAIL_SHARE[k])
        bpy.context.view_layer.update()
        d = (P[n].tail - P[n].head).normalized(); ax = d.cross(Vector((0, 0, 1)))
        if ax.length > 1e-4: turn(n, tlift * LIFT_SHARE[k], ax.normalized())
    bpy.context.view_layer.update()
    for n in ['root', 'chest', 'neck', 'head'] + TAILS:
        P[n].keyframe_insert('rotation_quaternion', frame=f); P[n].keyframe_insert('location', frame=f)

def feet(f):
    for leg in LEGS:
        place = FOOT_M[leg]; z_up = 0.0; turned = 0.0
        if leg in ('nH', 'fH'):
            done = [s for s in STEPS if s[0] == leg and s[2] <= f]
            prev = done[-1][3] if done else 0.0                 # where it stands now (body turn it last landed at)
            cur = [s for s in STEPS if s[0] == leg and s[1] < f < s[2]]
            turned = prev
            if cur:
                _, f0, f1, to = cur[0]
                before = [s for s in STEPS if s[0] == leg and s[2] <= f0]; frm = before[-1][3] if before else 0.0
                t = (f - f0) / (f1 - f0); turned = frm + (to - frm) * smooth(t); z_up = STEP_H * math.sin(math.pi * t)
        loc = spin(place.to_translation(), turned) + Vector((0, 0, z_up))
        M = Matrix.Translation(loc) @ Matrix.Rotation(math.radians(turned), 4, 'Z') @ place.to_3x3().to_4x4()
        TGT[leg].matrix_world = M
        TGT[leg].keyframe_insert('location', frame=f); TGT[leg].keyframe_insert('rotation_euler', frame=f)

src = bpy.data.actions.new('swing_src'); arm.animation_data.action = src
for f in range(1, N + 1):
    sc.frame_set(f); body(f); feet(f)
# ---- bake to plain keys ----
for o in sc.objects: o.select_set(False)
bpy.context.view_layer.objects.active = arm; arm.select_set(True)
bpy.ops.object.mode_set(mode='POSE')
for pb in P:
    try: pb.select = True
    except Exception: pass
    try: pb.bone.select = True
    except Exception: pass
bpy.ops.nla.bake(frame_start=1, frame_end=N, only_selected=False, visual_keying=True, clear_constraints=False,
                 clear_parents=False, use_current_action=False, bake_types={'POSE'})
bpy.ops.object.mode_set(mode='OBJECT')
baked = arm.animation_data.action
old = bpy.data.actions.get(NAME)
if old and old != baked: bpy.data.actions.remove(old)
baked.name = NAME; baked.use_fake_user = True
# ---- remove the helpers; the rig is plain again ----
pole_err = {leg: round(TGT[leg]['pole_err'], 4) for leg in LEGS}
for pb in P:
    for c in list(pb.constraints):
        if c.name.startswith('swing_'): pb.constraints.remove(c)
for o in [o for o in sc.objects if o.name.startswith('swing_')]: bpy.data.objects.remove(o)
bpy.data.actions.remove(src)
for m, v in mods: m.show_viewport = v
arm.animation_data.action = baked
try: arm.animation_data.action_slot = baked.slots[0]
except Exception: pass
result = {'action': baked.name, 'frames': N, 'pole_err_m': pole_err}
