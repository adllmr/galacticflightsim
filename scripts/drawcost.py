import asyncio,sys
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch()
        for f in sys.argv[1:]:
            pg=await b.new_page(viewport={'width':393,'height':852},device_scale_factor=2)
            await pg.goto('http://localhost:8765/'+f); await pg.wait_for_timeout(500)
            await pg.click('#launchBtn'); await pg.wait_for_timeout(800); await pg.evaluate("setView('map')"); await pg.wait_for_timeout(500)
            r=await pg.evaluate("""()=>{ const res={}; for (const on of [true,false,true,false]) { contourCheckbox.checked=on; draw(performance.now()); const t0=performance.now(); for(let i=0;i<60;i++) draw(performance.now()); res[on]=+((performance.now()-t0)/60).toFixed(2);} contourCheckbox.checked=true; return res }""")
            print(f, 'ms per map draw (contours on / off):', r); await pg.close()
        await b.close()
asyncio.run(main())
