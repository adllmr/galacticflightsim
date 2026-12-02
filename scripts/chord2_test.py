import asyncio, json, sys
from playwright.async_api import async_playwright
MON = r"""() => { window._ch = { frames: 0, bad: 0, worst: 0 }; const f = () => { if (path.count && orbitCheckbox.checked && !menuOpen()) { const i = path.head;
    const r = Math.hypot(ship.x, ship.y) || 1, d = Math.hypot(path.x[i] - ship.x, path.y[i] - ship.y) / r; window._ch.frames++;
    if (d > 0.1) window._ch.bad++; window._ch.worst = Math.max(window._ch.worst, d); } requestAnimationFrame(f); }; requestAnimationFrame(f); }"""
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(); errs = []
        for name in sys.argv[1:]:
            pg = await b.new_page(); pg.on('pageerror', lambda e: errs.append(str(e)))
            await pg.goto(f'http://localhost:8765/{name}'); await pg.wait_for_timeout(400)
            await pg.keyboard.press('3'); await pg.click('#launchBtn'); await pg.wait_for_timeout(500)
            await pg.evaluate(MON)
            await pg.evaluate("setWarp(WARP_NAMES.indexOf('1 day/s')); setSas('pro')")
            for k in range(6):                      # short prograde/retrograde taps
                await pg.evaluate("setThrottleFromKeys(0.05)"); await pg.wait_for_timeout(250)
                await pg.evaluate("setThrottleFromKeys(0)"); await pg.wait_for_timeout(500)
            await pg.wait_for_timeout(1000)
            print(name, await pg.evaluate("window._ch"))
            await pg.close()
        print('errors', errs); await b.close()
asyncio.run(main())
