"""Gravitating stars (v119): every star system within 20 pc of the Sun, and every star with a proper name within
1 kpc, from HYG v3.8 (Hipparcos, Yale BSC, Gliese; hyg_v38.csv from github.com/astronexus/HYG-Database).
Multiple stars (HYG's comp_primary groups) are one body: their total mass at their mass-weighted position and velocity.
Masses: published values for the best-known stars (MASS_LIT, system totals where merged); otherwise white dwarfs
(spectral type D...) 0.6 Msun; supergiants (class I) L_V^0.31; giants (III, II, or 1.5 mag above the main sequence
for their colour) by spectral letter; main-sequence stars from M_V (a table after Pecaut & Mamajek 2013).
Positions: HYG's equatorial x, y, z (pc) and vx, vy, vz (pc/yr) rotated to Galactic (X to the centre, Y rotation,
Z north). Radial velocity unknown in HYG (rv = 0, about half the stars within 20 pc): another member's of the same system
if known, else drawn from N(0, 25 km/s), seeded by the primary's id, so the radial motion is plausible rather than zero.
B-V missing in HYG: from the spectral type, else the main sequence at its M_V (flag 4). Flag 8: the name is a proper name
(HYG's 'proper'), not a catalogue designation.
Output: a JSON array (stars.json) embedded in docs/index.html as STAR_DATA (one row per system):
[name, X, Y, Z (pc), U, V, W (km/s), mass (Msun), M_V (combined light), B-V (brightest), R (Rsun, brightest),
 L (Lsun, total, bolometric), spectral type (brightest), number of stars, flags (1: published mass, 2: radial
 velocity drawn, 4: B-V estimated)]"""
import re
import sys, json, math, random
import numpy as np, pandas as pd
hyg = sys.argv[1]
d = pd.read_csv(hyg, low_memory=False)
d = d[d.id > 0]
T = np.array([[-0.0548755604, -0.8734370902, -0.4838350155], [0.4941094279, -0.4448296300, 0.7469822445], [-0.8676661490, -0.1980763734, 0.4559837762]])
GREEK = dict(Alp='α', Bet='β', Gam='γ', Del='δ', Eps='ε', Zet='ζ', Eta='η', The='θ', Iot='ι', Kap='κ', Lam='λ', Mu='μ', Nu='ν', Xi='ξ', Omi='ο', Pi='π', Rho='ρ', Sig='σ', Tau='τ', Ups='υ', Phi='φ', Chi='χ', Psi='ψ', Ome='ω')
# published masses (Msun) of the primary's system, where merged the total
MASS_LIT = {'Sirius': 3.08, 'Procyon': 2.09, 'Rigil Kentaurus': 2.01, 'Proxima Centauri': 0.122, "Barnard's Star": 0.16, 'Vega': 2.15,
  'Altair': 1.79, 'Fomalhaut': 1.92, 'Arcturus': 1.08, 'Capella': 5.05, 'Aldebaran': 1.16, 'Pollux': 1.91, 'Regulus': 3.8, 'Castor': 5.6,
  'Betelgeuse': 17, 'Rigel': 21, 'Deneb': 19, 'Canopus': 8, 'Antares': 12, 'Spica': 18.6, 'Achernar': 6.7, 'Polaris': 5.4, 'Denebola': 1.78,
  'Algol': 5.2, 'Mira': 1.2, 'Bellatrix': 8.6, 'Alnilam': 40, 'Mintaka': 24, 'Alnitak': 33, 'Saiph': 15.5, 'Hadar': 12, 'Acrux': 17.8,
  'Mimosa': 16, 'Gacrux': 1.5, 'Shaula': 14.5, 'Alhena': 2.8, 'Mizar': 3.9, 'Alcor': 2.1, 'Ran': 0.82, 'Wolf 359': 0.11, 'Lalande 21185': 0.39,
  'Lacaille 9352': 0.48, 'Ross 128': 0.17, 'Ross 154': 0.17, 'Ross 248': 0.14, 'Tau Ceti': 0.78, 'Groombridge 34': 0.62, "Kapteyn's Star": 0.27,
  'Achird': 1.0, 'Alderamin': 1.7, 'Rasalhague': 2.4, 'Unukalhai': 1.1, 'Kochab': 2.2, 'Dubhe': 4.25, 'Merak': 2.7, 'Alioth': 2.9, 'Alkaid': 6.1,
  'Menkalinan': 4.9, 'Elnath': 5.0, 'Alpheratz': 5.6, 'Hamal': 1.5, 'Diphda': 2.8, 'Schedar': 4.0, 'Caph': 1.9, 'Mirfak': 8.5, 'Alphard': 3.0,
  'Peacock': 5.9, 'Nunki': 7.8, 'Atria': 7.0, 'Avior': 9.0, 'Sargas': 5.7, 'Miaplacidus': 3.5, 'Naos': 56, 'Suhail': 7.0, 'Wezen': 17, 'Aludra': 19}
