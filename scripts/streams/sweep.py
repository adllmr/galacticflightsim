"""Try a grid of spray settings for one stream and print how close each comes to the observed track (v152). The trial outputs go to a
temporary folder (STREAM_OUT), not here. python3 sweep.py NAME '{"anchorFrac": [0.2, 0.5], "m": [2e6, 5e6]}' '{"a": 0.5, "tStart": -3000,
"tEnd": -300, "N": 600, "h": 1.0, "hProg": 0.5, "seed": 61}'"""
import asyncio, json, sys, itertools, os, tempfile
os.environ.setdefault('STREAM_OUT', tempfile.mkdtemp(prefix='stream-sweep-'))
from run import run, TR
import run as R
name = sys.argv[1]; grid = json.loads(sys.argv[2]); base = json.loads(sys.argv[3])
cfgs = {}; keys = list(grid)
for vals in itertools.product(*[grid[k] for k in keys]):
    c = dict(base); c.update(dict(zip(keys, vals)))
    if 'anchorFrac' in c: T = TR[name]; i = int(round(c.pop('anchorFrac') * (len(T['x']) - 1))); c['anchor'] = T['x'][i] + T['v'][i]
    tag = name + ' ' + ' '.join(f'{k}={v}' for k, v in zip(keys, vals)); cfgs[tag] = c; R.TR[tag] = TR[name]
asyncio.run(run(cfgs))
print('trial outputs in', os.environ['STREAM_OUT'])
