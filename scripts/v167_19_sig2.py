import asyncio
from playwright.async_api import async_playwright
LAUNCHED = "!menuOpen() && !pathInFlight && path.count > 0"
J = """(() => { const C = SAT_CFG, kb = SAT_DATA.findIndex(o => o.neb === 'horsehead'), ks = C.sun + 1 + STAR_DATA.findIndex(r => r[0] === 'σ Ori'), a = new Float64Array(6), b = new Float64Array(6);
  satAtRot(satNow, kb, flightTime, a); starPosRot(ks, flightTime, b); const c = new Float64Array(6); bodyAtRotNow(ks, c);
  return [+(flightTime * MYR).toFixed(2), +(Math.hypot(a[0] - b[0], a[1] - b[1], a[2] - b[2]) / PC).toFixed(3), +(Math.hypot(a[0] - c[0], a[1] - c[1], a[2] - c[2]) / PC).toFixed(3)]; })()"""
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=['--use-gl=swiftshader', '--enable-unsafe-swiftshader']); pg = await b.new_page(viewport={'width': 480, 'height': 300})
        await pg.goto('http://localhost:8765/index.html'); await pg.wait_for_timeout(1500)
        await pg.evaluate("openMenu(); selectLP('neb:horsehead'); launch()"); await pg.wait_for_function(LAUNCHED, timeout=90000)
        await pg.evaluate("setView('map'); NEB.on = false; setWarp(WARP_LEVELS.indexOf(1e6 * YR))")
        for i in range(6):
            print(await pg.evaluate(J), flush=True); await pg.wait_for_timeout(6000)
        await b.close()
asyncio.run(main())
