import numpy as np, cv2, sys
from pygltflib import GLTF2
g = GLTF2().load('in.glb'); blob = g.binary_blob()
im = g.images[g.textures[g.materials[0].pbrMetallicRoughness.baseColorTexture.index].source]
bv = g.bufferViews[im.bufferView]
data = np.frombuffer(blob, np.uint8, bv.byteLength, bv.byteOffset or 0)
tex = cv2.imdecode(data, cv2.IMREAD_COLOR); cv2.imwrite('tex.png', tex); print(tex.shape)