SPECT_FIX = {'Capella': 'G3III+G0III'}      # (HYG's entry is wrong)
# (v156) HYG's motion is missing for these (its velocity ~0): Hipparcos (van Leeuwen 2007, I/311) proper motion (mas/yr) and radial
# velocity (Gontcharov 2006, III/252), read through VizieR: (RA, Dec (deg), pmRA*, pmDec, RV km/s)
KIN_FIX = {'Pleione': (57.29673, 24.13671, 18.07, -47.20, 5.1)}
# main-sequence mass from M_V (after Pecaut & Mamajek 2013)
MS = [(-5.0, 25), (-4.0, 17), (-3.2, 12), (-2.4, 8.5), (-1.5, 6), (-0.8, 4.5), (0.0, 3.5), (0.6, 2.8), (1.1, 2.3), (1.6, 2.0), (2.1, 1.75), (2.6, 1.55),
  (3.1, 1.4), (3.6, 1.25), (4.1, 1.12), (4.8, 1.0), (5.2, 0.93), (5.7, 0.87), (6.2, 0.80), (6.8, 0.74), (7.4, 0.68), (8.0, 0.62), (8.8, 0.55), (9.5, 0.48),
  (10.3, 0.40), (11.2, 0.30), (12.2, 0.22), (13.3, 0.16), (14.3, 0.12), (15.5, 0.10), (16.5, 0.09), (18, 0.08)]
# the main sequence's M_V at B-V (approximate)
MSBV = [(-0.30, -3.5), (-0.2, -1.6), (-0.1, -0.2), (0.0, 1.1), (0.15, 2.0), (0.3, 2.7), (0.45, 3.5), (0.6, 4.4), (0.8, 5.8), (1.0, 6.7), (1.2, 7.6), (1.4, 8.8), (1.5, 9.6), (1.6, 11.0), (1.8, 13.5), (2.0, 15.5)]
GIANT = dict(O=20, B=8, A=2.5, F=2.0, G=2.5, K=1.4, M=1.3)
def interp(tab, x):
    xs, ys = zip(*tab)
    return float(np.interp(x, xs, ys))
def teff(bv): return 4600 * (1 / (0.92 * bv + 1.7) + 1 / (0.92 * bv + 0.62))
def bc(t):      # V bolometric correction (Flower 1996 fit, approx; Torres 2010)
    lt = math.log10(t)
    if lt < 3.7: c = [-0.190537291496456e5, 0.155144866764412e5, -0.421278819301717e4, 0.381476328422343e3]
    elif lt < 3.9: c = [-0.370510203809015e5, 0.385672629965804e5, -0.150651486316025e5, 0.261724637119416e4, -0.170623810323864e3]
    else: c = [-0.118115450538963e6, 0.137145973583929e6, -0.636233812100225e5, 0.147412923562646e5, -0.170587278406872e4, 0.788731721804990e2]
    return sum(ci * lt ** i for i, ci in enumerate(c))
def lumclass(sp):
    sp = str(sp)
    if sp.startswith('D'): return 'WD'
    import re
    m = re.search(r'(Iab|Ia|Ib|III|II|IV|V|I)(?![A-Za-z])', sp)
    return m.group(1) if m else ''
# B-V where HYG has none (~390 of these, mostly faint red dwarfs): from the spectral type (class and subclass), else from
# the main sequence at its M_V (the inverse of MSBV)
SPBV = {'O': (-0.33, -0.31), 'B': (-0.30, -0.07), 'A': (0.00, 0.27), 'F': (0.30, 0.56), 'G': (0.59, 0.80), 'K': (0.82, 1.38), 'M': (1.41, 2.00)}
def bv_of(r):
    if not pd.isna(r.ci): return float(r.ci), False
    import re
    m = re.match(r'^(?:d|sd)?([OBAFGKM])(\d(?:\.\d)?)?', str(r.spect)) if isinstance(r.spect, str) else None
    if m:
        lo, hi = SPBV[m.group(1)]; sub = float(m.group(2)) if m.group(2) else 5
        return lo + (hi - lo) * sub / 9.5, True
    if str(r.spect).startswith('D'): return 0.1, True
    xs = [b for b, _ in MSBV]; ys = [M for _, M in MSBV]
    return float(np.interp(r.absmag, ys, xs)), True
def mass_of(r):
    sp, M, bv = str(r.spect), r.absmag, bv_of(r)[0]
    lc = lumclass(sp)
    if lc == 'WD' or (M > 10 and bv < 0.5): return 0.6
    if lc in ('I', 'Ia', 'Ib', 'Iab'): return min(40, max(8, (10 ** (0.4 * (4.83 - M))) ** 0.31))
    letter = sp[:1] if sp[:1] in GIANT else None
    if lc in ('III', 'II') or (M < interp(MSBV, bv) - 1.5 and bv > 0.3):
        return GIANT.get(letter, 1.5)
    return interp(MS, M)
