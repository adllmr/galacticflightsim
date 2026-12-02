"""The Milky Way potential of Hunter et al. (2024, A&A; bar of Sormani et al. 2022 / Portail et al.
2017), the variant with the bar and no spiral arms, built with Agama (Vasiliev 2019) exactly as in Agama's
py/example_mw_potential_hunter24.py except that the central black hole is left out (the app has its own).
Tabulated for the app as cos(m phi) Fourier terms (m = 0, 2, 4, 6, 8; the bar along x) on grids uniform in
u = asinh(R / R0) / h and v = asinh(|z| / Z0) / h, with at each node the value and the derivatives
d/du, d/dv, d2/dudv (from Agama's forces and force derivatives): bicubic Hermite patches give a C1 potential
whose gradient the app uses as the force. Units: kpc, (km/s)^2. Layout: T0[i][j][q], T1[i][j][m][q]
(q: f, f_u, f_v, f_uv). Beyond the round part's grid (~3,000 kpc): a point mass.

Usage: PYTHONPATH=<Agama dir> python3 build_hunter24.py <out.json> [check]
"""
import sys, json, base64, numpy as np
sys.path.insert(0, sys.argv[3] if len(sys.argv) > 3 else '')
import agama
agama.setUnits(length=1, mass=1, velocity=1)
sys.path.insert(0, agama.__file__.rsplit('/', 1)[0] + '/py')
from example_mw_bar_potential import makeBarDensity
np.seterr(all='ignore')

OUT = sys.argv[1] if len(sys.argv) > 1 else 'data/hunter24.json'

def model():
    params_NSC = dict(type='Spheroid', mass=6.1e7, gamma=0.71, beta=4, alpha=1,
        axisRatioZ=0.73, scaleRadius=0.0059, outerCutoffRadius=0.1)
    params_NSD = [
        dict(type='Spheroid', densityNorm=2.00583e12, gamma=0, beta=0, alpha=1,
            axisRatioZ=0.37, outerCutoffRadius=0.00506, cutoffStrength=0.72),
        dict(type='Spheroid', densityNorm=1.53e12, gamma=0, beta=0, alpha=1,
            axisRatioZ=0.37, outerCutoffRadius=0.0246, cutoffStrength=0.79)]
    dens_bar = makeBarDensity()
    params_disk = [
        dict(type='Disk', surfaceDensity=1.332e9, scaleRadius=2.0, scaleHeight=0.3, innerCutoffRadius=2.7, sersicIndex=1),
        dict(type='Disk', surfaceDensity=8.97e8, scaleRadius=2.8, scaleHeight=0.9, innerCutoffRadius=2.7, sersicIndex=1)]
    params_gas = [
        dict(type='Disk', surfaceDensity=5.81e7, scaleRadius=7, scaleHeight=-0.085, innerCutoffRadius=4, sersicIndex=1),
        dict(type='Disk', surfaceDensity=2.68e9, scaleRadius=1.5, scaleHeight=-0.045, innerCutoffRadius=12, sersicIndex=1)]
    params_dark = dict(type='Spheroid', densitynorm=2.774e11, gamma=0, beta=0, alpha=1,
        outerCutoffRadius=8.682e-6, cutoffStrength=0.1704)
    pot_mul = agama.Potential(type='Multipole', density=agama.Density(params_dark, params_NSC, *params_NSD),
        lmax=12, gridSizeR=36, rmin=1e-4, rmax=1000)
    pot_cyl = agama.Potential(type='CylSpline', density=agama.Density(dens_bar, *(params_disk + params_gas)),
        gridSizeR=30, gridSizez=32, Rmin=0.1, Rmax=200, zmin=0.05, zmax=200, mmax=8)
    return agama.Potential(pot_mul, pot_cyl), dict(NSC=params_NSC, NSD=params_NSD, disk=params_disk, gas=params_gas, dark=params_dark)

K = 32                                     # azimuths for the Fourier projection (exact for m <= 8)
PH = 2 * np.pi * (np.arange(K) + 0.5) / K
MS = [0, 2, 4, 6, 8]

