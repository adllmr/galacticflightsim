import asyncio, sys
from playwright.async_api import async_playwright
LAUNCHED = "!menuOpen() && !pathInFlight && path.count > 0"
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(); pg = await b.new_page(viewport={'width': 1200, 'height': 800}); errs = []
        await pg.add_init_script('Object.defineProperty(navigator, "hardwareConcurrency", { get: () => 6 })')
        pg.on('pageerror', lambda e: errs.append(str(e)))
        await pg.goto('http://localhost:8765/index.html'); await pg.wait_for_timeout(1500)
        await pg.evaluate("openMenu(); selectLP('sun'); launch()"); await pg.wait_for_function(LAUNCHED, timeout=90000)
        await pg.evaluate("setView('map'); setTarget(SAT_CFG.sun + 1 + starObjs().findIndex(o => o.name === 'Vega'), true); jOpen(true)"); await pg.wait_for_timeout(300)
        await pg.click('[data-jg="orbit"]'); await pg.click('#jPlan')
        await pg.wait_for_function("!J.busy && J.routes.length && J.routes.every(r => r.fine)", timeout=600000)
        print(await pg.evaluate("J.routes.map(r => [r.name, r.tD, r.tA, r.tot !== undefined ? r.tot : r.dv])"))
        await pg.evaluate("J.sel = J.routes.findIndex(r => r.name.startsWith('Cheapest')); jAccept()")
        await pg.wait_for_function("!pathInFlight && !pathDirty && path.nodes && path.nodes.length >= 1", timeout=300000)
        await pg.evaluate("jOpen(false)"); await pg.wait_for_timeout(1500)
        print(await pg.evaluate("({kN: pathNodeK(), n: pathN(), count: path.count, old: path.old ? path.old.x.length : 0, view: viewMode})"))
        await pg.screenshot(path='/tmp/g_map.png')
        await pg.evaluate("window._tb = targetBody; targetBody = -1"); await pg.wait_for_timeout(500); await pg.screenshot(path='/tmp/g_map2.png')
        await pg.evaluate("targetBody = window._tb; setView('pilot')"); await pg.wait_for_timeout(3000)
        await pg.screenshot(path='/tmp/g_pilot.png')
        print(errs[:3]); await b.close()
asyncio.run(main())
