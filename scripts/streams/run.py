"""Run the spray for the streams in the game's page; compare with the observed tracks (tracks.json).
python3 run.py NAME [overrides as json]  -> out_NAME.json (particles: heliocentric X Y Z kpc, U V W km/s, release Myr, arm)"""
import asyncio, json, sys, math, os
import numpy as np
from playwright.async_api import async_playwright
TR = json.load(open('tracks.json'))
def lbd(X):
    X = np.asarray(X); D = np.linalg.norm(X, axis=1)
    return np.degrees(np.arctan2(X[:, 1], X[:, 0])), np.degrees(np.arcsin(X[:, 2] / D)), D
def unit(X): X = np.asarray(X); return X / np.linalg.norm(X, axis=1)[:, None]
def compare(name, P):
    T = np.array(TR[name]['x']); uT, uP = unit(T), unit(P[:, :3])
    ang = np.degrees(np.arccos(np.clip(uT @ uP.T, -1, 1)))            # track points x particles
    j = ang.argmin(axis=1); dmin = ang.min(axis=1)
    DT, DP = np.linalg.norm(T, axis=1), np.linalg.norm(P[:, :3], axis=1)
    dd = (DP[j] - DT) / DT
    # coverage: track points with a particle within 1 deg
    # (v153) the share of the particles within 2 degrees of the observed track (as far as it goes): 1 if the model's stream is no longer
    # (and no wider) than the stream seen; a model running on round the Galaxy far past the observed stretch scores low
    pin = round(float((ang.min(axis=0) < 2).mean()), 2)
    return {'in_track': pin, 'median_deg': round(float(np.median(dmin)), 2), 'p90_deg': round(float(np.percentile(dmin, 90)), 2), 'covered_1deg': round(float((dmin < 1).mean()), 2),
            'median_dD': round(float(np.median(dd)), 3), 'mabs_dD': round(float(np.median(np.abs(dd))), 3), 'worst_track_pts': [int(i) for i in np.argsort(dmin)[-3:]]}
async def run(cfgs):
    async with async_playwright() as p:
        b = await p.chromium.launch(); pg = await b.new_page()
        await pg.goto('http://localhost:8765/index.html'); await pg.wait_for_timeout(800)
        await pg.add_script_tag(path='build.js')
        info = await pg.evaluate("SB.setup()"); print('setup', info)
        res = {}
        for name, c in cfgs.items():
            r = await pg.evaluate("""(c) => {
              let ic, k;
              if (c.prog) { k = SB.index(c.prog); ic = Array.from(SB.C.ic.subarray(6 * k, 6 * k + 6)); }
              else ic = SB.fromHelio(...c.anchor);
              const s = SB.spray({ ...c, ic, k });
              const P = []; for (let i = 0; i < c.N; i++) P.push(SB.toHelio(s.out.subarray(6 * i, 6 * i + 6)).concat([s.tr[i], s.arm[i]]));
              // the progenitor's orbit (helio), today back ~ to tStart, every ~10 Myr
              const O = [], q = new Float64Array(6); for (let t = 0; t >= c.tStart; t -= 10) O.push(SB.toHelio(SB.progAt(s.prog, t / MYR, q)).slice(0, 3));
              return { P, ms: s.ms, O };
            }""", c)
            P = np.array(r['P']); cmp = compare(name, P)
            print(name, f"{r['ms']/1000:.1f} s", cmp, flush=True)
            json.dump({'cfg': c, 'P': r['P'], 'orbit': r['O'], 'cmp': cmp}, open(os.path.join(os.environ.get('STREAM_OUT', '.'), f"out_{name.replace(' ', '_')}.json"), 'w'))   # (v152: trial runs elsewhere, STREAM_OUT)
            res[name] = cmp
        await b.close()
    return res
CFG = {
  'Pal 5': {'prog': 'Palomar 5', 'm': 16218, 'tStart': -3000, 'N': 600, 'h': 1.0, 'hProg': 0.5, 'seed': 5},
}
if __name__ == '__main__':
    name = sys.argv[1]; c = dict(CFG.get(name, {}))
    if 'anchorFrac' in (json.loads(sys.argv[2]) if len(sys.argv) > 2 else {}):
        f = json.loads(sys.argv[2])['anchorFrac']; T = TR[name]; i = int(round(f * (len(T['x']) - 1))); c['anchor'] = T['x'][i] + T['v'][i]
    if len(sys.argv) > 2: c.update({k: v for k, v in json.loads(sys.argv[2]).items() if k != 'anchorFrac'})
    asyncio.run(run({name: c}))
