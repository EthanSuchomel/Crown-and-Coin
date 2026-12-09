# Runs inside Blender (5.x). Builds the 1:1 Triceratops scene from src/trike3d.npz and the part textures:
# meshes with skin weights, an armature at the joints Ethan placed, unlit art materials with soft rim shading,
# and an orthographic side camera that lines up pixel-for-pixel with the art.
import bpy, json, math, os
import numpy as np
from mathutils import Matrix, Quaternion, Vector

D = r'C:\Users\ethan\Documents\CrownAndCoin-Godot\art3d\triceratops'
SRC = os.path.join(D, 'src')
Z = np.load(os.path.join(SRC, 'trike3d.npz'))
META = json.loads(str(Z['joints']))
J, PAR, S, W, H = META['joints'], META['parents'], META['S'], META['W'], META['H']
PARTS = ['farHind', 'farFront', 'body', 'nearHind', 'nearFront']

# a scene of its own, so whatever else is open is left alone
sc = bpy.data.scenes.get('Triceratops') or bpy.data.scenes.new('Triceratops')
bpy.context.window.scene = sc
for o in list(sc.collection.all_objects):
    bpy.data.objects.remove(o, do_unlink=True)
for coll in (bpy.data.meshes, bpy.data.armatures, bpy.data.materials, bpy.data.cameras, bpy.data.images):
    for b in list(coll):
        if b.users == 0:
            coll.remove(b)

# ---------- armature ----------
arm_d = bpy.data.armatures.new('TrikeRig')
arm = bpy.data.objects.new('TrikeRig', arm_d)
sc.collection.objects.link(arm)
bpy.context.view_layer.objects.active = arm
bpy.ops.object.mode_set(mode='EDIT')
kids = {}
for n, p in PAR.items():
    if p:
        kids.setdefault(p, []).append(n)
LEAF_DIR = {'nFoot': (0.25, 0, -0.55), 'fFoot': (0.25, 0, -0.55), 'nPaw': (0.25, 0, -0.5), 'fPaw': (0.25, 0, -0.5),
            'tail4': (-0.4, 0, 0), 'jaw': (0.4, 0, -0.1), 'head': (0.5, 0, 0)}
CHILD = {'root': 'tail1', 'chest': 'neck', 'neck': 'head', 'head': 'jaw', 'tail1': 'tail2', 'tail2': 'tail3', 'tail3': 'tail4',
         'nThigh': 'nShin', 'nShin': 'nFoot', 'fThigh': 'fShin', 'fShin': 'fFoot', 'nUp': 'nFore', 'nFore': 'nPaw', 'fUp': 'fFore', 'fFore': 'fPaw'}
eb = {}
for n in J:
    b = arm_d.edit_bones.new(n)
    b.head = Vector(J[n])
    if n in CHILD and CHILD[n] in J and n not in ('root', 'head'):
        b.tail = Vector(J[CHILD[n]])
    else:
        d = LEAF_DIR.get(n, (0.3, 0, 0))
        b.tail = b.head + Vector(d)
    b.roll = 0
    eb[n] = b
for n, p in PAR.items():
    if p:
        eb[n].parent = eb[p]
        eb[n].use_connect = False
bpy.ops.object.mode_set(mode='OBJECT')

