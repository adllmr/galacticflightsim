"""v160: Earth's start: the Earth-Moon barycentre from JPL's approximate elements (embKepler in index.html) against SOFA's epv00
(Earth, heliocentric) and moon98 (the Moon, geocentric): EMB = Earth + Moon / (1 + 81.30057). Needs pyerfa and node.
Usage: python3 scripts/earth_check.py [docs/index.html]"""
import sys, os, json, subprocess, math
import numpy as np, erfa
HTML = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(__file__), '..', 'docs', 'index.html')
src = open(HTML).read(); i = src.index('function embKepler('); j = src.index('\nfunction earthState()', i)
fn = src[i:j]
dates = ['1990-03-21', '2000-01-01', '2010-07-04', '2020-01-03', '2026-10-30', '2027-07-05', '2035-04-01', '2049-12-31']
js = fn + '\nconst out = {};\n' + ''.join("out['%s'] = embKepler(Date.UTC(%d, %d, %d, 12) - 69.2e3);\n" % (d, *[int(x) - (1 if k == 1 else 0) for k, x in enumerate(d.split('-'))]) for d in dates) + 'console.log(JSON.stringify(out));'
R = json.loads(subprocess.run(['node', '-e', js], capture_output=True, text=True, check=True).stdout)
eps = math.radians(23.4393); Rx = np.array([[1, 0, 0], [0, math.cos(eps), math.sin(eps)], [0, -math.sin(eps), math.cos(eps)]])   # equatorial -> ecliptic
worst = [0, 0, 0]
for d in dates:
    y, m, dd = map(int, d.split('-')); jd1, jd2 = erfa.dtf2d('TT', y, m, dd, 12, 0, 0)
    pvh, _ = erfa.epv00(jd1, jd2); pm = erfa.moon98(jd1, jd2)
    emb_p = Rx @ (pvh[0] + pm[0] / (1 + 81.30057)); emb_v = Rx @ (pvh[1] + pm[1] / (1 + 81.30057))
    p = np.array(R[d]['p']); v = np.array(R[d]['v'])
    ang = math.degrees(math.acos(min(1, p @ emb_p / np.linalg.norm(p) / np.linalg.norm(emb_p)))) * 3600
    dr = (np.linalg.norm(p) - np.linalg.norm(emb_p)) * 1.495978707e8
    dv = (np.linalg.norm(v) - np.linalg.norm(emb_v)) * 1.495978707e8 / 86400
    worst = [max(worst[0], ang), max(worst[1], abs(dr)), max(worst[2], abs(dv))]
    print('%s  r %.5f AU (SOFA %.5f)  |v| %.3f km/s (SOFA %.3f)  direction off %.1f arcsec  r off %+.0f km  |v| off %+.4f km/s' % (
        d, np.linalg.norm(p), np.linalg.norm(emb_p), np.linalg.norm(v) * 1731.4568, np.linalg.norm(emb_v) * 1731.4568, ang, dr, dv))
print('worst: %.1f arcsec, %.0f km, %.4f km/s' % tuple(worst))
ok = worst[0] < 60 and worst[1] < 20000 and worst[2] < 0.05
print('PASS' if ok else 'FAIL', 'within 1 arcmin, 20,000 km and 0.05 km/s of SOFA\'s barycentre')
sys.exit(0 if ok else 1)
