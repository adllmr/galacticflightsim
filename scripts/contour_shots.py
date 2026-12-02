import asyncio
from playwright.async_api import async_playwright
SH='/tmp/claude-0/-home-claude/029d698d-5ea7-5ab5-b5e2-659606a2edb1/scratchpad/shots/'
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch()
        ctx=await b.new_context(viewport={'width':393,'height':852},device_scale_factor=2,has_touch=True,is_mobile=True)
        pg=await ctx.new_page(); errs=[]; pg.on('pageerror',lambda e: errs.append(str(e)))
        await pg.goto('http://localhost:8765/index.html'); await pg.wait_for_timeout(600)
        for g in ['mw','bar','ell']:
            await pg.evaluate(f"setGalaxy('{g}')"); await pg.wait_for_timeout(300)
            await pg.click('#launchBtn'); await pg.wait_for_timeout(1500)
            await pg.evaluate("setView('map')"); await pg.wait_for_timeout(500)
            await pg.screenshot(path=SH+f'contour_map_{g}.png')
            await pg.evaluate("setView('pilot')"); await pg.wait_for_timeout(800)
            await pg.screenshot(path=SH+f'contour_pilot_{g}.png', clip={'x':0,'y':0,'width':200,'height':300})
            print(g, 'segments', await pg.evaluate('contourN'), 'inset ext kpc', await pg.evaluate('+(insetExtent()*KPC).toFixed(2)'), 'orbit reach kpc', await pg.evaluate('orbitReach().map(v=>+(v*KPC).toFixed(2))'))
            await pg.evaluate("openMenu()"); await pg.wait_for_timeout(300)
        # L3 (centre) start in mw: small orbit, inset should zoom in
        await pg.evaluate("setGalaxy('mw')"); await pg.wait_for_timeout(300)
        await pg.click('.lp[data-lp="L3"]'); await pg.click('#launchBtn'); await pg.wait_for_timeout(300)
        await pg.evaluate("ship.vx+=0.05; pathDirty=true"); await pg.wait_for_timeout(3000)
        print('L3 nudged: inset ext kpc', await pg.evaluate('+(insetExtent()*KPC).toFixed(2)'), await pg.evaluate('orbitReach().map(v=>+(v*KPC).toFixed(2))'))
        await pg.screenshot(path=SH+'contour_pilot_L3.png', clip={'x':0,'y':0,'width':200,'height':300})
        print('errors', errs); await b.close()
asyncio.run(main())
