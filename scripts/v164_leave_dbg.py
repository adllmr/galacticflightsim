import asyncio, sys
from playwright.async_api import async_playwright
LAUNCHED = "!menuOpen() && !pathInFlight && path.count > 0"
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(); pg = await b.new_page(viewport={'width': 1440, 'height': 900})
        await pg.add_init_script('Object.defineProperty(navigator, "hardwareConcurrency", { get: () => 6 })')
        await pg.goto(f'http://localhost:{sys.argv[1]}/index.html'); await pg.wait_for_timeout(1500)
        await pg.evaluate("openMenu(); selectLP('sunorb'); launch()"); await pg.wait_for_function(LAUNCHED, timeout=90000)
        await pg.evaluate("setTarget(SAT_DATA.findIndex(o => o.name === 'NGC 6121')); jOpen(true)"); await pg.wait_for_timeout(200)
        await pg.click('[data-jg="flyby"]'); await pg.click('#jPlan'); await pg.wait_for_function("!J.busy && J.routes.some(r => r.ok)", timeout=120000)
        print(await pg.evaluate("J.routes.map(r => [r.name, r.ok, +jTot(r).toFixed(1), tToYr(r.tD - flightTime), tToYr(r.tA - flightTime), r.passQ])"))
        await pg.evaluate("J.sel = J.routes.findIndex(r => r.name.startsWith('Fastest') && r.ok); if (J.sel < 0) J.sel = J.routes.findIndex(r => r.ok); jUI()")
        await pg.click('#jAccept'); await pg.wait_for_timeout(300); await pg.evaluate("jOpen(false); nodeOpen(false); setView('pilot')")
        print(await pg.evaluate("nodeAll().map(n => [tToYr(n.t - flightTime), n.dv.map(v => +v.toFixed(3)), !!n.corr, !!n.jArr])"))
        await pg.evaluate("$('nodeExec').click()")
        for i in range(24):
            await pg.wait_for_timeout(10000)
            r = await pg.evaluate("[nodeAll().length, node ? [tToYr(node.t - flightTime), node.exec, node.armed, !!node.corr, node.armedBy] : null, WARP_NAMES[warpEff], tToYr(flightTime), J.busy, $('nodeToast').textContent]")
            print(i, r, flush=True)
            if r[0] == 0: break
        await b.close()
asyncio.run(main())
