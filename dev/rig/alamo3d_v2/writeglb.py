import numpy as np, sys
from pygltflib import GLTF2
g = GLTF2().load('in.glb'); blob = bytearray(g.binary_blob()); p = g.meshes[0].primitives[0]
Q = np.load(sys.argv[1]).astype(np.float32); a = g.accessors[p.attributes.POSITION]; bv = g.bufferViews[a.bufferView]
off = (bv.byteOffset or 0) + (a.byteOffset or 0); assert (bv.byteStride or 12) == 12 and a.count == len(Q)
b = Q.tobytes(); blob[off:off + len(b)] = b; a.min = Q.min(0).tolist(); a.max = Q.max(0).tolist()
g.set_binary_blob(bytes(blob)); g.save(sys.argv[2])
