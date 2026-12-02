import asyncio
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(); pg = await b.new_page(viewport={'width': 1200, 'height': 800}); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
        await pg.goto('http://localhost:8765/index.html'); await pg.wait_for_timeout(400)
        await pg.keyboard.press('6'); await pg.click('#launchBtn'); await pg.wait_for_timeout(800)
        await pg.evaluate("setView('map')"); await pg.wait_for_timeout(300)
        for z, name in [(0.06, 'wide'), (0.35, 'mid'), (1, 'galaxy')]:
            await pg.evaluate(f"userZoom = {z}; scale = fitScale * userZoom"); await pg.wait_for_timeout(500)
            await pg.screenshot(path=f'shots/sat_map_{name}.png')
        print('errors', errs); await b.close()
asyncio.run(main())
