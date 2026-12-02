"""v164.1: the 10 days/s warp; the clock panel's arrows during Execute keep its automatic warp (from 1 AU round the Sun, Balanced to an
orbit round Cygnus X-1: the departure ~158 days on; before, an arrow click ran past it at 1 yr/s and the burn was never made); a burn
whose time has passed while executing is made at once."""
import asyncio, sys
from playwright.async_api import async_playwright
LAUNCHED = "!menuOpen() && !pathInFlight && path.count > 0"
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(); pg = await b.new_page(viewport={'width': 1200, 'height': 800}); errs = []
        await pg.add_init_script('Object.defineProperty(navigator, "hardwareConcurrency", { get: () => 6 })')
        pg.on('pageerror', lambda e: errs.append(str(e)))
        res = []
        def check(name, ok, info=''): res.append(bool(ok)); print(('PASS ' if ok else 'FAIL ') + name, info, flush=True)
        await pg.goto('http://localhost:8765/index.html'); await pg.wait_for_timeout(1500)
        r = await pg.evaluate("[WARP_NAMES[WARP_LEVELS.indexOf(10 * 86400)], WARP_LEVELS.indexOf(86400), WARP_LEVELS.indexOf(YR)]")
        check('a 10 days/s level between 1 day/s and 1 yr/s', r == ['10 days/s', 4, 6], r)
        async def setup():
            await pg.evaluate("openMenu(); selectLP('sunorb'); launch()"); await pg.wait_for_function(LAUNCHED, timeout=90000)
            await pg.evaluate("setView('map'); setTarget(SAT_CFG.sun + 1 + starObjs().findIndex(o => o.name === 'Cygnus X-1'), true); jOpen(true)"); await pg.wait_for_timeout(300)
            await pg.click('[data-jg="orbit"]'); await pg.click('#jPlan')
            await pg.wait_for_function("J.pruned && J.routes.some(r => r.name === 'Balanced' && r.ok)", timeout=300000, polling=250)
            dep = await pg.evaluate("(() => { jCancel(); J.sel = J.routes.findIndex(r => r.name === 'Balanced'); const r = J.routes[J.sel]; jEl.corr.checked = false; jAccept(); return tToYr(r.tD - flightTime) * 365.25; })()")
            await pg.wait_for_function("!pathInFlight && !pathDirty && path.nodes && path.nodes.length >= 1", timeout=300000)
            await pg.evaluate("jOpen(false); nodeOpen(false); nodeExecute(true)")
            return dep
        async def follow():
            lv = set()
            for i in range(150):
                await pg.wait_for_timeout(500); q = await pg.evaluate("[nodeAll().length, WARP_NAMES[warpEff], node && node.jArr]"); lv.add(q[1])
                if q[0] == 1 and q[2]: break
            return lv, await pg.evaluate("[nodeAll().length, !!(node && node.jArr), tToYr(flightTime) * 365.25, nodeLastLeft]")
        dep = await setup(); lv, r = await follow()
        check(f'Execute (no hands): the departure burn in {dep:.0f} days made on target, the warp up to 10 days/s on the way', r[0] == 1 and r[1] and r[3] < 0.01 and '10 days/s' in lv, [r, sorted(lv)])
        # again, the clock panel's up arrow clicked five times on the way, as the user did
        dep = await setup(); await pg.wait_for_timeout(300); await pg.click('#warpUp')
        r = await pg.evaluate("[!!(node && node.warpTo), node && node.exec, WARP_NAMES[warpIdx]]")
        check('during Execute the clock panel\'s up arrow keeps the automatic warp (as the . key)', r[0] and r[1] == 'warp', r)
        for i in range(4): await pg.click('#warpUp'); await pg.wait_for_timeout(150)
        lv, r = await follow()
        check(f'with the arrow clicked up to 1 yr/s and beyond: the departure burn still made on target, not passed (v164: run past at 1 yr/s, never made)', r[0] == 1 and r[1] and r[3] < 0.01 and abs(r[2] - dep) < 2, [dep, r, sorted(lv)])
        # a burn whose start has passed while executing (its warp stopped by hand): made at once, not waited for
        await pg.evaluate("node.t = flightTime + 5 / (MYR * 1e6 * 365.25 * 86400); nodeExecute(true); node.warpTo = false; node.t = flightTime - 1 / (MYR * 1e6 * 365.25 * 86400)")
        await pg.wait_for_timeout(1500)
        r = await pg.evaluate("[node && node.exec, $('nodeToast').textContent]")
        check('executing, its burn\'s time passed: made at once (not waited for)', r[0] in ('align', 'up', 'burn', 'down') or r[0] is None, r)
        check('no page errors', not errs, errs[:3])
        print(f'{sum(res)} of {len(res)} checks passed'); await b.close()
        sys.exit(0 if all(res) else 1)
asyncio.run(main())
