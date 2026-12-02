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
            res = []
            for view in ['map', 'pilot']:
                for lv in ['10 Myr/s', '100 Myr/s']:
                    r = await pg.evaluate("""async ([view, lv]) => { setView(view); setWarp(WARP_NAMES.indexOf(lv)); await new Promise(r => setTimeout(r, 1500));
                        const n0 = performance.now(); let fr = 0; await new Promise(res => { const f = () => { fr++; if (performance.now() - n0 < 3000) requestAnimationFrame(f); else res(); }; requestAnimationFrame(f); });
                        return [view, lv, +(fr / 3).toFixed(1)]; }""", [view, lv])
                    res.append(r)
            print('satellites' if sat else 'none', res); await pg.close()
        await b.close()
asyncio.run(main())
