import asyncio
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(); pg=await b.new_page(viewport={'width':800,'height':500},device_scale_factor=2)
        await pg.goto('http://localhost:8765/index.html'); await pg.wait_for_timeout(400)
        await pg.click('#launchBtn'); await pg.wait_for_timeout(500)
        await pg.add_style_tag(content='.pad,.hud,.warpbar{display:none!important}')
        async def shot(name, setup, wait):
            await pg.evaluate(setup); await pg.wait_for_timeout(wait); await pg.screenshot(path=f'shots/dust2_{name}.png')
        await shot('sun_centre', "setSas('centre')", 7000)
        await shot('sun_l90', "(()=>{ setSas('off'); setAttitude(Math.atan2(ship.x,-ship.y)); })()", 3000)
        await shot('above5', "(()=>{ ship.x=0; ship.y=-30; ship.z=-150; ship.vx=ship.vy=ship.vz=0; shipJumps++; pathDirty=true; setSas('centre'); })()", 9000)
        await shot('lowangle', "(()=>{ ship.x=0; ship.y=-400; ship.z=-80; ship.vx=ship.vy=ship.vz=0; shipJumps++; pathDirty=true; setSas('centre'); })()", 9000)
        await b.close()
asyncio.run(main())
