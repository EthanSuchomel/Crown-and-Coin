# Runs inside Blender after blender_tank_setup.py and blender_tank_render.py (scene Tank3D, camera TankCam).
# Ethan 2026-12-17: "make the laser cannon portion look more glass like and have more animated electricity around it".
#   - the cone becomes glass: see-through, bright at its edges, a highlight along the top; the model's glow lines stay as veins
#   - a glowing energy core runs down the middle of the cone (white-hot centre, red edges: Blue's copy is recoloured later)
#   - lightning: real 3D arcs (white) crackling between the rings, over the glass, inside it round the core and off the orb,
#     new every frame. Idle: a few thin arcs (IDLE_N frames). Firing: many thick ones (FIRE_N frames).
# Each frame is rendered twice: the cannon (v2_cannon_{idle,fire}_N.png) and a glow mask (arcs + core only, the rings and orb
# hiding what is behind them: v2_glow_..png) that the post step turns into a team-coloured glow.
import bpy, os, numpy as np
from mathutils import Vector
SRC = globals().get('SRC', r'C:\Users\ethan\Documents\CrownAndCoin-Godot\art3d\lasertank3d\src')
OUT = globals().get('OUT', os.path.join(SRC, '..', 'renders')); PFX = globals().get('PFX', 'v2_')
IDLE_N, FIRE_N = globals().get('IDLE_N', 8), globals().get('FIRE_N', 6)
S, YMIN = 10.0, -0.33102
B = lambda g: np.array([S * g[2], S * g[0], S * (g[1] - YMIN)])          # GLB point -> Blender
sc = bpy.context.scene; cann = sc.objects['TankCannon']; body = sc.objects['TankBody']
sc.eevee.taa_render_samples = globals().get('SAMPLES', 64)
# ---- the cannon's axis and shape (measured from the model, GLB units) ----
BASE, ORB, ORB_R = B((0.015, 0.140, -0.297)), B((0.0325, 0.1137, 0.4478)), 0.0526 * S   # orb: least-squares sphere fit
AX = ORB - BASE; LEN = np.linalg.norm(AX); U = AX / LEN
E1 = np.cross(U, [0, 0, 1.0]); E1 /= np.linalg.norm(E1); E2 = np.cross(U, E1)
PROF_T = np.array([0, .067, .133, .2, .267, .333, .4, .467, .533, .6, .667, .733, .8, .867, .933, 1.0])
PROF_R = np.array([.0917, .0938, .1009, .0944, .0864, .0801, .0738, .0677, .0615, .0551, .0487, .0422, .0342, .0351, .0506, .0506]) * S
rad = lambda t: np.interp(t, PROF_T, PROF_R)
RINGS = [(0.30, 0.151 * S), (0.60, 0.114 * S), (0.83, 0.0715 * S)]    # (place along the axis, outer radius)
ring_t = [r[0] for r in RINGS]
def surf(t, th, r): return BASE + U * (t * LEN) + r * (np.cos(th) * E1 + np.sin(th) * E2)
# ---- materials ----
vc = np.load(os.path.join(SRC, 'tank_cannon_vc.npy')); D = np.load(os.path.join(SRC, 'tank_data.npz'))
lab = D['labels'][vc]                                                   # 1 cone, 2 rings, 3 orb
me = cann.data; lv = np.zeros(len(me.polygons) * 3, np.int32); me.loops.foreach_get('vertex_index', lv)
flab = lab[lv.reshape(-1, 3)].max(1)
UNLIT = me.materials[0]; img = None
for n in UNLIT.node_tree.nodes:
    if n.bl_idname == 'ShaderNodeTexImage': img = n.image
def newmat(name):
    m = bpy.data.materials.get(name)
    if m: bpy.data.materials.remove(m)
    m = bpy.data.materials.new(name); m.use_nodes = True; m.node_tree.nodes.clear(); return m, m.node_tree.nodes, m.node_tree.links
