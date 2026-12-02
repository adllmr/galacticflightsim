import asyncio, json
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(); pg = await b.new_page(); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
        await pg.goto('http://localhost:8765/index.html'); await pg.wait_for_timeout(400)
        await pg.keyboard.press('3'); await pg.click('#launchBtn'); await pg.wait_for_timeout(1500)
        print(await pg.evaluate("""() => { const i = path.head, j = (path.head + path.count - 1) % path.n;
          return { count: path.count, n: path.n, head: [path.x[i], path.y[i], path.t[i]], tail: [path.x[j], path.y[j], path.t[j]], ship: [ship.x, ship.y], elapsed: path.elapsed, satTail: !!satTail, inflight: pathInFlight, dirty: pathDirty,
                   maxR: (() => { let m = 0; for (let k = 0; k < path.count; k++) { const q = (path.head + k) % path.n; m = Math.max(m, Math.hypot(path.x[q], path.y[q])); } return m / MW_RS; })() }; }"""))
        await pg.evaluate("setWarp(WARP_NAMES.indexOf('1 day/s')); setSas('pro')")
        await pg.evaluate("setThrottleFromKeys(0.05)"); await pg.wait_for_timeout(250); await pg.evaluate("setThrottleFromKeys(0)"); await pg.wait_for_timeout(300)
        print(await pg.evaluate("""() => { const i = path.head; let m = 0; for (let k = 0; k < path.count; k++) { const q = (path.head + k) % path.n; m = Math.max(m, Math.hypot(path.x[q], path.y[q])); }
          return { count: path.count, head_rs: Math.hypot(path.x[i], path.y[i]) / MW_RS, ship_rs: Math.hypot(ship.x, ship.y) / MW_RS, maxR_rs: m / MW_RS, satTail: !!satTail, inflight: pathInFlight, dirty: pathDirty }; }"""))
        print('errors', errs); await b.close()
asyncio.run(main())
