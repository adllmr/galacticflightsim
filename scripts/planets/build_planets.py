"""Exoplanets of the game's stars (v167.39). The planets: the NASA Exoplanet Archive's Planetary Systems Composite Parameters
(pscomppars; data/nasa_pscomppars_2026-11-27.json: queried 27 Nov 2026, the planets within 20.5 pc and those of the hosts
farther out that are near a game star; columns as COLS). Each matched to STAR_DATA: by name, else by position (within 0.3 deg
and 25% in distance; the nearest). The descriptions: the Open Exoplanet Catalogue's (Rein 2012, MIT licence), by planet name.
Prints the JS array for index.html's EXO_DATA:
[name, STAR_DATA row, host (normalised), a AU, P d, e, i deg, w deg, epoch JD, epoch kind ('t' transit | 'p' periastron),
 mass MJ, mass kind ('m' true | 's' msini | 'x' estimated), radius RJ, radius measured (1: transit), method, year, flags (1 circumbinary,
 2 disputed), description]   (null: unknown)
Usage: python3 -I build_planets.py oec.xml.gz index.html > exo.js"""
import gzip, json, math, os, re, sys, xml.etree.ElementTree as ET

oec, html = sys.argv[1:3]
here = os.path.dirname(os.path.abspath(__file__))
src = open(html, encoding='utf-8').read()
SD = json.loads(re.search(r'const STAR_DATA = (\[\[.*?\]\]);', src).group(1))
NASA = json.load(open(os.path.join(here, 'data', 'nasa_pscomppars_2026-11-27.json')))
T = [[-0.0548755604, -0.8734370902, -0.4838350155], [0.4941094279, -0.4448296300, 0.7469822445], [-0.8676661490, -0.1980763734, 0.4559837762]]
GREEK = {'alf': 'α', 'bet': 'β', 'gam': 'γ', 'del': 'δ', 'eps': 'ε', 'zet': 'ζ', 'eta': 'η', 'tet': 'θ', 'iot': 'ι', 'kap': 'κ', 'lam': 'λ',
         'mu': 'μ', 'nu': 'ν', 'xi': 'ξ', 'omi': 'ο', 'pi': 'π', 'rho': 'ρ', 'sig': 'σ', 'tau': 'τ', 'ups': 'υ', 'phi': 'φ', 'chi': 'χ', 'psi': 'ψ', 'ome': 'ω'}

def norm(n):
    n = n.replace('’', "'")
    w = n.split(' ')
    if w and re.sub(r'\d+$', '', w[0].lower()) in GREEK: w[0] = GREEK[re.sub(r'\d+$', '', w[0].lower())] + w[0][len(re.sub(r'\d+$', '', w[0])):]
    n = ' '.join(w).lower().replace('gliese', 'gl').replace('gj', 'gl')
    return re.sub(r'[^0-9a-zͰ-Ͽ]', '', n)
byname = {}
for j, r in enumerate(SD): byname.setdefault(norm(r[0]), j)

# OEC descriptions, by every name of each planet
desc = {}
root = ET.fromstring(gzip.open(oec).read())
for pl in root.iter('planet'):
    d = re.sub(r'\s+', ' ', (pl.findtext('description') or '').strip())
    if not d: continue
    if len(d) > 600: d = d[:600].rsplit('. ', 1)[0] + '.'
    for n in pl.findall('name'):
        if n.text: desc.setdefault(norm(n.text), d)

rows, how = [], {'name': 0, 'pos': 0, 'none': 0}
for r in NASA:
    name, host, ra, dec, dist, a, P, e, inc, w, ttr, tper, mj, mk, rj, meth, yr, cb, contro = r
    hn = norm(host)
    comp = (re.search(r' ([ABC])$', host) or [None, ''])[1].lower()
    j = byname.get(hn)
    if j is None and comp: j = byname.get(hn[:-1])
    if j is not None: how['name'] += 1
    else:
        al, de = math.radians(ra), math.radians(dec)
        u = [math.cos(de) * math.cos(al), math.cos(de) * math.sin(al), math.sin(de)]
        g = [dist * sum(T[i][k] * u[k] for k in range(3)) for i in range(3)]
        best = None
        for q, s in enumerate(SD):
            dq = math.hypot(s[1], s[2], s[3])
            if not dq or abs(dq - dist) > dist + 0.3: continue
            c = (s[1] * g[0] + s[2] * g[1] + s[3] * g[2]) / dq / dist
            ang = math.degrees(math.acos(max(-1, min(1, c))))
            # (within 0.3 deg and 25% in distance; or, a few archive distances being off (GJ 273, GJ 411), within 0.05 deg and a factor 2.5)
            if not (ang < 0.3 and abs(dq - dist) < 0.25 * dist + 0.3) and not (ang < 0.05 and 0.4 < dq / dist < 2.5): continue
            d3 = math.hypot(s[1] - g[0], s[2] - g[1], s[3] - g[2])
            if best is None or d3 < best[0]: best = (d3, q)
        if best is None: how['none'] += 1; continue
        j = best[1]; how['pos'] += 1
    ep, ek = (ttr, 't') if ttr else (tper, 'p') if tper else (None, None)
    rows.append([name, j, hn, a, P, e, inc, w, ep, ek, mj, mk if mk in ('m', 's') else 'x', rj, 1 if meth == 'T' else 0, meth, yr, (1 if cb else 0) | (2 if contro else 0),
                 desc.get(norm(name), '')])
sys.stderr.write(f'{len(rows)} planets, {len({r[1] for r in rows})} hosts, matched {how}, with descriptions {sum(1 for r in rows if r[-1])}\n')
print(json.dumps(rows, ensure_ascii=False, separators=(',', ':')))