def glass_mat(name='tank_glass', veins=True, a0=0.16, fpow=1.6, hl_at=0.86, hl_k=10.0):
    m, N, L = newmat(name)
    out = N.new('ShaderNodeOutputMaterial'); mix = N.new('ShaderNodeMixShader'); tr = N.new('ShaderNodeBsdfTransparent'); em = N.new('ShaderNodeEmission')
    tex = N.new('ShaderNodeTexImage'); tex.image = img; tex.interpolation = 'Cubic'
    lw = N.new('ShaderNodeLayerWeight'); lw.inputs['Blend'].default_value = 0.35
    def mth(op, a, b=None, clamp=True):
        n = N.new('ShaderNodeMath'); n.operation = op; n.use_clamp = clamp
        for i, v in enumerate((a, b)):
            if v is None: continue
            if isinstance(v, (int, float)): n.inputs[i].default_value = v
            else: L.new(v, n.inputs[i])
        return n.outputs[0]
    fres = mth('POWER', lw.outputs['Facing'], fpow)                                   # 0 facing the camera, 1 at the edges
    sep = N.new('ShaderNodeSeparateColor'); L.new(tex.outputs['Color'], sep.inputs[0])
    mx = mth('MAXIMUM', sep.outputs[1], sep.outputs[2], False)
    vein = mth('MULTIPLY', mth('SUBTRACT', mth('SUBTRACT', sep.outputs[0], mx, False), 0.08, False), 4.0 if veins else 0.0)   # the model's red glow lines
    geo = N.new('ShaderNodeNewGeometry'); dp = N.new('ShaderNodeVectorMath'); dp.operation = 'DOT_PRODUCT'
    L.new(geo.outputs['Normal'], dp.inputs[0]); dp.inputs[1].default_value = (0.25, -0.45, 0.86)
    hl = mth('MULTIPLY', mth('SUBTRACT', dp.outputs['Value'], hl_at, False), hl_k)     # a highlight along the top of the glass
    tint = N.new('ShaderNodeRGB'); tint.outputs[0].default_value = (0.42, 0.62, 0.78, 1)
    white = N.new('ShaderNodeRGB'); white.outputs[0].default_value = (0.92, 0.97, 1.0, 1)
    c1 = N.new('ShaderNodeMix'); c1.data_type = 'RGBA'; L.new(fres, c1.inputs['Factor']); L.new(tint.outputs[0], c1.inputs[6]); L.new(white.outputs[0], c1.inputs[7])
    c2 = N.new('ShaderNodeMix'); c2.data_type = 'RGBA'; L.new(hl, c2.inputs['Factor']); L.new(c1.outputs[2], c2.inputs[6]); L.new(white.outputs[0], c2.inputs[7])
    vcol = N.new('ShaderNodeMix'); vcol.data_type = 'RGBA'; vcol.blend_type = 'MULTIPLY'; vcol.inputs['Factor'].default_value = 1
    L.new(tex.outputs['Color'], vcol.inputs[6]); vcol.inputs[7].default_value = (1.6, 1.6, 1.6, 1)
    c3 = N.new('ShaderNodeMix'); c3.data_type = 'RGBA'; L.new(vein, c3.inputs['Factor']); L.new(c2.outputs[2], c3.inputs[6]); L.new(vcol.outputs[2], c3.inputs[7])
    L.new(c3.outputs[2], em.inputs['Color'])
    a = mth('ADD', mth('ADD', mth('ADD', a0, mth('MULTIPLY', fres, 0.75), False), vein, False), mth('MULTIPLY', hl, 0.7, False))
    L.new(a, mix.inputs[0]); L.new(tr.outputs[0], mix.inputs[1]); L.new(em.outputs[0], mix.inputs[2]); L.new(mix.outputs[0], out.inputs['Surface'])
    try: m.surface_render_method = 'DITHERED'
    except Exception: pass
    return m
def flat(name, rgb, kind='Emission'):
    m, N, L = newmat(name); out = N.new('ShaderNodeOutputMaterial')
    if kind == 'Holdout': s = N.new('ShaderNodeHoldout')
    elif kind == 'Transparent': s = N.new('ShaderNodeBsdfTransparent')
    else: s = N.new('ShaderNodeEmission'); s.inputs['Color'].default_value = (*rgb, 1)
    L.new(s.outputs[0], out.inputs['Surface']); return m
def core_mat():   # white-hot down the middle, red toward its edges
    m, N, L = newmat('tank_core'); out = N.new('ShaderNodeOutputMaterial'); em = N.new('ShaderNodeEmission')
    lw = N.new('ShaderNodeLayerWeight'); lw.inputs['Blend'].default_value = 0.5
    pw = N.new('ShaderNodeMath'); pw.operation = 'POWER'; L.new(lw.outputs['Facing'], pw.inputs[0]); pw.inputs[1].default_value = 0.35
    mix = N.new('ShaderNodeMix'); mix.data_type = 'RGBA'; L.new(pw.outputs[0], mix.inputs['Factor'])
    mix.inputs[6].default_value = (1, 0.9, 0.85, 1); mix.inputs[7].default_value = (1, 0.1, 0.05, 1)
    L.new(mix.outputs[2], em.inputs['Color']); L.new(em.outputs[0], out.inputs['Surface']); return m
