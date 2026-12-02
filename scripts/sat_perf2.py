import asyncio
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch()
        for sat in [False, True]:
            pg = await b.new_page(viewport={'width': 800, 'height': 600})
            await pg.goto('http://localhost:8765/index.html'); await pg.wait_for_timeout(400)
            await pg.keyboard.press('6'); await pg.click('#launchBtn'); await pg.wait_for_timeout(800)
            if not sat: await pg.evaluate("document.getElementById('satCheckbox').checked = false")
            await pg.evaluate("ship.x = 0; ship.y = 30 / KPC; ship.z = 0; ship.vx = 0.5 + Omega * ship.y; ship.vy = -Omega * ship.x; ship.vz = 0.3; shipJumps++;")
            res = []
            for view in ['map', 'pilot']:
                r = await pg.evaluate("""async (view) => { setView(view); setWarp(WARP_LEVELS.length - 1); await new Promise(r => setTimeout(r, 1500));
                    const n0 = performance.now(); let fr = 0; await new Promise(res => { const f = () => { fr++; if (performance.now() - n0 < 3000) requestAnimationFrame(f); else res(); }; requestAnimationFrame(f); });
                    return [view, WARP_NAMES[warpEff], +(fr / 3).toFixed(1)]; }""", view)
                res.append(r)
            print('satellites' if sat else 'none', res); await pg.close()
        await b.close()
asyncio.run(main())
