import json, struct, numpy as np, io
from PIL import Image
CT = {5120: np.int8, 5121: np.uint8, 5122: np.int16, 5123: np.uint16, 5125: np.uint32, 5126: np.float32}; NC = dict(SCALAR=1, VEC2=2, VEC3=3, VEC4=4, MAT4=16)
def read(f):
    b = open(f, 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; J = json.loads(b[20:20 + n]); B = b[28 + n:]
    def acc(i):
        a = J['accessors'][i]; v = J['bufferViews'][a['bufferView']]; t = CT[a['componentType']]; c = NC[a['type']]; o = v.get('byteOffset', 0) + a.get('byteOffset', 0); st = v.get('byteStride')
        if st and st != c * np.dtype(t).itemsize: r = np.frombuffer(B, np.uint8, st * (a['count'] - 1) + c * np.dtype(t).itemsize, o); r = np.stack([np.frombuffer(r[k * st:k * st + c * np.dtype(t).itemsize].tobytes(), t) for k in range(a['count'])])
        else: r = np.frombuffer(B, t, a['count'] * c, o).reshape(-1, c)
        return r.astype(np.float64) / (np.iinfo(t).max if a.get('normalized') else 1) if a.get('normalized') else r
    def img(k): v = J['bufferViews'][J['images'][k]['bufferView']]; return Image.open(io.BytesIO(B[v.get('byteOffset', 0):v.get('byteOffset', 0) + v['byteLength']])).convert('RGB')
    M = []
    for nd in J['nodes']:
        if 'mesh' not in nd: continue
        for p in J['meshes'][nd['mesh']]['primitives']:
            A = p['attributes']; P = acc(A['POSITION']).astype(float) * np.array(nd.get('scale', [1, 1, 1])) + np.array(nd.get('translation', [0, 0, 0])); uv = acc(A['TEXCOORD_0']).astype(float) if 'TEXCOORD_0' in A else None; m = J['materials'][p['material']] if 'material' in p else {}; t = m.get('pbrMetallicRoughness', {}); im = t.get('baseColorTexture')
            M.append(dict(P=P, uv=uv, I=acc(p['indices']).ravel().astype(int), tex=J['textures'][im['index']]['source'] if im else None, ext=(im or {}).get('extensions'), col=t.get('baseColorFactor')))
    return J, M, img
if __name__ == '__main__':
    import sys; J, M, img = read(sys.argv[1]); print(J.get('extensionsUsed'), J['nodes'][:3], J['scenes'][0].get('extras', {}).keys())
    for m in M: print(len(m['P']), len(m['I']) // 3, m['tex'], m['ext'], m['P'].min(0).round(1), m['P'].max(0).round(1), None if m['uv'] is None else (m['uv'].min(0).round(2), m['uv'].max(0).round(2)))
    for k in range(len(J.get('images', []))): im = img(k); print(k, im.size); im.save(f'/tmp/ng/plim{k}.png')
