import numpy as np
from pygltflib import GLTF2
def load(path='in.glb'):
    g = GLTF2().load(path); blob = g.binary_blob()
    p = g.meshes[0].primitives[0]
    def acc(i, dt, k):
        a = g.accessors[i]; bv = g.bufferViews[a.bufferView]
        off = (bv.byteOffset or 0) + (a.byteOffset or 0)
        n = a.count * k; return np.frombuffer(blob, dtype=dt, count=n, offset=off).reshape(a.count, k) if k > 1 else np.frombuffer(blob, dtype=dt, count=n, offset=off)
    ct = {5126: np.float32, 5125: np.uint32, 5123: np.uint16}
    P = acc(p.attributes.POSITION, np.float32, 3).copy()
    UV = acc(p.attributes.TEXCOORD_0, np.float32, 2).copy() if p.attributes.TEXCOORD_0 is not None else None
    I = acc(p.indices, ct[g.accessors[p.indices].componentType], 1).reshape(-1, 3).astype(np.int64)
    return g, P, UV, I
