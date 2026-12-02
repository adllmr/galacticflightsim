import asyncio
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch()
        for vp in [(390, 844), (640, 360)]:
            pg = await b.new_page(viewport={'width': vp[0], 'height': vp[1]}, device_scale_factor=2)
            await pg.goto('http://localhost:8765/index.html'); await pg.wait_for_timeout(400)
            await pg.keyboard.press('6'); await pg.click('#launchBtn'); await pg.wait_for_timeout(400)
            await pg.evaluate("fuel = 0.35 * fuelMax; setThrottle(0.5)"); await pg.wait_for_timeout(400)
            await pg.screenshot(path=f'shots/fuel_{vp[0]}.png', clip={'x': vp[0] - 140, 'y': vp[1] - 330 if vp[1] > 500 else 60, 'width': 140, 'height': 330 if vp[1] > 500 else 300})
            await pg.close()
        await b.close()
asyncio.run(main())
