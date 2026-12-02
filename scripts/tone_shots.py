import asyncio
from playwright.async_api import async_playwright
VIEWS=[('l5_centre',[0,-180,0],'setAttitude(Math.PI/2)'),('l5_up45',[0,-180,0],"setAttitude(Math.PI/2); turnShip('pitch',Math.PI/4)"),
       ('l5_pole',[0,-180,0],"setAttitude(0); turnShip('pitch',Math.PI/2)"),('above',[0,0,1200],"setAttitude(Math.PI/2); turnShip('pitch',-Math.PI/2)"),
       ('oblique',[0,-600,600],"setAttitude(Math.PI/2); turnShip('pitch',-0.9)"),('outside_plane',[0,-1400,0],'setAttitude(Math.PI/2)')]
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(); pg=await b.new_page(viewport={'width':1280,'height':800})
        errs=[]; pg.on('pageerror',lambda e: errs.append(str(e)))
        await pg.goto('http://localhost:8765/index.html'); await pg.wait_for_timeout(400)
        for name,pos,att in VIEWS:
            await pg.evaluate(f"()=>{{ launch(); paused=true; ship.x={pos[0]}; ship.y={pos[1]}; ship.z={pos[2]}; {att}; orthonormalise(); setView('pilot'); }}")
            await pg.wait_for_timeout(1500)
            await pg.screenshot(path=f'shots/tone_{name}.png')
        print('errors', errs); await b.close()
asyncio.run(main())
