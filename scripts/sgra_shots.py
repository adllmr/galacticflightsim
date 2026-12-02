import asyncio
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(); pg=await b.new_page(viewport={'width':800,'height':600},device_scale_factor=2)
        errs=[]; pg.on('pageerror',lambda e: errs.append(str(e)))
        await pg.goto('http://localhost:8765/index.html'); await pg.wait_for_timeout(400)
        await pg.keyboard.press('3'); await pg.click('#launchBtn'); await pg.wait_for_timeout(5000)
        await pg.screenshot(path='shots/sgra_30rs.png')
        print(await pg.evaluate("document.getElementById('readout').textContent"))
        await pg.evaluate("(()=>{ const k=0.4/1; ship.x*=0; })()")
        # further out: 300 r_s and 3000 r_s, looking at the hole
        for name,R in [('300rs',300),('3000rs',3000)]:
            await pg.evaluate(f"(()=>{{ const R={R}*MW_RS; ship.x=0; ship.y=-R; ship.z=0; const v=Math.sqrt(MW.Mbh/R); ship.vx=v+Omega*ship.y; ship.vy=-Omega*0; shipJumps++; pathDirty=true; setSas('centre'); }})()")
            await pg.wait_for_timeout(5000); await pg.screenshot(path=f'shots/sgra_{name}.png')
        # zoomed (pinch-equivalent) at 0.01 pc
        await pg.evaluate("(()=>{ const R=0.01*PC; ship.x=0; ship.y=-R; ship.z=0; ship.vx=Math.sqrt(MW.Mbh/R); ship.vy=0; shipJumps++; pathDirty=true; setSas('centre'); pilotZoom=8; })()")
        await pg.wait_for_timeout(5000); await pg.screenshot(path='shots/sgra_0.01pc_zoom.png')
        r=await pg.evaluate("""()=>{ paused=true; const t0=performance.now(); for(let i=0;i<20;i++) draw(performance.now()); paused=false; return (performance.now()-t0)/20 }""")
        print('pilot frame ms near the hole', r)
        print('errors', errs[:3]); await b.close()
asyncio.run(main())
