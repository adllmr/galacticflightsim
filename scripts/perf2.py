import asyncio,sys
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch()
        for f in sys.argv[1:]:
            pg=await b.new_page(viewport={'width':393,'height':852},device_scale_factor=2)
            await pg.goto('http://localhost:8765/'+f); await pg.wait_for_timeout(400)
            await pg.click('#launchBtn'); await pg.evaluate("setWarp(WARP_ONE)"); await pg.wait_for_timeout(4000)
            r=await pg.evaluate("""()=>{ paused=true; for(let i=0;i<20;i++) tick(); let t0=performance.now(); for(let i=0;i<300;i++) tick(); const tk=(performance.now()-t0)/300;
              t0=performance.now(); for(let i=0;i<60;i++) { simTime+=0.004; draw(performance.now()); } const dr=(performance.now()-t0)/60;
              const t1=performance.now(); sideImg.key=''; sideImage(300, 0.55, performance.now()+1e6); const si=performance.now()-t1; paused=false; return [+tk.toFixed(2), +dr.toFixed(2), +si.toFixed(1)] }""")
            print(f, 'tick ms, pilot frame ms, side image ms:', r); await pg.close()
        await b.close()
asyncio.run(main())
