"""v156: the open clusters' orbital eccentricities against age, before (v155's data) and after (the MAP estimate): orbits integrated
for 1.5 Gyr in a spherical stand-in for the game's axisymmetric potential (g(r) = v_c(r)^2 / r from data/vcirc_game.json).
Usage: python3 oc_ecc_check.py <old.json> <new.json>"""
import sys, json, math, numpy as np
VC = np.array(json.load(open(__import__('os').path.join(__import__('os').path.dirname(__file__), '..', 'data', 'vcirc_game.json'))))
SUN_R, SUN_Z, VS = 8.2, 0.0208, np.array([11.1, 233.0 + 12.24, 7.25])
KMS_KPC_MYR = 1.0227e-3
def acc(p):
    r = np.linalg.norm(p); vc = np.interp(r, VC[:, 0], VC[:, 1]) * KMS_KPC_MYR; return -vc * vc / r * p / r
def ecc(c):
    p = np.array(c['x']) - np.array([SUN_R, 0, -SUN_Z]); v = (np.array(c['v']) + VS) * KMS_KPC_MYR
    dt = 0.05; rs = []
    a = acc(p)
    for i in range(30000):
        v = v + 0.5 * dt * a; p = p + dt * v; a = acc(p); v = v + 0.5 * dt * a
        if i % 5 == 0: rs.append(math.hypot(p[0], p[1]))
    lo, hi = min(rs), max(rs); return (hi - lo) / (hi + lo), lo, hi
old = {c['name']: c for c in json.load(open(sys.argv[1]))}; new = json.load(open(sys.argv[2]))
bad = 0
print('%-14s %8s %6s %6s   %s' % ('cluster', 'age Myr', 'e old', 'e new', 'R range new (kpc), D / RV adopted vs measured'))
for c in sorted(new, key=lambda c: c['age']):
    if c.get('flag') == 'gc-rel': continue
    e0 = ecc(old[c['name']])[0]; e1, lo, hi = ecc(c); k = c.get('kin', {})
    flag = ' <-- young, e > 0.15' if c['age'] < 0.05 and e1 > 0.15 else ''
    bad += bool(flag)
    print('%-14s %8.0f %6.3f %6.3f   %.2f-%.2f  D %s  RV %s%s' % (c['name'], c['age'] * 1000, e0, e1, lo, hi, k.get('D'), k.get('rv'), flag))
print('young (< 50 Myr) with e > 0.15:', bad)
