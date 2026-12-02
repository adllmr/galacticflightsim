import asyncio
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(); pg = await b.new_page(); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
        await pg.goto('http://localhost:8765/index.html'); await pg.wait_for_timeout(400)
        for g in ['bar', 'ell', 'mw']:
            await pg.click(f'.galaxy-pick [data-galaxy={g}]'); await pg.wait_for_timeout(300); await pg.click('#launchBtn'); await pg.wait_for_timeout(1200)
            print(g, await pg.evaluate("[!!SAT_CFG, !!satNow, path.count, WARP_NAMES[warpEff]]"))
            await pg.click('#menuBtn'); await pg.wait_for_timeout(300)
        # toggle off in MW mid-flight
        await pg.click('#launchBtn'); await pg.wait_for_timeout(500)
        await pg.evaluate("document.getElementById('satCheckbox').checked = false"); await pg.wait_for_timeout(800)
        print('toggled off', await pg.evaluate("[!!SAT_CFG, !!satNow, path.count]"))
        await pg.evaluate("document.getElementById('satCheckbox').checked = true"); await pg.wait_for_timeout(800)
        print('toggled on', await pg.evaluate("[!!SAT_CFG, !!satNow, path.count]"))
        print('errors', errs); await b.close()
asyncio.run(main())
