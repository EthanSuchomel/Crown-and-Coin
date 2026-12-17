# Runs inside Blender on scene Alamo3D. Ethan (2026-12-16): make the Alamosaurus's skin "a little more scaly like the
# other sprites". A 3D cell pattern (Voronoi on the rest-pose mesh's own coordinates, so it runs across the texture's
# cut seams without breaks) is laid over the skin: each scale is a cell with a darker rim and a slightly different
# shade, lit a touch brighter on its upper side. MODE 'preview' puts it in the live material (for test renders);
# MODE 'bake' bakes base texture x pattern into a new UV texture (Cycles, emission) and saves it as alamo_tex_v2.png.
import bpy, os
sc = bpy.data.scenes['Alamo3D']; ob = sc.objects[globals().get('OBJ', 'AlamoMesh')]
MODE = globals().get('MODE', 'preview')
SIZE = globals().get('SCALE_PER_M', 5.0)        # cells per metre (about 20 cm scales; smaller ones vanished at game size)
RIM = globals().get('RIM', 0.12)               # rim width (distance to the cell edge, in cell units)
RIM_DARK = globals().get('RIM_DARK', 0.3)      # how much darker the rim is
VAR = globals().get('VAR', 0.12)                # shade difference between cells
LIFT = globals().get('LIFT', 0.14)              # highlight on each scale's upper side
base_mat = bpy.data.materials['alamo_unlit']
img = [n for n in base_mat.node_tree.nodes if n.bl_idname == 'ShaderNodeTexImage'][0].image

def build(mat):
    nt = mat.node_tree; nt.nodes.clear(); N = nt.nodes.new; Lk = nt.links.new
    out = N('ShaderNodeOutputMaterial'); em = N('ShaderNodeEmission')
    tex = N('ShaderNodeTexImage'); tex.image = img; tex.interpolation = 'Closest'; tex.name = 'BASE'
    tc = N('ShaderNodeTexCoord')
    v1 = N('ShaderNodeTexVoronoi'); v1.voronoi_dimensions = '3D'; v1.feature = 'F1'; v1.inputs['Scale'].default_value = SIZE
    v2 = N('ShaderNodeTexVoronoi'); v2.voronoi_dimensions = '3D'; v2.feature = 'DISTANCE_TO_EDGE'; v2.inputs['Scale'].default_value = SIZE
    for v in (v1, v2): Lk(tc.outputs['Object'], v.inputs['Vector'])
    # rim: 1 on the cell edge, 0 inside
    rim = N('ShaderNodeMapRange'); rim.inputs['From Min'].default_value = 0.0; rim.inputs['From Max'].default_value = RIM
    rim.inputs['To Min'].default_value = 1.0; rim.inputs['To Max'].default_value = 0.0; Lk(v2.outputs['Distance'], rim.inputs['Value'])
    dark = N('ShaderNodeMath'); dark.operation = 'MULTIPLY_ADD'; dark.inputs[1].default_value = -RIM_DARK; dark.inputs[2].default_value = 1.0
    Lk(rim.outputs['Result'], dark.inputs[0])
    # per-cell shade from the cell's random colour
    sep = N('ShaderNodeSeparateColor'); Lk(v1.outputs['Color'], sep.inputs['Color'])
    var = N('ShaderNodeMath'); var.operation = 'MULTIPLY_ADD'; var.inputs[1].default_value = 2 * VAR; var.inputs[2].default_value = 1.0 - VAR
    Lk(sep.outputs['Red'], var.inputs[0])
    # highlight on the scale's upper side: the position within the cell (point - cell centre), its z part
    sub = N('ShaderNodeVectorMath'); sub.operation = 'SUBTRACT'   # Voronoi's Position output is in the input's space
    Lk(tc.outputs['Object'], sub.inputs[0]); Lk(v1.outputs['Position'], sub.inputs[1])
    scl = N('ShaderNodeVectorMath'); scl.operation = 'SCALE'; scl.inputs['Scale'].default_value = SIZE   # into cell units
    Lk(sub.outputs['Vector'], scl.inputs[0])
    sepv = N('ShaderNodeSeparateXYZ'); Lk(scl.outputs['Vector'], sepv.inputs['Vector'])
    lift = N('ShaderNodeMath'); lift.operation = 'MULTIPLY_ADD'; lift.inputs[1].default_value = 2 * LIFT; lift.inputs[2].default_value = 1.0
    Lk(sepv.outputs['Z'], lift.inputs[0])
    f1 = N('ShaderNodeMath'); f1.operation = 'MULTIPLY'; Lk(dark.outputs['Value'], f1.inputs[0]); Lk(var.outputs['Value'], f1.inputs[1])
    f2 = N('ShaderNodeMath'); f2.operation = 'MULTIPLY'; Lk(f1.outputs['Value'], f2.inputs[0]); Lk(lift.outputs['Value'], f2.inputs[1])
    mul = N('ShaderNodeMix'); mul.data_type = 'RGBA'; mul.blend_type = 'MULTIPLY'; mul.inputs['Factor'].default_value = 1.0
    comb = N('ShaderNodeCombineColor'); [Lk(f2.outputs['Value'], comb.inputs[i]) for i in range(3)]
    Lk(tex.outputs['Color'], mul.inputs[6]); Lk(comb.outputs['Color'], mul.inputs[7])
    Lk(mul.outputs[2], em.inputs['Color']); Lk(em.outputs[0], out.inputs['Surface'])
    return nt

if MODE == 'preview':
    m = bpy.data.materials.get('alamo_scaly') or bpy.data.materials.new('alamo_scaly'); m.use_nodes = True; build(m)
    for o in sc.objects:
        if o.type == 'MESH' and o.data.materials and o.data.materials[0] in (base_mat, m): o.data.materials[0] = m
    result = {'preview': True}
elif MODE == 'restore':
    m = bpy.data.materials.get('alamo_scaly')
    for o in sc.objects:
        if o.type == 'MESH' and o.data.materials and o.data.materials[0] == m: o.data.materials[0] = base_mat
    result = {'restored': True}
else:   # bake
    RES = globals().get('BAKE_RES', 4096)
    OUTP = globals().get('BAKE_OUT', r'C:\Users\ethan\Documents\CrownAndCoin-Godot\art3d\alamosaurus3d\src\alamo_tex_v2.png')
    m = bpy.data.materials.get('alamo_scaly_bake') or bpy.data.materials.new('alamo_scaly_bake'); m.use_nodes = True; nt = build(m)
    nt.nodes['BASE'].interpolation = 'Linear'
    tgt = bpy.data.images.get('alamo_tex_v2') or bpy.data.images.new('alamo_tex_v2', RES, RES, alpha=False)
    tn = nt.nodes.new('ShaderNodeTexImage'); tn.image = tgt
    for n in nt.nodes: n.select = False
    tn.select = True; nt.nodes.active = tn
    keep = ob.data.materials[0]; ob.data.materials[0] = m
    eng = sc.render.engine; sc.render.engine = 'CYCLES'; sc.cycles.samples = globals().get('BAKE_SAMPLES', 4)
    try: sc.cycles.device = 'GPU'
    except Exception: pass
    for o in sc.objects: o.select_set(False)
    ob.hide_render = False; ob.hide_viewport = False; ob.select_set(True); bpy.context.view_layer.objects.active = ob
    sc.render.bake.margin = 8
    bpy.ops.object.bake(type='EMIT')
    tgt.filepath_raw = OUTP; tgt.file_format = 'PNG'; tgt.save()
    ob.data.materials[0] = keep; sc.render.engine = eng
    result = {'baked': OUTP}
