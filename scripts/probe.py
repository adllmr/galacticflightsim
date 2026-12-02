import asyncio
from playwright.async_api import async_playwright
VIEWS=[('L5 -> centre',[0,-180,0],'setAttitude(Math.PI/2)'),('L5 along plane',[0,-180,0],'setAttitude(0)'),('L5 up (pole)',[0,-180,0],"setAttitude(0); turnShip('pitch',Math.PI/2)"),
       ('L5 45deg up',[0,-180,0],"setAttitude(0); turnShip('pitch',Math.PI/4)"),('far above, down at centre',[0,0,1200],"setAttitude(Math.PI/2); turnShip('pitch',-Math.PI/2)"),
       ('outside in plane -> centre',[0,-1400,0],'setAttitude(Math.PI/2)'),('ell L: -> centre',[0,-180,0],'setAttitude(Math.PI/2)')]
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(); pg=await b.new_page(viewport={'width':1280,'height':800})
        await pg.goto('http://localhost:8765/index.html'); await pg.wait_for_timeout(400)
        for name,pos,att in VIEWS:
            if name.startswith('ell'): await pg.evaluate("setGalaxy('ell')")
            await pg.evaluate(f"()=>{{ launch(); paused=true; ship.x={pos[0]}; ship.y={pos[1]}; ship.z={pos[2]}; {att}; orthonormalise(); setView('pilot'); }}")
            await pg.wait_for_timeout(1500)
            r=await pg.evaluate("""()=>{ const w=glow.w,h=glow.h,b=glow.buf; const at=(fx,fy)=>+(b[3*((fy*h|0)*w+(fx*w|0))+1]*GLOW_GAIN).toFixed(2);
               return [at(.5,.5), at(.5,.1), at(.5,.9), at(.1,.5), +glowExposure.toFixed(2)] }""")
            print(f'{name:28s} light x gain: centre {r[0]}, top {r[1]}, bottom {r[2]}, left {r[3]}   (exposure {r[4]})')
        await b.close()
asyncio.run(main())