def tabulate(pot, R0, Z0, h, NR, NZ, ms):
    """per m: arrays [NR, NZ] of f, f_u, f_v, f_uv"""
    u = np.arange(NR) * h; v = np.arange(NZ) * h
    R = R0 * np.sinh(u); Z = Z0 * np.sinh(v); dRdu = R0 * h * np.cosh(u); dZdv = Z0 * h * np.cosh(v)
    RR, ZZ, PP = np.meshgrid(R, Z, PH, indexing='ij')
    c, s = np.cos(PP), np.sin(PP)
    pts = np.column_stack(((RR * c).ravel(), (RR * s).ravel(), ZZ.ravel()))
    Phi = pot.potential(pts).reshape(RR.shape)
    F, D = pot.forceDeriv(pts)
    Fx, Fy, Fz = (F[:, i].reshape(RR.shape) for i in range(3))
    dFzdx, dFydz = D[:, 5].reshape(RR.shape), D[:, 4].reshape(RR.shape)
    PR = -(Fx * c + Fy * s); PZ = -Fz; PRZ = -(dFzdx * c + dFydz * s)
    out = {}
    for m in ms:
        w = np.cos(m * PH) * (1 if m == 0 else 2) / K
        f = (Phi * w).sum(-1); fr = (PR * w).sum(-1); fz = (PZ * w).sum(-1); frz = (PRZ * w).sum(-1)
        out[m] = np.stack([f, fr * dRdu[:, None], fz * dZdv[None, :], frz * dRdu[:, None] * dZdv[None, :]])
    return out

# grids: the round part far out and fine at the centre; the bar's terms within 60 kpc
G0 = dict(R0=0.005, Z0=0.005, h=0.1)
G0['NR'] = G0['NZ'] = int(np.ceil(np.arcsinh(3000 / 0.005) / 0.1)) + 1
G1 = dict(R0=0.1, Z0=0.05, h=0.1)
G1['NR'] = int(np.ceil(np.arcsinh(60 / 0.1) / 0.1)) + 1
G1['NZ'] = int(np.ceil(np.arcsinh(60 / 0.05) / 0.1)) + 1

