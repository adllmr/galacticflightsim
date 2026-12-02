"""The ship follows its projected orbit (rewritten v122; the old version predicted 120 Myr ahead from a Sgr A* start, whose
projected orbit now covers days): from the Sun's neighbourhood (3 orbits, ~660 Myr ahead), the predicted position 100 Myr on
is unchanged by warp changes, the ship stays on the projected orbit, and arrives where the first prediction said."""
import asyncio, sys
from playwright.async_api import async_playwright
# the projected orbit's position at absolute time T (linear between its points), in pc; null beyond it
PRED = r"""(T) => { const rel = T - simTime + path.elapsed; let p = null;
  for (let k = 0; k < path.count; k++) { const i = (path.head + k) % path.n; if (path.t[i] >= rel) {
    if (!k) return [path.x[i] * KPC * 1000, path.y[i] * KPC * 1000, path.z[i] * KPC * 1000];
    const f = (rel - path.t[p]) / (path.t[i] - path.t[p]); return ['x', 'y', 'z'].map(c => (path[c][p] + f * (path[c][i] - path[c][p])) * KPC * 1000); }
    p = i; } return null; }"""
NEAR = r"""() => { let best = 1e9; for (let k = 0; k < Math.min(path.count, 50); k++) { const i = (path.head + k) % path.n; best = Math.min(best, Math.hypot(path.x[i] - ship.x, path.y[i] - ship.y, path.z[i] - ship.z)); } return best * KPC * 1000; }"""
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(); pg = await b.new_page(); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
        res = []
        def check(name, ok, info=''): res.append(bool(ok)); print(('PASS ' if ok else 'FAIL ') + name, info, flush=True)
        await pg.goto('http://localhost:8765/index.html'); await pg.wait_for_timeout(1500)
        await pg.evaluate("selectLP('sun')"); await pg.click('#launchBtn')
        await pg.wait_for_function("path.count > 1000 && !pathInFlight", timeout=20000)
        T = await pg.evaluate("simTime + 100 / MYR")
        p0 = await pg.evaluate(PRED, T); shifts = []; near = []
        for W in ['1 Myr/s', '100 kyr/s', '10 Myr/s', '1 Myr/s', '10 kyr/s']:   # (~30 Myr of the 100 in all)
            await pg.evaluate(f"setWarp(WARP_NAMES.indexOf('{W}'))"); await pg.wait_for_timeout(1200)
            # (paused between ticks: running, the ship shown is up to a tick ahead of its integrated state)
            await pg.evaluate("paused = true"); await pg.wait_for_timeout(100)
            await pg.wait_for_function("path.count > 0 && !pathInFlight", timeout=20000)
            q = await pg.evaluate(PRED, T)
            if q and p0: shifts.append(round(sum((q[c] - p0[c]) ** 2 for c in range(3)) ** 0.5, 4))
            # (the integrated state, trajState: the ship shown is carried a partial step on from it)
            near.append(round(await pg.evaluate(r"""(() => { const s = trajState(), rel = s.t - path.t0; let p = -1;
              for (let k = 0; k < path.count; k++) { let i = (path.head + k) % path.n; if (path.t[i] >= rel) { if (p < 0) { p = i; i = (path.head + 1) % path.n; }   // (behind the first point left: back along the first segment)
                const f = (rel - path.t[p]) / (path.t[i] - path.t[p]); return Math.hypot(...['x', 'y', 'z'].map(c => path[c][p] + f * (path[c][i] - path[c][p]) - s[c])) * KPC * 1000; } p = i; }
              return 1e9; })()"""), 4))
            await pg.evaluate("paused = false")
        check('projected orbit 100 Myr ahead, unchanged by warp changes (pc)', p0 and len(shifts) == 5 and max(shifts) < 0.05, shifts)
        check('ship on its projected orbit (pc from where it puts the ship now; its points ~7 pc apart, interpolated)', max(near) < 0.05, near)
        # on to T (paused there, between ticks), and where the first prediction put the ship at that moment
        r = await pg.evaluate(f"""async () => {{ setWarp(WARP_NAMES.indexOf('10 Myr/s')); paused = true; await new Promise(r => setTimeout(r, 50));
          let n = 0; while (simTime < {T} - 2 * Dt && n < 1e5) {{ tick(); n++; }} setWarp(WARP_NAMES.indexOf('1 kyr/s')); while (simTime < {T} && n < 4e5) {{ tick(); n++; }}
          paused = false; return [ship.x * KPC * 1000, ship.y * KPC * 1000, ship.z * KPC * 1000, simTime]; }}""")
        # (T overshot by under a 100 kyr/s tick, ~1.7 kyr: ~0.4 pc at 245 km/s; so the last ticks are small)
        d = sum((r[c] - p0[c]) ** 2 for c in range(3)) ** 0.5
        over = (r[3] - T) * await pg.evaluate("MYR") * 1e6
        check('arrived where first predicted, 100 Myr on (pc; overshoot in years)', d < 0.5 and 0 <= over < 2e4, [round(d, 3), round(over, 1)])
        check('no page errors', not errs, errs[:3])
        print(f"{sum(res)}/{len(res)} passed"); await b.close()
        sys.exit(0 if all(res) else 1)
asyncio.run(main())
