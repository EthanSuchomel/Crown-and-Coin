# Debug: renders the posed model coloured by weights (red = the leg's lower bones, green = its thigh, blue = body),
# optionally only one half (MASK 'near'/'far'), at given frames of an action. Inputs (globals): SCN, LOW, ARM, CAM,
# LEG ('n' or 'f'), FRAMES, ACT, OUT, MASK.
import bpy, numpy as np, os
sc = bpy.data.scenes[SCN]; low = sc.objects[LOW]; arm = sc.objects[ARM]; me = low.data; n = len(me.vertices)
gi = {g.index: g.name for g in low.vertex_groups}
L = LEG
col = np.zeros((n, 4), np.float32); col[:, 3] = 1
for v in me.vertices:
    for g in v.groups:
        nm = gi[g.group]
        if nm in (L + 'Shin', L + 'Meta', L + 'Toe'): col[v.index, 0] += g.weight
        elif nm == L + 'Thigh': col[v.index, 1] += g.weight
        elif nm in ('root', 'chest', 'tail1'): col[v.index, 2] += g.weight
a = me.color_attributes.get('tw') or me.color_attributes.new('tw', 'FLOAT_COLOR', 'POINT')
a.data.foreach_set('color', col.ravel())
m = bpy.data.materials.get('dbg_tw') or bpy.data.materials.new('dbg_tw'); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
o = nt.nodes.new('ShaderNodeOutputMaterial'); e = nt.nodes.new('ShaderNodeEmission'); at = nt.nodes.new('ShaderNodeAttribute'); at.attribute_name = 'tw'
nt.links.new(at.outputs['Color'], e.inputs['Color']); nt.links.new(e.outputs[0], o.inputs['Surface'])
keep = low.material_slots[0].material; low.material_slots[0].material = m
mk = None
if MASK:
    co = np.zeros(n * 3); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3)
    g = low.vertex_groups.get('_half') or low.vertex_groups.new(name='_half')
    g.remove(list(range(n))); g.add(np.nonzero(co[:, 1] <= 0 if MASK == 'near' else co[:, 1] >= 0)[0].tolist(), 1.0, 'REPLACE')
    mk = low.modifiers.new('_m', 'MASK'); mk.vertex_group = '_half'
    low.modifiers.move(len(low.modifiers) - 1, 0)
arm.animation_data.action = bpy.data.actions[ACT]
try: arm.animation_data.action_slot = bpy.data.actions[ACT].slots[0]
except Exception: pass
sc.camera = sc.objects[CAM]; pct = sc.render.resolution_percentage; sc.render.resolution_percentage = 100
os.makedirs(OUT, exist_ok=True)
for f in FRAMES:
    sc.frame_set(f); sc.render.filepath = os.path.join(OUT, f'w{L}{MASK or ""}_{f:02d}.png'); bpy.ops.render.render(write_still=True, scene=sc.name)
sc.render.resolution_percentage = pct; low.material_slots[0].material = keep
if mk: low.modifiers.remove(mk)
result = {'ok': 1}
