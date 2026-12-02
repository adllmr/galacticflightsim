import asyncio
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch()
        for name in ['old.html', 'index.html']:
            pg = await b.new_page(viewport={'width': 800, 'height': 600})
            await pg.goto(f'http://localhost:8765/{name}'); await pg.wait_for_timeout(400)
            await pg.keyboard.press('6') ; await pg.click('#launchBtn'); await pg.wait_for_timeout(1000)
            res = []
            for view in ['map', 'pilot']:
                for W in [50, 2500]:
                    r = await pg.evaluate("""async ([view, W]) => { setView(view); setWarp(WARP_LEVELS.indexOf(W)); await new Promise(r => setTimeout(r, 1500));
                        const n0 = performance.now(); let fr = 0; await new Promise(res => { const f = () => { fr++; if (performance.now() - n0 < 3000) requestAnimationFrame(f); else res(); }; requestAnimationFrame(f); });
                        return [view, W, +(fr / 3).toFixed(1)]; }""", [view, W])
                    res.append(r)
            print(name, res)
            await pg.close()
        await b.close()
asyncio.run(main())
