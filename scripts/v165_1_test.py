"""v165.1: the (L_z, E) of an orbit round both stars of a binary (Cygnus X-1) the pair's all along the projected orbit (before, it jumped
between the pair's and the ship's own); the journey's corrections aimed on the side the ship is passing (keepPlane; the flight itself:
scripts/v165_1_fly.py, ~4 min)."""
import asyncio, sys
from playwright.async_api import async_playwright
LAUNCHED = "!menuOpen() && !pathInFlight && path.count > 0"
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(); pg = await b.new_page(viewport={'width': 1200, 'height': 800}); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        res = []
        def check(name, ok, info=''): res.append(bool(ok)); print(('PASS ' if ok else 'FAIL ') + name, info, flush=True)
        await pg.goto('http://localhost:8765/index.html'); await pg.wait_for_timeout(1500)
        j = await pg.evaluate("starObjs().findIndex(o => o.name === 'Cygnus X-1' && o.bary)")
        await pg.evaluate(f"openMenu(); selectLP('star:{j}'); launch()"); await pg.wait_for_function(LAUNCHED, timeout=90000); await pg.wait_for_timeout(1500)
        r = await pg.evaluate("""(() => { const n = pathN(); let l0 = Infinity, l1 = -Infinity, e0 = Infinity, e1 = -Infinity;
          for (let k = 0; k < n; k++) { const i = (path.head + k) % path.n, L = path.v[2 * i], E = path.v[2 * i + 1]; l0 = Math.min(l0, L); l1 = Math.max(l1, L); e0 = Math.min(e0, E); e1 = Math.max(e1, E); }
          const sh = elzShip(); return { n, dL: l1 - l0, dE: e1 - e0, L: sh.L, E: sh.E }; })()""")
        check('round both stars of Cygnus X-1: the projected orbit\'s (L_z, E) the pair\'s all along (v165: L_z 480-3,000 against 1,743)', r['n'] > 50 and r['dL'] < 5 and r['dE'] < 500, r)
        check('no page errors', not errs, errs[:3])
        print(f'{sum(res)} of {len(res)} checks passed'); await b.close()
        sys.exit(0 if all(res) else 1)
asyncio.run(main())
