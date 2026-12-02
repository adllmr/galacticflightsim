"""Build the game's stellar streams: particle spray in the game's own forces (build.js, run in the page served on
localhost:8765), compared with the observed tracks (tracks.json, from galstreams), encoded for index.html.
Output: streams.json (meta + base64 Int16 particles: X, Y, Z (10 pc), U, V, W (0.1 km/s; heliocentric Galactic, as
SAT_DATA), release time (Myr), arm (-1 leading, +1 trailing), smoothing (10 pc)), and the comparison in streams_cmp.json."""
import asyncio, json, base64, sys, os
import numpy as np
from run import run, TR
# (v153) each stream's release start (tStart) chosen by tune.py so that its particles lie mostly along the observed track (in_track:
# within 2 degrees of it) while still covering it (covered_1deg), rather than wrapping round the Galaxy far past the stretch seen.
# A little longer than the track where it is limited by the surveys (Fimbulthul, behind the bulge; NGC 5466, M5); Ophiuchus keeps
# 700 Myr of release, so the bar fans its older stars out round its short, observed core.
CFG = {
  # progenitors in the game: Sagittarius (bound mass, Vasiliev & Belokurov 2020), Palomar 5 and NGC 5466 (LVDB masses)
  'Sagittarius':   {'prog': 'Sagittarius', 'm': 4.0e8, 'tStart': -2000, 'N': 4000, 'h': 1.0, 'hProg': 0.5, 'seed': 7},
  'Pal 5':         {'prog': 'Palomar 5', 'm': 16218, 'tStart': -2000, 'N': 1000, 'h': 1.0, 'hProg': 0.5, 'seed': 5},
  'NGC 5466':      {'prog': 'NGC 5466', 'm': 83176, 'tStart': -1000, 'N': 1000, 'h': 1.0, 'hProg': 0.5, 'seed': 17},
  # no progenitor left: clusters (GD-1, ATLAS-Aliqa Uma, Phoenix) and small dwarfs (Orphan-Chenab, Jhelum, Indus; by
  # their widths) placed on the observed track, dissolved at tEnd
  'GD-1':          {'anchorFrac': 0.5, 'm': 2e4, 'a': 0.01, 'tStart': -2000, 'tEnd': -100, 'N': 1500, 'h': 1.0, 'hProg': 0.5, 'seed': 11},
  'Orphan-Chenab': {'anchorFrac': 0.6, 'm': 5e6, 'a': 0.2, 'tStart': -1500, 'tEnd': -300, 'N': 2000, 'h': 1.0, 'hProg': 0.5, 'seed': 13},
  'Jhelum':        {'anchorFrac': 0.5, 'm': 1e6, 'a': 0.1, 'tStart': -350, 'tEnd': -100, 'N': 800, 'h': 1.0, 'hProg': 0.5, 'seed': 19},
  'ATLAS-Aliqa Uma': {'anchorFrac': 0.5, 'm': 5e4, 'a': 0.01, 'tStart': -1500, 'tEnd': -100, 'N': 800, 'h': 1.0, 'hProg': 0.5, 'seed': 19},
  'Phoenix':       {'anchorFrac': 0.5, 'm': 3e4, 'a': 0.01, 'tStart': -500, 'tEnd': -100, 'N': 600, 'h': 1.0, 'hProg': 0.5, 'seed': 19},
  'Indus':         {'anchorFrac': 0.5, 'm': 1e6, 'a': 0.1, 'tStart': -350, 'tEnd': -100, 'N': 800, 'h': 1.0, 'hProg': 0.5, 'seed': 19},
  # (v151) tails of clusters and a dwarf in the game (LVDB masses; Tucana III: its dark halo, a guess). Released over the last 1.5 Gyr
  # (M92 0.6 Gyr, on a fast inner orbit; Tucana III 0.5 Gyr, being torn apart now): the tails seen are short, and those released earlier spread round the whole orbit
  'Fimbulthul':    {'prog': 'NGC 5139', 'm': 2818383, 'tStart': -350, 'N': 1000, 'h': 0.5, 'hProg': 0.25, 'seed': 23},
  'Gjöll':         {'prog': 'NGC 3201', 'm': 147911, 'tStart': -700, 'N': 1000, 'h': 1.0, 'hProg': 0.5, 'seed': 29},
  'Fjörm':         {'prog': 'NGC 4590', 'm': 134896, 'tStart': -1500, 'N': 1000, 'h': 1.0, 'hProg': 0.5, 'seed': 31},
  'M5':            {'prog': 'NGC 5904', 'm': 436516, 'tStart': -700, 'N': 800, 'h': 1.0, 'hProg': 0.5, 'seed': 37},
  'M92':           {'prog': 'NGC 6341', 'm': 323594, 'tStart': -500, 'N': 800, 'h': 1.0, 'hProg': 0.5, 'seed': 41},
  'Tucana III':    {'prog': 'Tucana III', 'm': 2e6, 'tStart': -350, 'N': 600, 'h': 1.0, 'hProg': 0.5, 'seed': 43},
  # dissolved: a cluster close to the bar (Ophiuchus), the most metal-poor (C-19, wide and hot), two dwarfs (Cetus-Palca, LMS-1; their
  # anchors and masses chosen from a small grid, as the closest to the observed tracks)
  'Ophiuchus':     {'anchorFrac': 0.5, 'm': 2e4, 'a': 0.01, 'tStart': -700, 'tEnd': -100, 'N': 600, 'h': 0.5, 'hProg': 0.25, 'seed': 47},
  'C-19':          {'anchorFrac': 0.5, 'm': 2e5, 'a': 0.03, 'tStart': -1500, 'tEnd': -1000, 'N': 800, 'h': 1.0, 'hProg': 0.5, 'seed': 53},
  'Cetus-Palca':   {'anchorFrac': 0.3, 'm': 2e7, 'a': 0.5, 'tStart': -2000, 'tEnd': -500, 'N': 1500, 'h': 1.0, 'hProg': 0.5, 'seed': 59},
  'LMS-1':         {'anchorFrac': 0.25, 'm': 2e6, 'a': 0.5, 'tStart': -1000, 'tEnd': -300, 'N': 1500, 'h': 1.0, 'hProg': 0.5, 'seed': 61},
}
# label, colour; L: V-band luminosity in the stream (Lsun): Sgr 70% of 1.1e8 (Niederste-Ostholt et al. 2010); Orphan-Chenab
# the progenitor's 3.8e5 (Koposov et al. 2019); NGC 5466 about a third of the cluster's; the rest Patrick et al. 2022 (observed
# parts). wObs: the observed width (kpc; Patrick et al. 2022; Sgr ~1.5 kpc); pop: [kind, [Fe/H]] for its stars
META = {'Sagittarius': {'label': 'Sagittarius stream', 'col': '#ffb060', 'L': 7.7e7, 'wObs': 1.5, 'pop': ['dwarf', -1.2]},
        'Pal 5': {'label': 'Palomar 5 tails', 'col': '#8fd0ff', 'L': 1.37e4, 'wObs': 0.042, 'pop': ['gc', -1.41]},
        'NGC 5466': {'label': 'NGC 5466 tails', 'col': '#ffe070', 'L': 2.0e4, 'wObs': 0.05, 'pop': ['gc', -1.98]},
        'GD-1': {'label': 'GD-1', 'col': '#c8a0ff', 'L': 3.45e3, 'wObs': 0.03, 'pop': ['gc', -2.24]},
        'Orphan-Chenab': {'label': 'Orphan–Chenab stream', 'col': '#80ffb0', 'L': 3.8e5, 'wObs': 0.2, 'pop': ['dwarf', -1.9]},
        'Jhelum': {'label': 'Jhelum', 'col': '#ff8fa0', 'L': 8.25e3, 'wObs': 0.24, 'pop': ['dwarf', -1.9]},
        'ATLAS-Aliqa Uma': {'label': 'ATLAS–Aliqa Uma', 'col': '#b0ff60', 'L': 8.95e3, 'wObs': 0.06, 'pop': ['gc', -2.2]},
        'Phoenix': {'label': 'Phoenix', 'col': '#ff7050', 'L': 2.75e3, 'wObs': 0.041, 'pop': ['gc', -2.7]},
        'Indus': {'label': 'Indus', 'col': '#60e0e0', 'L': 1.31e4, 'wObs': 0.26, 'pop': ['dwarf', -1.9]},
        # (v151; luminosities rough: the tails' share of their cluster's light, or the stream's estimated stellar mass)
        'Fimbulthul': {'label': 'Fimbulthul (ω Cen tails)', 'col': '#ff70d0', 'L': 3e4, 'wObs': 0.04, 'pop': ['gc', -1.53]},
        'Gjöll': {'label': 'Gjöll (NGC 3201 tails)', 'col': '#7090ff', 'L': 1e4, 'wObs': 0.04, 'pop': ['gc', -1.48]},
        'Fjörm': {'label': 'Fjörm (M68 tails)', 'col': '#e0ff70', 'L': 1e4, 'wObs': 0.06, 'pop': ['gc', -2.33]},
        'M5': {'label': 'M5 tails', 'col': '#ffc0a0', 'L': 1e4, 'wObs': 0.03, 'pop': ['gc', -1.31]},
        'M92': {'label': 'M92 tails', 'col': '#a0a0ff', 'L': 5e3, 'wObs': 0.03, 'pop': ['gc', -2.35]},
        'Tucana III': {'label': 'Tucana III stream', 'col': '#ff50ff', 'L': 5e2, 'wObs': 0.08, 'pop': ['dwarf', -2.42]},
        'Ophiuchus': {'label': 'Ophiuchus', 'col': '#ff4060', 'L': 1e3, 'wObs': 0.02, 'pop': ['gc', -1.95]},
        'C-19': {'label': 'C-19', 'col': '#e8e8e8', 'L': 1e4, 'wObs': 0.15, 'pop': ['gc', -3.4]},
        'Cetus-Palca': {'label': 'Cetus–Palca', 'col': '#c070ff', 'L': 3e5, 'wObs': 1.0, 'pop': ['dwarf', -2.0]},
        'LMS-1': {'label': 'LMS-1 (Wukong)', 'col': '#50d090', 'L': 5e5, 'wObs': 0.5, 'pop': ['dwarf', -2.1]}}