GLASS, CORE, ARC = glass_mat(), core_mat(), flat('tank_arc', (1, 1, 1))
HOLD, CLEAR = flat('tank_hold', None, 'Holdout'), flat('tank_clear', None, 'Transparent')
ORBG = glass_mat('tank_orb_glass', veins=False, a0=0.06, fpow=2.2, hl_at=0.93, hl_k=25.0)   # the orb: clear glass marble, sharp highlight
while len(me.materials) > 1: me.materials.pop()
me.materials.append(GLASS); me.materials.append(CLEAR)   # slot 2: the model's own orb, hidden (replaced by TankOrbGlass)
me.polygons.foreach_set('material_index', np.where(flab == 3, 2, (flab == 1).astype(np.int32)).astype(np.int32)); me.update()   # cone and orb are glass (orb: Ethan 2026-12-17)
# ---- the energy core ----
def core_obj(r0, r1):
    o = sc.objects.get('TankCore')
    if o: bpy.data.objects.remove(o)
    bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=1, depth=1); o = bpy.context.active_object; o.name = 'TankCore'
    m = o.data; co = np.zeros(len(m.vertices) * 3); m.vertices.foreach_get('co', co); co = co.reshape(-1, 3)
    t = np.where(co[:, 2] > 0, 1 - ORB_R * 0.7 / LEN, 0.03); r = np.where(co[:, 2] > 0, r1, r0)
    P = BASE + np.outer(t * LEN, U) + (co[:, 0:1] * E1 + co[:, 1:2] * E2) * r[:, None]
    o.location = (0, 0, 0); m.vertices.foreach_set('co', P.ravel()); m.update(); m.materials.append(CORE); return o
def orb_glass():   # the model's orb has inner faces that show through clear glass: a clean sphere of the same size and place
    o = sc.objects.get('TankOrbGlass')
    if o: bpy.data.objects.remove(o)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=48, ring_count=24, radius=ORB_R, location=tuple(ORB)); o = bpy.context.active_object; o.name = 'TankOrbGlass'
    bpy.ops.object.shade_smooth(); o.data.materials.append(ORBG); return o
def orb_core(r):   # a glowing ball of energy inside the glass orb
    o = sc.objects.get('TankOrbCore')
    if o: bpy.data.objects.remove(o)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=24, ring_count=12, radius=r, location=tuple(ORB)); o = bpy.context.active_object; o.name = 'TankOrbCore'
    o.data.materials.append(CORE); return o
# ---- lightning ----
def bolt(a, b, rng, rough=0.22, levels=5, keep=None):
    pts = [np.array(a), np.array(b)]
    for lv_ in range(levels):
        nxt = [pts[0]]
        for p, q in zip(pts[:-1], pts[1:]):
            d = q - p; l = np.linalg.norm(d); n = np.cross(d, rng.normal(size=3)); n /= (np.linalg.norm(n) + 1e-9)
            m = (p + q) / 2 + n * l * rough * rng.uniform(-1, 1)
            if keep: m = keep(m)
            nxt += [m, q]
        pts = nxt
    return np.array(pts)
def axial(p):   # (t along the axis, distance from it, angle)
    v = p - BASE; t = v @ U / LEN; w = v - U * (t * LEN); return t, np.linalg.norm(w), np.arctan2(w @ E2, w @ E1)
def outside(m, margin=0.05):
    t, r, th = axial(m); rr = max(r, rad(np.clip(t, 0, 1)) + margin); return surf(t, th, rr)
def inside(m):
    t, r, th = axial(m); rr = min(max(r, 0.22), max(0.25, rad(np.clip(t, 0, 1)) - 0.12)); return surf(t, th, rr)
