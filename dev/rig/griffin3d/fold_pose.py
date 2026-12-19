import bpy, mathutils, math
from mathutils import Vector, Matrix
sc = bpy.data.scenes['Griffin rig']; arm = sc.objects['Griffin bones']; ad = arm.data
CFG = globals().get('CFG', {})
def frame_map(a0, n0, a1, n1):
    a0 = a0.normalized(); n0 = (n0 - n0.dot(a0) * a0).normalized(); b0 = a0.cross(n0)
    a1 = a1.normalized(); n1 = (n1 - n1.dot(a1) * a1).normalized(); b1 = a1.cross(n1)
    M0 = Matrix((a0, n0, b0)).transposed(); M1 = Matrix((a1, n1, b1)).transposed()
    return M1 @ M0.transposed()
def rigid(R, h_rest, h_new):
    return Matrix.Translation(h_new) @ R.to_4x4() @ Matrix.Translation(-h_rest)
def side_plane_rot(v, deg, sideaxis):
    return Matrix.Rotation(math.radians(deg), 3, sideaxis) @ v
WN = {'Near': Vector((-0.9276, -0.3467, -0.1395)), 'Far': Vector((0.9382, -0.0290, -0.3450))}
fr = CFG.get('frame', 1); sc.frame_set(fr)
M = {}   # armature-space pose matrices for every bone we set
for side, sg in (('Near', -1), ('Far', 1)):
    c = CFG[side]
    up = ad.bones[side + ' wing upper arm']; fa = ad.bones[side + ' wing forearm']; hd = ad.bones[side + ' wing hand']
    P = up.head_local.copy(); E = up.tail_local.copy(); W = fa.tail_local.copy(); Ht = hd.tail_local.copy()
    n0 = WN[side]; nt = Vector((-sg, 0, 0))        # the wing's under face turns in against the body (upper face out)
    Wt = Vector(c['wrist']); Tt = Vector(c['tip'])
    # elbow: two-bone reach from the shoulder to the wrist target, bending up and back
    L1 = (E - P).length; L2 = (W - E).length; d = Wt - P; D = min(d.length, (L1 + L2) * 0.999); u = d.normalized()
    pole = Vector(c.get('pole', (0, 1, 1))); pole = (pole - pole.dot(u) * u).normalized()
    a = (L1 * L1 - L2 * L2 + D * D) / (2 * D); h = math.sqrt(max(L1 * L1 - a * a, 0)); Et = P + u * a + pole * h
    Wt = P + u * D if d.length > D else Wt
    R1 = frame_map(E - P, n0, Et - P, nt); M[up.name] = rigid(R1, P, P)
    R2 = frame_map(W - E, n0, Wt - Et, nt); M[fa.name] = rigid(R2, E, Et)
    R3 = frame_map(Ht - W, n0, Tt - Wt, nt); M[hd.name] = rigid(R3, W, Wt)
    back = (Tt - Wt).normalized()
    # feathers: the fan closes toward the hand's line (pointing back along the body), keeping a little of its spread,
    # and stacking each a hair further in, so the outer (primary) feathers tuck under the inner ones
    feath = sorted([b for b in ad.bones if b.name.startswith(side + ' feather')], key=lambda b: int(b.name.split()[-1]))
    for k, b in enumerate(feath):
        par = b.parent; Mp = M[par.name]
        h_rest = b.head_local.copy(); h_new = Mp @ h_rest
        # the feather's rest angle from the hand line, in the wing's plane
        ax0 = (b.tail_local - b.head_local).normalized(); ref0 = (Ht - W).normalized()
        nn = (n0 - n0.dot(ref0) * ref0).normalized()
        ang = math.atan2(ref0.cross(ax0).dot(nn), ref0.dot(ax0))
        tgt = Matrix.Rotation(ang * c.get('spread', 0.2), 3, nt) @ back
        h_new = h_new + nt * (c.get('stack', 0.003) * (len(feath) - k))
        R = frame_map(ax0, n0, tgt, nt); M[b.name] = rigid(R, h_rest, h_new)
# apply (parents first) and key
order = [b for b in ad.bones if b.name in M]
order.sort(key=lambda b: len(b.parent_recursive))
for b in order:
    pb = arm.pose.bones[b.name]; pb.matrix = M[b.name] @ b.matrix_local; bpy.context.view_layer.update()
for b in order:
    pb = arm.pose.bones[b.name]
    for path in ('location', 'rotation_quaternion', 'scale'): pb.keyframe_insert(path, frame=fr, group=b.name)
result = {'set': len(order)}
