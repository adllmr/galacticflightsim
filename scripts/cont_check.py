import asyncio
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(); pg=await b.new_page(viewport={'width':393,'height':852},device_scale_factor=2)
        errs=[]; pg.on('pageerror',lambda e: errs.append(str(e)))
        await pg.goto('http://localhost:8765/index.html'); await pg.wait_for_timeout(400)
        await pg.click('#launchBtn'); await pg.wait_for_timeout(3000)
        await pg.screenshot(path='shots/cont_sun.png', clip={'x':0,'y':0,'width':200,'height':200})
        await pg.evaluate("setView('map')"); await pg.wait_for_timeout(800); await pg.screenshot(path='shots/cont_sun_map.png')
        await pg.evaluate("openMenu()"); await pg.keyboard.press('3'); await pg.click('#launchBtn'); await pg.wait_for_timeout(6000)
        await pg.screenshot(path='shots/cont_sgra.png', clip={'x':0,'y':0,'width':200,'height':200})
        await pg.evaluate("setView('map')"); await pg.wait_for_timeout(800); await pg.screenshot(path='shots/cont_sgra_map.png')
        print('errors', errs); await b.close()
asyncio.run(main())