def arcs(rng, fire):
    L_ = []
    n_ring = rng.integers(8, 12) if fire else rng.integers(2, 5)
    for _ in range(n_ring):   # ring to ring (or turret face to ring 1), over the outside of the glass
        i = rng.integers(0, 4) if fire else rng.integers(0, 3)
        t0, r0 = (0.04, rad(0.04) + 0.03) if i == 0 else RINGS[i - 1]
        t1, r1 = RINGS[i] if i < 3 else (0.97, ORB_R)
        th = rng.uniform(0, 2 * np.pi); dth = rng.uniform(-1.4, 1.4)
        a = surf(t0, th, r0 * 0.97); b = surf(t1, th + dth, r1 * 0.97)
        p = bolt(a, b, rng, 0.25, 5, lambda m: outside(m, 0.06)); L_.append((p, 1.0))
        for _ in range(rng.integers(0, 3 if fire else 2)):   # forks
            k = rng.integers(4, len(p) - 4); t, r, th2 = axial(p[k]); e = surf(np.clip(t + rng.uniform(-.08, .08), 0, 1), th2 + rng.uniform(-.8, .8), r + rng.uniform(.15, .45))
            L_.append((bolt(p[k], e, rng, 0.3, 3), 0.6))
    for _ in range(rng.integers(3, 6) if fire else rng.integers(1, 3)):   # crawling over the glass between the rings
        t0 = rng.uniform(0.05, 0.8); t1 = np.clip(t0 + rng.uniform(0.1, 0.25), 0, 0.92); th = rng.uniform(0, 2 * np.pi)
        a = surf(t0, th, rad(t0) + 0.04); b = surf(t1, th + rng.uniform(-1.5, 1.5), rad(t1) + 0.04)
        L_.append((bolt(a, b, rng, 0.18, 4, lambda m: outside(m, 0.03)), 0.8))
    for _ in range(rng.integers(2, 5) if fire else rng.integers(1, 3)):   # inside the glass, round the core
        t0 = rng.uniform(0.05, 0.5); t1 = np.clip(t0 + rng.uniform(0.2, 0.45), 0, 0.92); th = rng.uniform(0, 2 * np.pi)
        a = surf(t0, th, 0.25); b = surf(t1, th + rng.uniform(-3, 3), 0.25)
        L_.append((bolt(a, b, rng, 0.25, 5, inside), 0.75))
    if fire or rng.random() < 0.5:   # sparks off the orb
        for _ in range(rng.integers(3, 6) if fire else 1):
            d = rng.normal(size=3); d += U * (1.2 if fire else 0.2); d /= np.linalg.norm(d)
            a = ORB + d * ORB_R * 0.95; b = ORB + d * ORB_R * rng.uniform(2.0, 3.6 if fire else 2.6)
            L_.append((bolt(a, b, rng, 0.3, 3), 0.7))
    return L_
def arc_obj(L_, width):
    o = sc.objects.get('TankArcs')
    if o: bpy.data.objects.remove(o)
    cu = bpy.data.curves.new('TankArcs', 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = width; cu.bevel_resolution = 2
    for p, w in L_:
        sp = cu.splines.new('POLY'); sp.points.add(len(p) - 1)
        co = np.c_[p, np.ones(len(p))]; sp.points.foreach_set('co', co.ravel())
        rad_ = np.linspace(1, 0.35, len(p)) * w; sp.points.foreach_set('radius', rad_)
    o = bpy.data.objects.new('TankArcs', cu); sc.collection.objects.link(o); cu.materials.append(ARC); return o
def render(path):
    sc.render.filepath = path; bpy.ops.render.render(write_still=True)
body.hide_render = True; cann.hide_render = False
OG = orb_glass()
done = []
for kind, n, seed0 in (('idle', IDLE_N, 100), ('fire', FIRE_N, 200)):
    for i in range(n):
        rng = np.random.default_rng(seed0 + i); fire = kind == 'fire'
        pulse = 1 + 0.25 * np.sin(i / n * 2 * np.pi * (2 if fire else 1))
        core = core_obj((0.20 if fire else 0.13) * pulse, (0.12 if fire else 0.08) * pulse)
        arcs_o = arc_obj(arcs(rng, fire), 0.034 if fire else 0.026)
        oc = orb_core(ORB_R * (0.55 if fire else 0.38) * (1 + 0.18 * np.sin(i * 2.3)))
        OG.hide_render = False; me.materials[0] = UNLIT; me.materials[1] = GLASS; arcs_o.hide_render = False; core.hide_render = False; oc.hide_render = False
        render(os.path.join(OUT, f'{PFX}cannon_{kind}_{i}.png'))
        OG.hide_render = True; me.materials[0] = HOLD; me.materials[1] = CLEAR                    # glow mask: arcs and core only
        render(os.path.join(OUT, f'{PFX}glow_{kind}_{i}.png')); done.append(f'{kind}_{i}')
OG.hide_render = False; me.materials[0] = UNLIT; me.materials[1] = GLASS; body.hide_render = False
from bpy_extras.object_utils import world_to_camera_view
v = world_to_camera_view(sc, sc.camera, Vector(ORB)); result = {'done': done, 'muzzle': [round(v.x, 4), round(1 - v.y, 4)]}
