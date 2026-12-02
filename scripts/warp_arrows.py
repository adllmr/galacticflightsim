import asyncio
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(); pg=await b.new_page(viewport={'width':390,'height':844}, device_scale_factor=3)
        errs=[]; pg.on('pageerror',lambda e: errs.append(str(e)))
        await pg.goto('http://localhost:8765/index.html'); await pg.wait_for_timeout(400); await pg.click('#launchBtn')
        for i in range(7):
            await pg.evaluate(f"setWarp({i})"); await pg.wait_for_timeout(50)
            print(await pg.evaluate("[document.getElementById('warpValue').textContent, [...document.querySelectorAll('#warpArrows i')].map(e=>e.textContent+(e.className?'('+e.className+')':'')).join(' ')]"))
            await pg.locator('.warp').screenshot(path=f'shots/warp_{i}.png')
        print(errs); await b.close()
asyncio.run(main())
