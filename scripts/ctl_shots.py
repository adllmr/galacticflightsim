import asyncio
from playwright.async_api import async_playwright
SH='/tmp/claude-0/-home-claude/029d698d-5ea7-5ab5-b5e2-659606a2edb1/scratchpad/shots/'
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch()
        for name,w,h in [('se1',320,568),('iphone15',393,852),('se1land',568,320)]:
            pg=await b.new_page(viewport={'width':w,'height':h},device_scale_factor=2,has_touch=True,is_mobile=True)
            await pg.goto('http://localhost:8765/index.html'); await pg.wait_for_timeout(400)
            await pg.click('#launchBtn'); await pg.wait_for_timeout(300)
            await pg.evaluate("setSas('anti')"); await pg.wait_for_timeout(6000)
            await pg.screenshot(path=SH+f'ctl_{name}.png'); await pg.close()
        await b.close()
asyncio.run(main())