for n, c in CFG.items():
    if 'anchorFrac' in c:
        T = TR[n]; i = int(round(c['anchorFrac'] * (len(T['x']) - 1))); c['anchor'] = T['x'][i] + T['v'][i]
res = asyncio.run(run({n: {k: v for k, v in c.items() if k != 'anchorFrac'} for n, c in CFG.items()}))
out = []
for n, c in CFG.items():
    P = np.array(json.load(open(os.path.join(os.environ.get('STREAM_OUT', '.'), f"out_{n.replace(' ', '_')}.json")))['P'])
    keep = np.all(np.abs(P[:, :3]) < 320, axis=1) & np.all(np.abs(P[:, 3:6]) < 3200, axis=1)
    P = P[keep]
    # each particle's own smoothing for its light and stars: half the distance to its 8th nearest neighbour (adaptive, as in
    # SPH: wide where the particles are sparse, so a stream seen from close by is a band rather than a string of blobs), at
    # least the stream's observed width
    from scipy.spatial import cKDTree
    d8 = cKDTree(P[:, :3]).query(P[:, :3], k=9)[0][:, 8]
    A = np.zeros((len(P), 9), dtype=np.int16)
    A[:, 0:3] = np.round(P[:, 0:3] * 100); A[:, 3:6] = np.round(P[:, 3:6] * 10); A[:, 6] = np.round(P[:, 6]); A[:, 7] = P[:, 7]
    nn = float(np.median(cKDTree(P[:, :3]).query(P[:, :3], k=2)[0][:, 1]))
    w = round(max(META[n]['wObs'], 1.5 * nn), 3)        # the stream's smoothing: its width, or wider than the particles' spacing
    A[:, 8] = np.round(np.clip(np.maximum(w, 0.5 * d8), w, max(w, 5.0)) * 100)   # (at most 5 kpc)
    out.append({'name': n, **META[n], 'w': w, 'prog': c.get('prog'), 'tStart': c['tStart'], 'm': c['m'], 'a': c.get('a'), 'tEnd': c.get('tEnd', 0),
                'n': int(len(P)), 'ref': TR[n]['ref'], 'cmp': res[n], 'b64': base64.b64encode(A.tobytes()).decode()})
    print(n, len(P), 'dropped', int((~keep).sum()), 'w kpc', w)
json.dump(out, open('streams.json', 'w')); json.dump({o['name']: o['cmp'] for o in out}, open('streams_cmp.json', 'w'), indent=1)
print('bytes', sum(len(o['b64']) for o in out))
