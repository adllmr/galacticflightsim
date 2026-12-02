import asyncio, sys
from playwright.async_api import async_playwright
tag=sys.argv[1] if len(sys.argv)>1 else 'now'
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(); pg=await b.new_page(viewport={'width':1280,'height':800})
        await pg.goto('http://localhost:8765/index.html'); await pg.wait_for_timeout(400)
        for name,z,pitch in [('above1200',1200,-1.5707963),('above700',700,-1.5707963),('oblique',600,-0.9)]:
            await pg.evaluate(f"""()=>{{ launch(); paused=true; ship.x=0; ship.y=-{z if name=='oblique' else 0}; ship.z={z}; setAttitude(Math.PI/2); turnShip('pitch',{pitch}); orthonormalise(); setView('pilot'); }}""")
            await pg.wait_for_timeout(1800)
            await pg.screenshot(path=f'shots/glow_{name}_{tag}.png')
        await b.close()
asyncio.run(main())
