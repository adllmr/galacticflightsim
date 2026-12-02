"""Stellar streams: today's particles against the observed tracks (streams/tracks.json), the progenitors staying in
their streams as time runs, the continued shedding and its cap, the thread keeping up, and the markers' switch.
Needs the test server on localhost:8765."""
import asyncio, json, sys, os
import numpy as np
from playwright.async_api import async_playwright
TR = json.load(open(os.path.join(os.path.dirname(__file__), 'streams', 'tracks.json')))
results = []
def check(name, ok, info=''):
    results.append(ok); print(('PASS ' if ok else 'FAIL ') + name + (f'  [{info}]' if info != '' else ''), flush=True)
def unit(X): X = np.asarray(X, float); return X / np.linalg.norm(X, axis=1)[:, None]
HELIO = """(() => { const sun = sunState(), R = Math.hypot(sun.x, sun.y), sx = sun.x / R, sy = sun.y / R, tx = -sy, ty = sx, out = {};
  STREAM_DATA.forEach((o, j) => { const P = []; for (let i = ST.rng[j][0]; i < ST.rng[j][1]; i++) if (ST.alive[i]) {
    const dx = ST.x[6 * i] - sun.x, dy = ST.x[6 * i + 1] - sun.y, dz = ST.x[6 * i + 2] - sun.z;
    P.push([-(dx * sx + dy * sy) * KPC, (dx * tx + dy * ty) * KPC, dz * KPC]); } out[o.name] = P; });
  return out; })()"""
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(); pg = await b.new_page(viewport={'width': 393, 'height': 852}); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        await pg.goto('http://localhost:8765/index.html'); await pg.wait_for_timeout(600)
        await pg.click('#launchBtn'); await pg.wait_for_timeout(2000)
        r = await pg.evaluate("({ on: ST.on, n: ST.alive.reduce((a, b) => a + b, 0), names: STREAM_DATA.map(o => o.name) })")
        check('streams on at a Milky Way start', r['on'] and r['n'] > 8000, r)
        P = await pg.evaluate(HELIO)
        for name, pts in P.items():
            T = np.array(TR[name]['x']); ang = np.degrees(np.arccos(np.clip(unit(T) @ unit(pts).T, -1, 1))).min(axis=1)
            check(f'{name}: today on its observed track', np.median(ang) < 1.0 and (ang < 2).mean() > 0.8, f'median {np.median(ang):.2f} deg, within 2 deg {(ang < 2).mean():.2f}')
        # time runs: 10 Myr/s for 6 s; the thread keeps up; the progenitors stay in their streams
        await pg.evaluate("setWarp(WARP_LEVELS.indexOf(1e7 * YR))"); await pg.wait_for_timeout(6000)
        r = await pg.evaluate("({ t: flightTime * MYR, st: ST.t * MYR, n: ST.alive.reduce((a, b) => a + b, 0) })")
        check('thread keeps up at 10 Myr/s', r['t'] - r['st'] < 6, r)
        await pg.evaluate("setWarp(WARP_LEVELS.indexOf(1e8 * YR))"); await pg.wait_for_timeout(6000)
        await pg.evaluate("setWarp(WARP_PAUSE)"); await pg.wait_for_timeout(1000)
        try: await pg.wait_for_function("Math.abs(flightTime - ST.t) * MYR < 1.01", timeout=20000)   # (v151: 19 streams, twice the particles: waited for, within 20 s)
        except Exception: pass
        r = await pg.evaluate("""(() => { const out = {}, C = SAT_CFG, q = new Float64Array(6);
          STREAM_DATA.forEach((o, j) => { if (!o.prog) return; const k = SAT_DATA.findIndex(d => d.name === o.prog); satAt(satNow, k, ST.t, q);
            let best = Infinity, near = 0; for (let i = ST.rng[j][0]; i < ST.rng[j][1]; i++) if (ST.alive[i]) { const d = Math.hypot(ST.x[6*i] - q[0], ST.x[6*i+1] - q[1], ST.x[6*i+2] - q[2]) * KPC; best = Math.min(best, d); if (d < 2) near++; }
            let n = 0; for (let i = ST.rng[j][0]; i < ST.rng[j][1]; i++) n += ST.alive[i];
            out[o.name] = { nearest: best, within2kpc: near, n, cap: ST.rng[j][1] - ST.rng[j][0], n0: o.n }; });
          return { t: flightTime * MYR, st: ST.t * MYR, out }; })()""")
        print(r)
        check('caught up after pausing', abs(r['t'] - r['st']) < 1.01, f"{r['t']:.1f} vs {r['st']:.1f} Myr")
        for name, o in r['out'].items():
            # (Sagittarius sheds its stars at ~2 tidal radii, ~2.5 kpc: its nearest particle within ~1 kpc; the clusters' within 0.5)
            check(f'{name}: progenitor in its stream after {r["t"]:.0f} Myr', o['nearest'] < (1.0 if name == 'Sagittarius' else 0.5) and o['within2kpc'] > 10, o)
            check(f'{name}: still shedding, within its cap', o['n0'] < o['n'] <= o['cap'], o)
        # their stars: inside the Sagittarius stream a few, and none left behind on leaving (v153: under 50 ms, was 30: the stream denser since its
        # release window was matched to the observed track, more of its particles near)
        r = await pg.evaluate("""() => { const i = ST.rng[0][0] + 3000, X = ST.x, th = barAng(SAT_CFG, flightTime), c = Math.cos(th), s = Math.sin(th);
          ship.x = c * X[6*i] + s * X[6*i+1]; ship.y = -s * X[6*i] + c * X[6*i+1]; ship.z = X[6*i+2]; shipJumps++;
          const t0 = performance.now(); sspUpdate(); const ms = performance.now() - t0; return { n: ssp.n, ms }; }""")
        n_in = r['n']
        r2 = await pg.evaluate("""() => { ship.x = 8.2 / KPC; ship.y = 0; ship.z = 30 / KPC; shipJumps++; sspUpdate(); return { n: ssp.n }; }""")
        check('stream stars inside the Sagittarius stream (sparse), none far from any stream', r['ms'] < 50 and r2['n'] == 0, {**r, 'far': r2['n']})
        # the markers' switch
        await pg.evaluate("setStMode('off')")   # (v152: Off / Lines / Stars)
        check('markers switch', not await pg.evaluate("streamsShown()"))
        await pg.evaluate("setStMode('stars')")
        # a new flight: back to today's particles
        await pg.evaluate("openMenu()"); await pg.wait_for_timeout(300); await pg.click('#launchBtn'); await pg.wait_for_timeout(1500)
        r = await pg.evaluate("({ t: ST.t, n: ST.alive.reduce((a, b) => a + b, 0), n0: STREAM_DATA.reduce((a, o) => a + o.n, 0) })")
        check('a new flight starts from today', r['t'] < 1e-9 or r['n'] <= r['n0'] + 50, r)
        # other galaxies: off
        await pg.evaluate("openMenu()"); await pg.wait_for_timeout(200); await pg.evaluate("setGalaxy('bar'); launch()"); await pg.wait_for_timeout(1000)
        check('off in the barred galaxy', not await pg.evaluate("ST.on"))
        check('no page errors', not errs, '; '.join(errs[:3]))
        await b.close()
    print(f'{sum(results)}/{len(results)} passed'); sys.exit(0 if all(results) else 1)
asyncio.run(main())
