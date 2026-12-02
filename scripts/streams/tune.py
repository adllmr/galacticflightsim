"""(v153) Scan each stream's release start (tStart) and print, per value, the share of its particles within 2 degrees of the observed
track (in_track), the track's coverage and the median offset: to choose release windows matching the observed extents. Trial
outputs in a temporary folder. python3 tune.py [names...]"""
import asyncio, json, sys, os, tempfile
os.environ.setdefault('STREAM_OUT', tempfile.mkdtemp(prefix='stream-tune-'))
from run import run, TR
import run as R
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'build_streams.py')).read()
ns = {}; exec(src[src.index('CFG = {'):src.index('# label, colour')], ns); CFG = ns['CFG']
GRID = [-4000, -3000, -2000, -1500, -1000, -700, -500, -350, -250, -150]
names = sys.argv[1:] or list(CFG)
cfgs = {}
for n in names:
    c0 = dict(CFG[n])
    if 'anchorFrac' in c0: T = TR[n]; i = int(round(c0.pop('anchorFrac') * (len(T['x']) - 1))); c0['anchor'] = T['x'][i] + T['v'][i]
    for t in GRID:
        if t >= c0.get('tEnd', 0) - 50: continue
        c = dict(c0); c['tStart'] = t; tag = f'{n}|{t}'; cfgs[tag] = c; R.TR[tag] = TR[n]
res = asyncio.run(run(cfgs))
json.dump(res, open(os.path.join(os.environ['STREAM_OUT'], 'tune.json'), 'w'))
print('\nstream, tStart: in_track covered_1deg median_deg (current *)')
for tag, r in res.items():
    n, t = tag.split('|'); print(f"{n:16s} {t:>6s}{'*' if int(t) == CFG[n]['tStart'] else ' '} {r['in_track']:.2f} {r['covered_1deg']:.2f} {r['median_deg']:.2f}")
