"""v164: the timed checks of v154 (on rails in Earth's orbit at 100 Myr/s) and v155 (the Pleiades' bright stars from Earth's orbit at 1 Myr/s), on a given port (to compare builds)."""
import asyncio, sys
from playwright.async_api import async_playwright
LAUNCHED = "!menuOpen() && !pathInFlight && path.count > 0"
async def main():
    port = sys.argv[1]
    async with async_playwright() as p:
        b = await p.chromium.launch(); pg = await b.new_page(viewport={'width': 1440, 'height': 900})
        await pg.goto(f'http://localhost:{port}/index.html'); await pg.wait_for_timeout(1500)
        await pg.evaluate("openMenu(); selectLP('sunorb'); launch()"); await pg.wait_for_function(LAUNCHED, timeout=90000); await pg.wait_for_timeout(500)
        await pg.evaluate("setWarp(WARP_LEVELS.indexOf(1e8 * YR))"); await pg.wait_for_timeout(3000)
        print('rails', await pg.evaluate("[traj.rail, WARP_NAMES[warpEff], flightTime * MYR, frameCount]"), flush=True)
        k = await pg.evaluate("SAT_DATA.findIndex(o => o.name === 'Melotte 22')")
        await pg.evaluate("openMenu(); selectLP('sunorb'); launch()"); await pg.wait_for_function(LAUNCHED, timeout=90000)
        await pg.evaluate("setView('pilot'); setWarp(WARP_LEVELS.indexOf(1e6 * YR))")
        DR = f"""(() => {{ const C = SAT_CFG, q = new Float64Array(6); satAtRot(satNow, {k}, flightTime, q); const F = starsFrame(), ks = Array.from(F.k.slice(0, F.n)); let mx = 0;
          for (const n of ['Alcyone', 'Maia', 'Taygeta', 'Electra', 'Atlas', 'Merope']) {{ const i = ks.indexOf(C.sun + 1 + starObjs().findIndex(o => o.name === n)); if (i < 0) continue;
            mx = Math.max(mx, Math.hypot(ship.x + F.r[4*i] - q[0], ship.y + F.r[4*i+1] - q[1], ship.z + F.r[4*i+2] - q[2]) * KPC * 1000); }} return [flightTime * MYR, mx]; }})()"""
        mx = 0; arr = []
        for i in range(40): await pg.wait_for_timeout(250); r = await pg.evaluate(DR); mx = max(mx, r[1]); arr.append(round(r[1], 1))
        print('pleiades', r[0], mx, arr, flush=True)
        await b.close()
asyncio.run(main())
