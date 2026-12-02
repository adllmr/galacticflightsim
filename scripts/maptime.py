import asyncio
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(); pg=await b.new_page(viewport={'width':1280,'height':800}); errs=[]; pg.on('pageerror',lambda e: errs.append(str(e)))
        await pg.goto('http://localhost:8765/index.html'); await pg.wait_for_timeout(400)
        for pos in [[0,-180,0],[0,0,1200],[0,-600,600],[0,0,0]]:
            r=await pg.evaluate(f"""()=>{{ const M=massInSphere(skyRMax(),a); const t1=performance.now();
               skyMap({pos[0]},{pos[1]},{pos[2]},skyRMax(),a,SKYMAP_W,SKYMAP_H,0,STAR_D0**2,M); return performance.now()-t1 }}""")
            print('sky map from',pos,f'{r:.0f} ms (laptop, main thread; runs on the background thread in the app)')
        # flying: map refreshes as the ship moves, and nothing errors
        await pg.evaluate("launch(); setView('pilot'); setThrottleFromKeys(1)"); await pg.wait_for_timeout(4000)
        print(await pg.evaluate("[!!skyGlow.map, skyGlow.pos.map(v=>+v.toFixed(0)), [ship.x,ship.y,ship.z].map(v=>+v.toFixed(0)), +glowExposure.toFixed(2)]"), errs)
        await b.close()
asyncio.run(main())
