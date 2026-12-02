import asyncio, json
from playwright.async_api import async_playwright
OLDWARP = "window.oldWarp = (W) => { if (!W) return 0; const r = W * 0.004 * 60 * UNIT_S; let best = 1; for (let i = 1; i < WARP_LEVELS.length; i++) if (Math.abs(Math.log(WARP_LEVELS[i] / r)) < Math.abs(Math.log(WARP_LEVELS[best] / r))) best = i; return best; }; window.WARP_BASE_OLD = 0.004;"
MON = r"""() => { window._chord = []; const f = () => { if (path.count && orbitCheckbox.checked) { const i = path.head;
    const r = Math.hypot(ship.x, ship.y) || 1, d = Math.hypot(path.x[i] - ship.x, path.y[i] - ship.y);
    if (d / r > 0.2) window._chord.push([+(d / r).toFixed(2), path.count, pathInFlight, pathDirty, +(path.elapsed).toExponential(2), +(path.t[i]).toExponential(2), WARP_LEVELS[warpIdx], +(simTime - traj.t).toExponential(2)]); }
    requestAnimationFrame(f); }; requestAnimationFrame(f); }"""
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(); pg = await b.new_page(viewport={'width': 800, 'height': 600}); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
        await pg.add_init_script(OLDWARP); await pg.goto('http://localhost:8765/index.html'); await pg.wait_for_timeout(400)
        await pg.evaluate(MON); await pg.evaluate("simTime = 6e4")
        await pg.keyboard.press('3'); await pg.click('#launchBtn'); await pg.wait_for_timeout(1000)
        print('after launch', await pg.evaluate("window._chord.slice(0, 5)"), await pg.evaluate("window._chord.length")); await pg.evaluate("window._chord = []")
        for W in [1, 10, 100, 500, 2500, 50]:
            await pg.evaluate(f"setWarp(WARP_LEVELS.indexOf({W}))"); await pg.wait_for_timeout(1500)
            print('warp', W, await pg.evaluate("window._chord.slice(0, 3)"), await pg.evaluate("window._chord.length")); await pg.evaluate("window._chord = []")
        # thrust burst, reset, relaunch
        await pg.evaluate("setWarp(oldWarp(10)); setThrottleFromKeys(1)"); await pg.wait_for_timeout(300); await pg.evaluate("setThrottleFromKeys(0)"); await pg.wait_for_timeout(800)
        print('thrust', await pg.evaluate("window._chord.slice(0, 3)"), await pg.evaluate("window._chord.length")); await pg.evaluate("window._chord = []")
        await pg.evaluate("document.getElementById('resetBtn') ? document.getElementById('resetBtn').click() : resetShip()"); await pg.wait_for_timeout(800)
        print('reset', await pg.evaluate("window._chord.slice(0, 3)"), await pg.evaluate("window._chord.length")); await pg.evaluate("window._chord = []")
        await pg.evaluate("setWarp(oldWarp(2500))"); await pg.wait_for_timeout(1500)
        await pg.click('#menuBtn'); await pg.wait_for_timeout(300); await pg.click('#launchBtn'); await pg.wait_for_timeout(1000)
        print('relaunch', await pg.evaluate("window._chord.slice(0, 3)"), await pg.evaluate("window._chord.length"))
        print('errors', errs); await b.close()
asyncio.run(main())
