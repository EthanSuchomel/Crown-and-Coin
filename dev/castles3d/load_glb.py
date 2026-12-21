# Hi3D .glb -> raw arrays for the C renderer: P (float32 Nx3), UV (float32 Nx2), I (uint32 Mx3), tex0 (base colour) as RGB
import sys, json, struct, numpy as np, cv2, os
def load(path):
    f = open(path, 'rb'); f.read(12)
    l, t = struct.unpack('<II', f.read(8)); j = json.loads(f.read(l))
    l2, t2 = struct.unpack('<II', f.read(8)); blob = f.read(l2)
    def acc(i):
        a = j['accessors'][i]; bv = j['bufferViews'][a['bufferView']]
        off = bv.get('byteOffset', 0) + a.get('byteOffset', 0)
        dt = {5126: np.float32, 5125: np.uint32, 5123: np.uint16}[a['componentType']]
        k = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4}[a['type']]
        return np.frombuffer(blob, dt, a['count'] * k, off).reshape(a['count'], k) if k > 1 else np.frombuffer(blob, dt, a['count'], off)
    p = j['meshes'][0]['primitives'][0]
    P = acc(p['attributes']['POSITION']).astype(np.float32)
    UV = acc(p['attributes']['TEXCOORD_0']).astype(np.float32)
    I = acc(p['indices']).astype(np.uint32).reshape(-1, 3)
    mat = j['materials'][p.get('material', 0)]
    ti = mat['pbrMetallicRoughness']['baseColorTexture']['index']
    img = j['images'][j['textures'][ti]['source']]; bv = j['bufferViews'][img['bufferView']]
    tex = cv2.imdecode(np.frombuffer(blob, np.uint8, bv['byteLength'], bv.get('byteOffset', 0)), cv2.IMREAD_COLOR)[:, :, ::-1]
    return P, UV, I, np.ascontiguousarray(tex)
if __name__ == '__main__':
    src, out = sys.argv[1], sys.argv[2]; os.makedirs(out, exist_ok=True)
    P, UV, I, tex = load(src)
    P.tofile(out + '/P.f32'); UV.tofile(out + '/UV.f32'); I.tofile(out + '/I.u32'); tex.tofile(out + '/tex.rgb')
    json.dump({'nv': len(P), 'nt': len(I), 'tw': tex.shape[1], 'th': tex.shape[0], 'min': P.min(0).tolist(), 'max': P.max(0).tolist()}, open(out + '/info.json', 'w'))
    cv2.imwrite(out + '/tex.jpg', cv2.resize(tex[:, :, ::-1], (1024, 1024)))
    print(src.split('/')[-1], len(P), len(I), tex.shape, P.min(0), P.max(0))
