import asyncio
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(); pg=await b.new_page(viewport={'width':800,'height':600},device_scale_factor=2)
        await pg.goto('http://localhost:8765/index.html'); await pg.wait_for_timeout(400)
        await pg.keyboard.press('3'); await pg.click('#launchBtn'); await pg.wait_for_timeout(1500)
        await pg.evaluate("setSas('centre')"); await pg.wait_for_timeout(6000)
        await pg.add_style_tag(content='.pad,.hud,.warpbar,.topbar{display:none!important}')
        await pg.wait_for_timeout(600)
        await pg.screenshot(path='shots/edge_stars.png', clip={'x':250,'y':150,'width':300,'height':300})
        await pg.evaluate("document.getElementById('fieldCheckbox').checked=false"); await pg.wait_for_timeout(600)
        await pg.screenshot(path='shots/edge_nostars.png', clip={'x':250,'y':150,'width':300,'height':300})
        await b.close()
asyncio.run(main())
