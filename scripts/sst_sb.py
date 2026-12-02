import asyncio, json
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(); pg = await b.new_page(); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        await pg.goto('http://localhost:8765/index.html'); await pg.wait_for_timeout(500)
        await pg.keyboard.press('6'); await pg.click('#launchBtn'); await pg.wait_for_timeout(1500)
        r = await pg.evaluate("""() => { const so = sstMapObjects(simTime), M = skyGlow.mass, W_ = 288, H_ = 144;
          const m = skyMap(ship.x, ship.y, ship.z, skyRMax(), a, W_, H_, 0, STAR_D0 * STAR_D0, M, so);
          const val = (dx, dy, dz) => { const n = Math.hypot(dx, dy, dz); let u = Math.atan2(dy, dx) / (2 * Math.PI) * W_; if (u < 0) u += W_; const v = (0.5 - Math.asin(dz / n) / Math.PI) * H_; return m[Math.min(H_ - 1, v | 0) * W_ + (u | 0)]; };
          const L = so[0], R = Math.hypot(ship.x, ship.y);
          const gain = GLOW_GAIN_MW, K = GLOW_N * STAR_D0 * STAR_D0 * (W / GLOW_COLS / pilotFocal()) ** 2 * GLOW_W;
          const x = (v) => +(v * K * gain).toFixed(3);
          return { lmc: x(val(L.x - ship.x, L.y - ship.y, L.z - ship.z)), anticentre: x(val(ship.x, ship.y, 0)), centre: x(val(-ship.x, -ship.y, 0)),
                   b30: x(val(ship.x, ship.y, Math.hypot(ship.x, ship.y) * Math.tan(-33 * Math.PI / 180))), pole: x(val(0, 0, 1)) }; }""")
        print(json.dumps(r)); print(errs); await b.close()
asyncio.run(main())
