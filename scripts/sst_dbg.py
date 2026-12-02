import asyncio, json
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(); pg = await b.new_page(); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        await pg.goto('http://localhost:8765/index.html'); await pg.wait_for_timeout(500)
        await pg.keyboard.press('6'); await pg.click('#launchBtn'); await pg.wait_for_timeout(1500)
        r = await pg.evaluate("""() => { const so = sstMapObjects(simTime); const M = skyGlow.mass;
          const m = skyMap(ship.x, ship.y, ship.z, skyRMax(), a, 72, 36, 0, STAR_D0 * STAR_D0, M, so);
          const m0 = skyMap(ship.x, ship.y, ship.z, skyRMax(), a, 72, 36, 0, STAR_D0 * STAR_D0, M, null);
          let best = 0, bi = -1, tot = 0; for (let i = 0; i < m.length; i++) { const d = m[i] - m0[i]; tot += d; if (d > best) { best = d; bi = i; } }
          return { so: so.map(o => ({ x: o.x * KPC, y: o.y * KPC, z: o.z * KPC, m4: o.m4, disc: o.disc })), M, best, bi, at: m0[bi], tot, mwMax: Math.max(...m0) }; }""")
        print(json.dumps(r, indent=1)); print(errs); await b.close()
asyncio.run(main())
