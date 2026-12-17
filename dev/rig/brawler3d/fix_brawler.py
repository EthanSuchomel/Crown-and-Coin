# Robot Brawler (Ethan's Hi3D model, 2026-12-17) fixes, in GLB coords (x across the arms, y up, z front-back):
#  1. both hands the palm-and-fingers hand: the right hand (x > 0.325, from the forearm rod on) is replaced by the left one
#     mirrored (x -> -x), lined up on the right forearm's rod; the mirrored triangles are turned back the right way round
#  2. the feet sat centred under the legs: each foot block (y < -0.3885) slides forward 0.024 so the shin stands over the
#     back of the foot like an ankle (30% from the heel). The ankle socket above it stays with the leg.
import numpy as np
from pygltflib import GLTF2, Buffer, BufferView, Accessor, Mesh, Primitive, Attributes, Node, Scene, Image, Texture, Material, PbrMetallicRoughness, TextureInfo, Sampler
from load import load
CUT, FOOT_Y, FOOT_DZ = 0.325, -0.3885, 0.024
g, P, UV, I = load('brawler_hi3d.glb'); P = P.astype(np.float64)
def rod_centre(side):
    s = (P[:, 0] * side > 0.27) & (P[:, 0] * side < 0.32) & (P[:, 1] > 0.1); Q = P[s]
    return np.array([(Q[:, 1].min() + Q[:, 1].max()) / 2, (Q[:, 2].min() + Q[:, 2].max()) / 2])
d = rod_centre(1) - rod_centre(-1); print('rod offset right-left (y,z)', d.round(4))
cx = P[I, 0].mean(1)
keep = I[cx <= CUT]                                     # everything but the right hand
L = I[cx < -CUT]; vs = np.unique(L); rm = -np.ones(len(P), np.int64); rm[vs] = np.arange(len(vs)) + len(P)
M = P[vs].copy(); M[:, 0] *= -1; M[:, 1] += d[0]; M[:, 2] += d[1]
newT = rm[L][:, ::-1]                                   # mirrored: reverse the winding
P2 = np.concatenate([P, M]); UV2 = np.concatenate([UV, UV[vs]]); I2 = np.concatenate([keep, newT])
used = np.unique(I2); rm2 = -np.ones(len(P2), np.int64); rm2[used] = np.arange(len(used))
P2, UV2, I2 = P2[used], UV2[used], rm2[I2]
foot = (np.abs(P2[:, 0]) < 0.15) & (P2[:, 1] < FOOT_Y); P2[foot, 2] += FOOT_DZ
print('verts', len(P2), 'tris', len(I2), 'foot verts moved', foot.sum())
np.save('P_fix.npy', P2.astype(np.float32)); np.save('UV_fix.npy', UV2.astype(np.float32)); np.save('I_fix.npy', I2)
# write a GLB with the original texture
blob0 = g.binary_blob(); m0 = g.materials[0]; ti = g.textures[m0.pbrMetallicRoughness.baseColorTexture.index]; im0 = g.images[ti.source]
bv0 = g.bufferViews[im0.bufferView]; img = blob0[bv0.byteOffset:bv0.byteOffset + bv0.byteLength]
pos = P2.astype(np.float32).tobytes(); uvb = UV2.astype(np.float32).tobytes(); idx = I2.astype(np.uint32).tobytes()
parts = [pos, uvb, idx, img]; offs = []; o = 0; buf = b''
for p in parts:
    offs.append(o); pad = (4 - len(p) % 4) % 4; buf += p + b'\0' * pad; o += len(p) + pad
G = GLTF2(); G.asset.version = '2.0'
G.buffers = [Buffer(byteLength=len(buf))]
G.bufferViews = [BufferView(buffer=0, byteOffset=offs[0], byteLength=len(pos), target=34962), BufferView(buffer=0, byteOffset=offs[1], byteLength=len(uvb), target=34962),
                 BufferView(buffer=0, byteOffset=offs[2], byteLength=len(idx), target=34963), BufferView(buffer=0, byteOffset=offs[3], byteLength=len(img))]
G.accessors = [Accessor(bufferView=0, componentType=5126, count=len(P2), type='VEC3', min=P2.min(0).tolist(), max=P2.max(0).tolist()),
               Accessor(bufferView=1, componentType=5126, count=len(UV2), type='VEC2'), Accessor(bufferView=2, componentType=5125, count=I2.size, type='SCALAR')]
G.images = [Image(bufferView=3, mimeType=im0.mimeType)]; G.samplers = [Sampler()]; G.textures = [Texture(source=0, sampler=0)]
G.materials = [Material(name='brawler', pbrMetallicRoughness=PbrMetallicRoughness(baseColorTexture=TextureInfo(index=0), metallicFactor=0.0, roughnessFactor=1.0))]
G.meshes = [Mesh(primitives=[Primitive(attributes=Attributes(POSITION=0, TEXCOORD_0=1), indices=2, material=0)])]
G.nodes = [Node(mesh=0, name='brawler')]; G.scenes = [Scene(nodes=[0])]; G.scene = 0
G.set_binary_blob(buf); G.save('brawler_fixed.glb'); print('saved brawler_fixed.glb')
