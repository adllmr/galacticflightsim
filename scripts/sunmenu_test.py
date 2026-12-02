import asyncio
from playwright.async_api import async_playwright
SH='/tmp/claude-0/-home-claude/029d698d-5ea7-5ab5-b5e2-659606a2edb1/scratchpad/shots/'
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(); pg=await b.new_page(viewport={'width':393,'height':852},device_scale_factor=2)
        errs=[]; pg.on('pageerror',lambda e: errs.append(str(e)))
        await pg.goto('http://localhost:8765/index.html'); await pg.wait_for_timeout(600)
        print('mw options:', await pg.evaluate("[...document.querySelectorAll('.lp')].map(b=>b.dataset.lp).join(',')"), await pg.evaluate("markerPoints().map(m=>m.label).join(',')"))
        await pg.screenshot(path=SH+'sunmenu_mw.png', clip={'x':200,'y':0,'width':193,'height':200})
        await pg.evaluate("setGalaxy('bar')"); await pg.wait_for_timeout(300)
        print('bar options:', await pg.evaluate("[...document.querySelectorAll('.lp')].map(b=>b.dataset.lp).join(',')"), await pg.evaluate("[startLP, markerPoints().map(m=>m.label).join(',')]"))
        await pg.keyboard.press('6'); print('key 6 in bar:', await pg.evaluate('startLP'))
        await pg.evaluate("setGalaxy('mw')"); await pg.keyboard.press('6'); print('key 6 in mw:', await pg.evaluate('startLP'))
        await pg.evaluate("setGalaxy('bar')"); print('back to bar from sun:', await pg.evaluate('startLP'))
        await pg.screenshot(path=SH+'sunmenu_bar.png')
        print('errors', errs); await b.close()
asyncio.run(main())
