"""v167.19 scratch: each nebula start: the distance to the nebula's body (and the drawn frame's origin vs its host's) over time."""
import asyncio, sys
from playwright.async_api import async_playwright
LAUNCHED = "!menuOpen() && !pathInFlight && path.count > 0"
DIST = """(() => { const k = targetBody; satAtRot(satNow, k, flightTime, satOut); const d = Math.hypot(satOut[0] - ship.x, satOut[1] - ship.y, satOut[2] - ship.z) / PC;
  const nb = nebBuild().find(n => n.kb === k), F = nebFrame(nb, {}), kb = nb.kb; nb.kb = -1; const G = nebFrame(nb, {}); nb.kb = kb;
  return [+(flightTime * MYR).toFixed(2), +d.toFixed(2), +(Math.hypot(F.c[0] - G.c[0], F.c[1] - G.c[1], F.c[2] - G.c[2]) / PC).toFixed(3)]; })()"""
async def main():
    keys = sys.argv[1:] or ['orion', 'eagle', 'horsehead']
    async with async_playwright() as p:
        b = await p.chromium.launch(args=['--use-gl=swiftshader', '--enable-unsafe-swiftshader']); pg = await b.new_page(viewport={'width': 480, 'height': 300})
        errs = []; pg.on('pageerror', lambda e: errs.append(str(e)[:300]))
        await pg.goto('http://localhost:8765/index.html'); await pg.wait_for_timeout(1500)
        for key in keys:
            await pg.evaluate(f"openMenu(); selectLP('neb:{key}'); launch()"); await pg.wait_for_function(LAUNCHED, timeout=90000)
            await pg.evaluate("setView('map'); NEB.on = false")
            out = [await pg.evaluate(DIST)]
            await pg.evaluate("setWarp(WARP_LEVELS.indexOf(1e6 * YR))")
            for i in range(8):
                await pg.wait_for_timeout(8000); out.append(await pg.evaluate(DIST))
            print(key, out, flush=True)
        print('errs', errs); await b.close()
asyncio.run(main())
