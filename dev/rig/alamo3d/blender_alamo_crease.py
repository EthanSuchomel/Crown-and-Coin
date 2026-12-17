# Runs inside Blender after blender_alamo_build.py. The model has near-black shadow painted into the creases where
# the legs meet the body (armpits, groin). Hidden at rest, it showed as a black wedge when a leg swung away (the front
# foot lifting for the stomp). Like the Triceratops's armpit fix: every vertex above the feet whose painted colour is
# near-black gets a "crease" value (spread a little to its neighbours), and the unlit material lifts dark texels toward
# the skin's tan where crease is set. The black toenails (below z 0.4) are left alone.
import bpy, numpy as np
sc = bpy.data.scenes['Alamo3D']; low = sc.objects['AlamoLow']; me = low.data; n = len(me.vertices)
co = np.zeros(n * 3); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3)
mat = bpy.data.materials['alamo_unlit']; nt = mat.node_tree
tex = [nd for nd in nt.nodes if nd.bl_idname == 'ShaderNodeTexImage'][0]
im = tex.image.copy(); im.scale(1024, 1024); px = np.zeros(1024 * 1024 * 4, np.float32); im.pixels.foreach_get(px); px = px.reshape(1024, 1024, 4); bpy.data.images.remove(im)
uvl = me.uv_layers.active.data; lv = np.zeros(len(me.loops), np.int64); me.loops.foreach_get('vertex_index', lv)
uv = np.zeros(len(uvl) * 2); uvl.foreach_get('uv', uv); uv = uv.reshape(-1, 2)
lum_l = px[np.clip((uv[:, 1] * 1024).astype(int), 0, 1023), np.clip((uv[:, 0] * 1024).astype(int), 0, 1023), :3] @ np.array([0.3, 0.59, 0.11])
lum = np.ones(n); np.minimum.at(lum, lv, lum_l)
cr = ((lum < globals().get('DARK', 0.12)) & (co[:, 2] > globals().get('FEET_Z', 0.4))).astype(np.float32)
ed = np.zeros(len(me.edges) * 2, np.int64); me.edges.foreach_get('vertices', ed); ed = ed.reshape(-1, 2)
for _ in range(globals().get('SPREAD', 3)):
    nb = cr.copy(); np.maximum.at(nb, ed[:, 0], cr[ed[:, 1]]); np.maximum.at(nb, ed[:, 1], cr[ed[:, 0]]); cr = np.maximum(cr, 0.7 * nb)
a = me.color_attributes.get('crease') or me.color_attributes.new('crease', 'FLOAT_COLOR', 'POINT')
c4 = np.zeros((n, 4), np.float32); c4[:, :3] = cr[:, None]; c4[:, 3] = 1; a.data.foreach_set('color', c4.ravel())
# shader: colour = mix(texture, tan, crease * darkness)
for nd in list(nt.nodes):
    if nd.name.startswith('CR_'): nt.nodes.remove(nd)
em = [nd for nd in nt.nodes if nd.bl_idname == 'ShaderNodeEmission'][0]
N = nt.nodes.new; L = nt.links.new
at = N('ShaderNodeAttribute'); at.name = 'CR_attr'; at.attribute_name = 'crease'
bw = N('ShaderNodeRGBToBW'); bw.name = 'CR_bw'; L(tex.outputs['Color'], bw.inputs['Color'])
dk = N('ShaderNodeMapRange'); dk.name = 'CR_dark'; dk.inputs['From Min'].default_value = 0.06; dk.inputs['From Max'].default_value = 0.3
dk.inputs['To Min'].default_value = 1.0; dk.inputs['To Max'].default_value = 0.0; L(bw.outputs['Val'], dk.inputs['Value'])
f = N('ShaderNodeMath'); f.name = 'CR_f'; f.operation = 'MULTIPLY'; L(at.outputs['Fac'], f.inputs[0]); L(dk.outputs['Result'], f.inputs[1])
mx = N('ShaderNodeMix'); mx.name = 'CR_mix'; mx.data_type = 'RGBA'; mx.inputs[7].default_value = globals().get('TAN', (0.43, 0.22, 0.10, 1))   # linear: the skin's mid tan
L(f.outputs['Value'], mx.inputs['Factor']); L(tex.outputs['Color'], mx.inputs[6])
# Ethan (2026-12-16): "the coloring looks too dark, lighten it up": a gamma lift (brightens the mid and dark tones,
# keeps the lights) and a touch more colour, toward the game sprite's warmer tan
gm = N('ShaderNodeGamma'); gm.name = 'CR_gamma'; gm.inputs['Gamma'].default_value = globals().get('GAMMA', 0.8); L(mx.outputs[2], gm.inputs['Color'])
hs = N('ShaderNodeHueSaturation'); hs.name = 'CR_hsv'; hs.inputs['Saturation'].default_value = globals().get('SAT', 1.08); hs.inputs['Value'].default_value = globals().get('VAL', 1.04)
L(gm.outputs['Color'], hs.inputs['Color']); L(hs.outputs['Color'], em.inputs['Color'])
result = {'crease_verts': int((cr > 0.5).sum())}