if __name__ == '__main__':
    pot, P = model()
    T0 = tabulate(pot, G0['R0'], G0['Z0'], G0['h'], G0['NR'], G0['NZ'], [0])[0]
    T1 = tabulate(pot, G1['R0'], G1['Z0'], G1['h'], G1['NR'], G1['NZ'], MS[1:])
    # the bar's terms fade to zero over the outer 5 nodes in R and z (C1: a smoothstep in u, v)
    def taper(n, h):
        x = np.clip((np.arange(n) - (n - 6)) / 5, 0, 1); w = 1 - x * x * (3 - 2 * x); dw = -6 * x * (1 - x) / 5
        return w, dw
    wu, dwu = taper(G1['NR'], 0); wv, dwv = taper(G1['NZ'], 0)
    for m in MS[1:]:
        f, fu, fv, fuv = T1[m]
        W = wu[:, None] * wv[None, :]; Wu = dwu[:, None] * wv[None, :]; Wv = wu[:, None] * dwv[None, :]; Wuv = dwu[:, None] * dwv[None, :]
        T1[m] = np.stack([f * W, fu * W + f * Wu, fv * W + f * Wv, fuv * W + fu * Wv + fv * Wu + f * Wuv])
    # beyond the round part's grid: Kepler, with the mass M = r^2 dPhi/dr at its edge
    rmax = 0.005 * np.sinh((G0['NR'] - 1) * 0.1)
    edge = pot.force(np.array([[rmax, 0, 0], [0, 0, rmax]]))
    Mfar = float(-edge[0, 0] * rmax * rmax)
    # the densities, for the app's analytic copies: spheroids (NSC, NSD, halo) with their normalisation
    # (rho0 such that rho = rho0 (m/a)^-g (1 + (m/a)^al)^((g-b)/al) exp(-(m/rc)^xi), m^2 = R^2 + z^2/q^2)
    def sph(p):
        a = p.get('scaleRadius', 1.0); g = p.get('gamma', 1.0); bt = p.get('beta', 4.0); al = p.get('alpha', 1.0)
        q = p.get('axisRatioZ', 1.0); rc = p.get('outerCutoffRadius', np.inf); xi = p.get('cutoffStrength', 2.0)
        pt = np.array([[0.3 * a + 1e-3, 0, 0.1 * a]]); m = np.hypot(pt[0, 0], pt[0, 2] / q)
        shape = (m / a) ** -g * (1 + (m / a) ** al) ** ((g - bt) / al) * np.exp(-(m / rc) ** xi)
        rho0 = float(agama.Density(**p).density(pt)[0] / shape)
        return dict(rho0=rho0, a=a, g=g, b=bt, al=al, q=q, rc=float(rc), xi=xi)
    P['NSC'] = sph(P['NSC']); P['NSD'] = [sph(d) for d in P['NSD']]; P['dark'] = sph(P['dark'])
    # the bar's density (the slow part to evaluate: ~20 powers) on a grid of one octant, uniform in
    # asinh(|x| / 0.15 kpc), asinh(|y| / 0.15 kpc), asinh(|z| / 0.1 kpc) (steps 0.07) out to 5, 5 and 3 kpc:
    # ln rho, quantised to 16 bits over the 30 e-folds below its peak (trilinear in the app)
    BG = dict(X0=0.15, Z0=0.1, h=0.07, xmax=5.0, zmax=3.0)
    BG['NX'] = int(np.ceil(np.arcsinh(BG['xmax'] / BG['X0']) / BG['h'])) + 1
    BG['NZ'] = int(np.ceil(np.arcsinh(BG['zmax'] / BG['Z0']) / BG['h'])) + 1
    gx = BG['X0'] * np.sinh(np.arange(BG['NX']) * BG['h']); gz = BG['Z0'] * np.sinh(np.arange(BG['NZ']) * BG['h'])
    XX, YY, ZZ = np.meshgrid(gx, gx, gz, indexing='ij')
    rb = makeBarDensity().density(np.column_stack((XX.ravel(), YY.ravel(), ZZ.ravel())))
    lr = np.log(np.maximum(rb, 1e-300)); LMAX = float(lr.max()); LMIN = LMAX - 30
    qb = np.round(np.clip((lr - LMIN) / (LMAX - LMIN), 0, 1) * 65535).astype('<u2')
    BG.update(LMIN=LMIN, LMAX=LMAX, data=base64.b64encode(qb.tobytes()).decode())
    print('bar grid', BG['NX'], BG['NZ'], 'bytes', len(BG['data']))
    b64 = lambda a: base64.b64encode(np.ascontiguousarray(a, dtype='<f4').tobytes()).decode()
    out = dict(src='Hunter et al. 2024 (Agama example_mw_potential_hunter24.py, bar, no spirals), without the black hole',
               units='kpc, (km/s)^2', G0=G0, G1=G1, ms=MS, Mfar_kms2kpc=Mfar,
               T0=b64(np.transpose(T0, (1, 2, 0))), T1=b64(np.transpose(np.stack([T1[m] for m in MS[1:]]), (2, 3, 0, 1))), rfar=rmax, params=P, bar=BG)
    json.dump(out, open(OUT, 'w'), default=float)
    print('grids', G0, G1, 'far GM (km/s)^2 kpc', Mfar, 'bytes', len(json.dumps(out, default=float)))
    print('vc at 8.2 kpc (axisymmetrised):', (8.2 * -np.mean([pot.force([8.2 * np.cos(p), 8.2 * np.sin(p), 0])[0] * np.cos(p) + pot.force([8.2 * np.cos(p), 8.2 * np.sin(p), 0])[1] * np.sin(p) for p in PH])) ** 0.5)
    # the densities, for checking the app's analytic copies
    if len(sys.argv) > 2 and sys.argv[2] == 'check':
        pts = np.array([[8.2, 0, 0], [8.2, 0, 0.5], [3, 1, 0.2], [1, 0.5, 0.1], [0.01, 0.005, 0.002], [0.1, 0, 0.02], [50, 20, 30]])
        _, P0 = model()
        res = {name: d.density(pts).tolist() for name, d in [('bar', makeBarDensity())] + [(k, agama.Density(*(v if isinstance(v, list) else [v]))) for k, v in P0.items()]}
        res['pts'] = pts.tolist(); json.dump(res, open(OUT + '.check', 'w')); print(res)
