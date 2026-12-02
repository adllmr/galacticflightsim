"""v167.28: constellation stick figures. Usage: build_const.py <hyg_v38.csv.gz> <d3-celestial constellations.lines.json> <index.html>
The figures (d3-celestial, Olaf Frohn, BSD-3: after the IAU / Sky & Telescope figures) are given as RA/Dec vertices (J2000);
each vertex is matched to the brightest HYG star within 0.25 deg, and that star to its entry in the game's REAL_STARS (the
real sky at the Sun, V < 7) by its Galactic position (0.1 pc units) and M_V. Output (stdout): JSON {abbr: [[k0, k1, ...], ...]},
the polylines as REAL_STARS indices; a vertex with no match breaks the line there."""
import sys, json, re, base64, math
import numpy as np, pandas as pd
hyg, lines, html = sys.argv[1:4]
d = pd.read_csv(hyg, low_memory=False); d = d[(d.id > 0) & (d.mag < 7.5)].reset_index(drop=True)
T = np.array([[-0.0548755604, -0.8734370902, -0.4838350155], [0.4941094279, -0.4448296300, 0.7469822445], [-0.8676661490, -0.1980763734, 0.4559837762]])
s = open(html).read(); b64 = re.search(r"const REAL_STARS_B64 = '([^']+)'", s).group(1)
R = np.frombuffer(base64.b64decode(b64), dtype='<i2').reshape(-1, 8).astype(float)
RX = R[:, :3] / 10; RM = R[:, 6] / 100
ra = np.radians(d.ra.values * 15); de = np.radians(d.dec.values)
u = np.stack([np.cos(de) * np.cos(ra), np.cos(de) * np.sin(ra), np.sin(de)], 1)
eq = np.stack([d.x.values, d.y.values, d.z.values], 1); gal = eq @ T.T
F = json.load(open(lines))['features']
out, miss, tot = {}, [], 0
cache = {}
def vertex(lon, lat):
    key = (round(lon, 4), round(lat, 4))
    if key in cache: return cache[key]
    a, b = math.radians(lon % 360), math.radians(lat)
    v = np.array([math.cos(b) * math.cos(a), math.cos(b) * math.sin(a), math.sin(b)])
    sep = np.degrees(np.arccos(np.clip(u @ v, -1, 1))); c = np.where(sep < 0.25)[0]
    if not len(c): cache[key] = None; return None
    j = c[np.argmin(d.mag.values[c])]
    g = gal[j]; dist = np.linalg.norm(RX - g, axis=1); dm = np.abs(RM - d.absmag.values[j])
    ok = np.where((dist < max(0.3, 0.002 * np.linalg.norm(g))) & (dm < 0.15))[0]
    k = int(ok[np.argmin(dist[ok])]) if len(ok) else None
    if k is None: miss.append((lon, lat, d.proper.values[j] if isinstance(d.proper.values[j], str) else d.hip.values[j], d.mag.values[j]))
    cache[key] = k; return k
for f in F:
    L = []
    for line in f['geometry']['coordinates']:
        cur = []
        for lon, lat in line:
            tot += 1; k = vertex(lon, lat)
            if k is None:
                if len(cur) > 1: L.append(cur)
                cur = []
            else: cur.append(k)
        if len(cur) > 1: L.append(cur)
    out[f['id']] = L
print(json.dumps(out, separators=(',', ':')))
print(f'{len(out)} figures, {tot} vertices, {len(miss)} unmatched: {miss[:20]}', file=sys.stderr)