# ---------- materials ----------
def material(name):
    m = bpy.data.materials.new('mat_' + name)
    m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputMaterial')
    tex = nt.nodes.new('ShaderNodeTexImage')
    img = bpy.data.images.load(os.path.join(SRC, f'tex_{name}.png'), check_existing=True)
    img.colorspace_settings.name = 'sRGB'
    tex.image = img; tex.interpolation = 'Linear'; tex.extension = 'CLIP'
    lw = nt.nodes.new('ShaderNodeLayerWeight'); lw.inputs['Blend'].default_value = 0.5
    pw = nt.nodes.new('ShaderNodeMath'); pw.operation = 'POWER'; pw.inputs[1].default_value = 2.0
    mr = nt.nodes.new('ShaderNodeMapRange'); mr.inputs['To Min'].default_value = 1.0; mr.inputs['To Max'].default_value = 0.72
    mul = nt.nodes.new('ShaderNodeMix'); mul.data_type = 'RGBA'; mul.blend_type = 'MULTIPLY'; mul.inputs['Factor'].default_value = 1.0
    em = nt.nodes.new('ShaderNodeEmission')
    tr = nt.nodes.new('ShaderNodeBsdfTransparent')
    mix = nt.nodes.new('ShaderNodeMixShader')
    L = nt.links.new
    L(lw.outputs['Facing'], pw.inputs[0]); L(pw.outputs[0], mr.inputs['Value'])
    L(tex.outputs['Color'], mul.inputs[6]); L(mr.outputs['Result'], mul.inputs[7])
    L(mul.outputs[2], em.inputs['Color'])
    L(tex.outputs['Alpha'], mix.inputs['Fac']); L(tr.outputs[0], mix.inputs[1]); L(em.outputs[0], mix.inputs[2])
    L(mix.outputs[0], out.inputs['Surface'])
    try:
        m.surface_render_method = 'DITHERED'
    except Exception:
        m.blend_method = 'CLIP'
    m.use_backface_culling = False
    return m

# ---------- meshes ----------
for name in PARTS:
    V = Z[name + '_V']; F = Z[name + '_F']; UV = Z[name + '_UV']; Wm = Z[name + '_W']; Bn = [str(b) for b in Z[name + '_B']]
    me = bpy.data.meshes.new(name)
    me.from_pydata(V.tolist(), [], F.tolist())
    uvl = me.uv_layers.new(name='UV')
    uvl.data.foreach_set('uv', UV[F.ravel()].ravel())
    me.update()
    try:
        me.shade_smooth()
    except Exception:
        me.polygons.foreach_set('use_smooth', [True] * len(me.polygons))
    ob = bpy.data.objects.new(name, me)
    sc.collection.objects.link(ob)
    ob.data.materials.append(material(name))
    for j, bn in enumerate(Bn):
        vg = ob.vertex_groups.new(name=bn)
        w = Wm[:, j]
        q = np.round(w * 100).astype(int)
        for val in np.unique(q[q > 0]):
            idx = np.nonzero(q == val)[0].tolist()
            vg.add(idx, val / 100.0, 'REPLACE')
    mod = ob.modifiers.new('Rig', 'ARMATURE'); mod.object = arm
    ob.parent = arm

# depth order for the side view comes from the real geometry; far legs sit behind, near legs in front
# ---------- camera that lines up 1:1 with the art ----------
cam_d = bpy.data.cameras.new('SideCam'); cam_d.type = 'ORTHO'; cam_d.ortho_scale = W * S; cam_d.sensor_fit = 'HORIZONTAL'
cam = bpy.data.objects.new('SideCam', cam_d); sc.collection.objects.link(cam)
cam.location = (W * S / 2, -40.0, H * S / 2); cam.rotation_euler = (math.radians(90), 0, 0)
cam_d.clip_start = 0.1; cam_d.clip_end = 100
sc.camera = cam
r = sc.render
r.resolution_x, r.resolution_y, r.resolution_percentage = W, H, 100
r.film_transparent = True
r.image_settings.file_format = 'PNG'; r.image_settings.color_mode = 'RGBA'
for eng in ('BLENDER_EEVEE', 'BLENDER_EEVEE_NEXT'):
    try:
        r.engine = eng; break
    except Exception:
        pass
try:
    sc.eevee.taa_render_samples = 16
except Exception:
    pass
try:
    r.filter_size = 0.75
except Exception:
    pass
sc.view_settings.view_transform = 'Standard'
sc.view_settings.look = 'None'
sc.view_settings.exposure = 0; sc.view_settings.gamma = 1
sc.render.fps = 24
result = {'objects': [o.name for o in sc.collection.all_objects], 'engine': r.engine, 'bones': len(arm_d.bones)}
