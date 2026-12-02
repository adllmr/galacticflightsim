import asyncio
from playwright.async_api import async_playwright
OLDWARP = "window.oldWarp = (W) => { if (!W) return 0; const r = W * 0.004 * 60 * UNIT_S; let best = 1; for (let i = 1; i < WARP_LEVELS.length; i++) if (Math.abs(Math.log(WARP_LEVELS[i] / r)) < Math.abs(Math.log(WARP_LEVELS[best] / r))) best = i; return best; }; window.WARP_BASE_OLD = 0.004;"
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(); errs = []
        for vp, name in [({'width': 390, 'height': 844}, 'portrait'), ({'width': 844, 'height': 390}, 'landscape')]:
            pg = await b.new_page(viewport=vp, device_scale_factor=2); pg.on('pageerror', lambda e: errs.append(str(e)))
            await pg.add_init_script(OLDWARP); await pg.goto('http://localhost:8765/index.html'); await pg.wait_for_timeout(400)
            await pg.keyboard.press('3'); await pg.click('#launchBtn'); await pg.wait_for_timeout(600)
            r0 = await pg.evaluate("document.getElementById('readout').textContent")
            await pg.evaluate("setWarp(oldWarp(100))"); await pg.wait_for_timeout(2000)
            r1 = await pg.evaluate("document.getElementById('readout').textContent")
            await pg.screenshot(path=f'shots/timer_{name}.png')
            if name == 'portrait':
                # 1x at the Sun: 1 s real = 0.004*60 units; check the timer counts that
                await pg.click('#menuBtn'); await pg.wait_for_timeout(300)
                await pg.evaluate("document.querySelector('.lp[data-lp=sun]').click()"); await pg.click('#launchBtn'); await pg.wait_for_timeout(500)
                r2 = await pg.evaluate("document.getElementById('readout').textContent")
                await pg.evaluate("setWarp(oldWarp(2500)); paused = true")
                await pg.evaluate("for (let i = 0; i < 6000; i++) tick(); readoutTime = 0; updateReadout(performance.now() + 1e6)")
                r3 = await pg.evaluate("[document.getElementById('readout').textContent, flightTime * MYR]")
                await pg.evaluate("resetShip(); readoutTime = 0; updateReadout(performance.now() + 2e6)")
                r4 = await pg.evaluate("document.getElementById('readout').textContent")
                for r in (r0, r1, r2, r3, r4): print(repr(r))
            await pg.close()
        print('errors', errs); await b.close()
asyncio.run(main())
