"""v157: pack the Vergely, Lallement & Cox (2022) 3D dust maps (J/A+A/664/A174, EXPLORE G-Tomo) for the game.
Input: the 25 pc (6 x 6 x 0.8 kpc, 10 pc step) and 50 pc (10 x 10 x 0.8 kpc, 20 pc step) cubes of A0(550 nm) per pc.
Output: data/dust_cubes.json {near: {...}, far: {...}}: each a grid every 20 pc (near) / 40 pc (far), log-quantised
(level q: A = 10^(L0 + q dL) mag/pc; q = 0: below 5e-5), delta-coded along X, zlib-compressed, base64.
Grid order: [z][y][x], X towards the Galactic centre, Y towards l = 90, Z north, the Sun at the centre (Z = 0 at the Sun).
usage: python3 build_dust.py cube25.fits cube50.fits out.json"""
import sys, json, zlib, base64
import numpy as np
from astropy.io import fits
L0, L1, NL = np.log10(5e-5), np.log10(0.03), 100
def pack(d, step, half_xy, half_z):
    q = np.clip(np.round((np.log10(np.maximum(d, 10 ** L0)) - L0) / (L1 - L0) * (NL - 1)), 0, NL - 1).astype(np.int16)
    dq = np.diff(q, axis=2, prepend=0).astype(np.int8)
    z = zlib.compress(dq.tobytes(), 9)
    nz, ny, nx = d.shape
    return {'nx': nx, 'ny': ny, 'nz': nz, 'step': step, 'x0': -half_xy, 'y0': -half_xy, 'z0': -half_z,
            'L0': L0, 'dL': (L1 - L0) / (NL - 1), 'b64': base64.b64encode(z).decode()}
h25 = fits.open(sys.argv[1])[0]; h50 = fits.open(sys.argv[2])[0]
assert h25.header['STEP'] == 10 and h50.header['STEP'] == 20
d25 = h25.data.astype(np.float32)[::2, ::2, ::2]      # 41 x 301 x 301, every 20 pc (the map's resolution is 25 pc)
d50 = h50.data.astype(np.float32)[::2, ::2, ::2]      # 21 x 251 x 251, every 40 pc (resolution 50 pc)
out = {'src': 'Vergely, Lallement & Cox 2022, A&A 664, A174 (25 pc and 50 pc maps)',
       'near': pack(d25, 20, 3000, 400), 'far': pack(d50, 40, 5000, 400)}
json.dump(out, open(sys.argv[3], 'w'))
print({k: (v['nx'], v['ny'], v['nz'], len(v['b64'])) for k, v in out.items() if k != 'src'})
