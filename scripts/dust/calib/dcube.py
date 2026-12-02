import json, base64, zlib, numpy as np
def load(path='/home/claude/src/galactic-flight/data/dust_cubes.json'):
    J = json.load(open(path)); out = {}
    for k in ('near', 'far'):
        g = J[k]; raw = zlib.decompress(base64.b64decode(g['b64']))
        d = np.frombuffer(raw, dtype=np.int8).reshape(g['nz'], g['ny'], g['nx']).astype(np.int32)
        q = np.cumsum(d, axis=2).astype(np.uint8)
        rho = np.where(q == 0, 2.5e-8, 10 ** (g['L0'] + q * g['dL']))  # mag/pc
        out[k] = dict(g, q=q, rho=rho * 1000)  # mag/kpc
    return out