def name_of(r):
    if isinstance(r.proper, str): return r.proper
    if isinstance(r.bayer, str) and isinstance(r.con, str):   # (Alp-1, Mu, Pi-1, Nu-2: the letter, its number; v133: two-letter ones were 'Pi-11')
        m = re.match(r'([A-Za-z]+)-?(\d*)$', r.bayer); return (GREEK.get(m.group(1), m.group(1)) + m.group(2) if m else r.bayer) + ' ' + r.con
    if not pd.isna(r.flam) and isinstance(r.con, str): return f"{int(r.flam)} {r.con}"
    if isinstance(r.gl, str): return r.gl.strip().replace('  ', ' ')
    if not pd.isna(r.hd): return f"HD {int(r.hd)}"
    if not pd.isna(r.hip): return f"HIP {int(r.hip)}"
    return f"HYG {int(r.id)}"
sel = d[(d.dist < 20) | (d.proper.notna() & (d.dist < 1000))]
# whole systems: every member of a selected star's group
groups = set(sel.comp_primary)
mem = d[d.comp_primary.isin(groups) & (d.dist < 1000)]
rows = []
for gid, g in mem.groupby('comp_primary'):
    g = g.sort_values('mag')
    masses, pos, vel, Ls, flags = [], [], [], [], 0
    prim = g.iloc[0]
    rvp = prim.rv if prim.rv != 0 else next((r.rv for _, r in g.iterrows() if r.rv != 0), 0)   # (a member's known radial velocity serves for all)
    for _, r in g.iterrows():
        m = mass_of(r)
        x = T @ np.array([r.x, r.y, r.z])                      # pc, Galactic
        v = np.array([r.vx, r.vy, r.vz]) * 977792.0             # km/s, equatorial
        if isinstance(r.proper, str) and r.proper in KIN_FIX:   # (v156)
            ra, de, pa, pd, rv = KIN_FIX[r.proper]; ra, de = math.radians(ra), math.radians(de)
            u = np.array([math.cos(de) * math.cos(ra), math.cos(de) * math.sin(ra), math.sin(de)])
            ea = np.array([-math.sin(ra), math.cos(ra), 0.0]); ed = np.array([-math.sin(de) * math.cos(ra), -math.sin(de) * math.sin(ra), math.cos(de)])
            v = rv * u + 4.740470446 * r.dist / 1000 * (pa * ea + pd * ed); r = r.copy(); r['rv'] = rv
        if r.rv == 0 and r.dist > 0:                            # radial velocity unknown: a member's, or drawn
            u = np.array([r.x, r.y, r.z]) / r.dist
            v = v + u * (rvp if rvp != 0 else random.Random(int(prim.id)).gauss(0, 25))
            if rvp == 0: flags |= 2
        masses.append(m); pos.append(x); vel.append(T @ v)
        bvr = bv_of(r)[0]
        Ls.append(10 ** (0.4 * (4.74 - (r.absmag + bc(teff(bvr))))))
    nm = name_of(prim)
    lit = next((MASS_LIT[n] for n in [prim.proper] + list(g.proper.dropna()) if n in MASS_LIT), None)
    M = lit if lit else sum(masses)
    if lit: flags |= 1
    w = np.array(masses) / sum(masses)
    P = (np.array(pos) * w[:, None]).sum(0); Vv = (np.array(vel) * w[:, None]).sum(0)
    Mv = -2.5 * math.log10(sum(10 ** (-0.4 * a) for a in g.absmag))
    bv, bvEst = bv_of(prim)
    if bvEst: flags |= 4
    # (v132: a proper name, shown on the map; others only as the target. The catalogue's 'proper' field also has some catalogue
    # numbers (Wolf 359, Ross 128, Lalande 21185, 82 G. Eri, EZ Aqr...): those count as designations)
    # (v133: Bayer and Flamsteed designations count as names too: tau Ceti, 61 Cygni, many of them bright stars)
    if (isinstance(prim.proper, str) and not re.match(r'(Wolf|Lalande|Ross|Lacaille|Struve|Groombridge|Kruger|EZ|\d+ G\.) ', prim.proper)) \
       or (isinstance(prim.con, str) and (isinstance(prim.bayer, str) or not pd.isna(prim.flam))): flags |= 8
    t = teff(bv); Lp = Ls[0]; R = math.sqrt(Lp) * (5772 / t) ** 2
    if lumclass(prim.spect) == 'WD' or (prim.absmag > 10 and bv < 0.5): R = 0.013
    sp = str(prim.spect).split()[0] if isinstance(prim.spect, str) else ''
    sp = SPECT_FIX.get(nm, sp.rstrip('.').rstrip(':'))
    rows.append([nm, *[round(float(c), 4) for c in P], *[round(float(c), 2) for c in Vv], float(f'{M:.3g}'), round(Mv, 2), round(float(bv), 2),
                 float(f'{R:.3g}'), float(f'{sum(Ls):.3g}'), sp[:12], len(g), flags])
rows.sort(key=lambda r: math.hypot(r[1], r[2], r[3]))
print(len(rows), 'systems;', sum(r[13] for r in rows), 'stars;', sum(1 for r in rows if r[14] & 1), 'published masses', file=sys.stderr)
json.dump(rows, sys.stdout, ensure_ascii=False, separators=(',', ':'))
