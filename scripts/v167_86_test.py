"""v167.86: the manoeuvre planner's Auto-warp tickbox: unticked, Execute never raises the warp between burns (it still brings it down
for the burn); ticked, it warps up as before. And Kill rotation under Execute all's journeys is in v167_65_test."""
import asyncio, sys
from playwright.async_api import async_playwright
LAUNCHED = "!menuOpen() && !pathInFlight && path.count > 0"
res = []
def check(name, ok, info=''): res.append(bool(ok)); print(('PASS ' if ok else 'FAIL ') + name, info, flush=True)
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(); pg = await b.new_page(viewport={'width': 1100, 'height': 700}); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)[:200]))
        await pg.goto('http://localhost:8765/index.html'); await pg.wait_for_timeout(2000)
        await pg.evaluate("openMenu(); selectLP('pld:2'); launch()"); await pg.wait_for_function(LAUNCHED, timeout=120000); await pg.wait_for_timeout(1500)
        await pg.click('#nodeBtn'); await pg.wait_for_timeout(300)
        check('the Auto-warp tickbox, ticked by default', await pg.evaluate("$('nodeAutoWarp') && $('nodeAutoWarp').checked && !!$('nodeAutoWarp').offsetParent"))
        await pg.select_option('#nodeUnit', 'h'); await pg.fill('#nodeTime', '0.3'); await pg.fill('#nodeV0', '0.1'); await pg.evaluate("document.activeElement.blur()"); await pg.wait_for_timeout(1500)
        await pg.click('#nodeAutoWarp'); await pg.evaluate("resumeClock(); setWarp(WARP_ONE + 2)"); w0 = await pg.evaluate("warpIdx")
        await pg.click('#nodeExec'); mx = w0; sasM = set()
        for _ in range(80):
            await pg.wait_for_timeout(500); st = await pg.evaluate("[warpIdx, node ? node.exec : null, tToYr(node ? node.t - flightTime : 0) * 8766]")
            mx = max(mx, st[0])
            if st[1] not in ('warp', None): break
        check('Auto-warp off: the warp never raised (the pilot\'s level kept until the burn), the burn reached', mx <= w0 and st[1] not in ('warp', None), [w0, mx, st])
        await pg.evaluate("nodeExecute(false)"); await pg.fill('#nodeTime', '3'); await pg.evaluate("document.activeElement.blur()"); await pg.wait_for_timeout(1500)
        await pg.click('#nodeAutoWarp'); await pg.evaluate("setWarp(WARP_ONE)"); await pg.click('#nodeExec'); mx = 0
        for _ in range(20):
            await pg.wait_for_timeout(500); mx = max(mx, await pg.evaluate("warpIdx"))
        w1 = await pg.evaluate("WARP_ONE")
        check('Auto-warp on: Execute warps up as before (two levels or more from 1 s/s)', mx >= w1 + 2, [w1, mx])
        check('no page errors', not errs, errs[:3])
        await b.close()
    print(f'{sum(res)}/{len(res)} passed'); return all(res)
sys.exit(0 if asyncio.run(main()) else 1)
