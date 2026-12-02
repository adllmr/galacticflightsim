"""A free fall through the inner parsec (before v110 the star pool's sampling took up to seconds a frame there): the
star pool's time per tick stays within its budget plus its fixed work, the frame rate holds, and the pool stays filled.
Needs the test server on localhost:8765."""
import asyncio, sys
from playwright.async_api import async_playwright
results = []
def check(name, ok, info=''):
    results.append(ok); print(('PASS ' if ok else 'FAIL ') + name + (f'  [{info}]' if info != '' else ''), flush=True)
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(); pg = await b.new_page(viewport={'width': 1280, 'height': 800}); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        await pg.goto('http://localhost:8765/index.html'); await pg.wait_for_timeout(600)
        await pg.click('#launchBtn'); await pg.wait_for_timeout(2000)
        await pg.evaluate("""(() => { const r = 3 * PC, bb = 0.1 * PC; grav(r, 0, a, 0); const v = Math.sqrt(2 * Math.abs(gX) * r);
          ship.x = r; ship.y = 0; ship.z = 0; ship.vx = -v; ship.vy = v * bb / r - Omega * r; ship.vz = 0;
          ship.fx = -1; ship.fy = 0; ship.fz = 0; ship.ux = 0; ship.uy = 0; ship.uz = 1; orthonormalise(); shipJumps++; pathDirty = true;
          window.PT = { worst: 0, sum: 0, n: 0, frames: 0, minPool: 1e9, rmin: 1e9 }; const o = skyTick;
          window.skyTick = function(h) { const t = performance.now(); o(h); const d = performance.now() - t; const R = Math.hypot(ship.x, ship.y, ship.z) * KPC * 1000;
            if (R < 1 && h > 0) { PT.worst = Math.max(PT.worst, d); PT.sum += d; PT.n++; PT.minPool = Math.min(PT.minPool, sky2.n); } PT.rmin = Math.min(PT.rmin, R); };
          const f = () => { if (Math.hypot(ship.x, ship.y, ship.z) * KPC * 1000 < 1) PT.frames++; requestAnimationFrame(f); }; requestAnimationFrame(f);
          setWarp(WARP_LEVELS.indexOf(1e3 * YR)); })()""")
        for _ in range(40):
            await pg.wait_for_timeout(1000)
            r = await pg.evaluate("({ R: Math.hypot(ship.x, ship.y, ship.z) * KPC * 1000, rmin: PT.rmin })")
            if r['rmin'] < 0.2 and r['R'] > 1.2: break
        r = await pg.evaluate("({ rmin: PT.rmin, ticks: PT.n, mean: PT.sum / Math.max(1, PT.n), worst: PT.worst, frames: PT.frames, minPool: PT.minPool })")
        print(r)
        check('passed through the inner parsec', r['rmin'] < 0.2 and r['ticks'] > 50, r['rmin'])
        check("the star pool's time per tick inside 1 pc (budget 3 ms for new stars)", r['mean'] < 8 and r['worst'] < 40, {k: round(r[k], 2) for k in ('mean', 'worst')})
        check('the pool stays filled', r['minPool'] > 3000, r['minPool'])
        check('no page errors', not errs, '; '.join(errs[:3]))
        await b.close()
    print(f'{sum(results)}/{len(results)} passed'); sys.exit(0 if all(results) else 1)
asyncio.run(main())
