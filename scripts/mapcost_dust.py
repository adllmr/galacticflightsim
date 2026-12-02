import asyncio
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(); pg=await b.new_page()
        await pg.goto('http://localhost:8765/index.html'); await pg.wait_for_timeout(400)
        await pg.click('#launchBtn'); await pg.wait_for_timeout(1000)
        r=await pg.evaluate("""()=>{ const M=massInSphere(skyRMax(), a); const out={};
          for (const [n,pos] of [['Sun',[ship.x,ship.y,ship.z]],['above 3 kpc',[ship.x,ship.y,90]],['bulge',[30,0,0]]]) { const t0=performance.now(); skyMap(pos[0],pos[1],pos[2],skyRMax(),a,SKYMAP_W,SKYMAP_H,0,STAR_D0**2,M); out[n]=+(performance.now()-t0).toFixed(0); } return out }""")
        print('skyMap ms:', r); await b.close()
asyncio.run(main())
