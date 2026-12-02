import asyncio
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(); pg=await b.new_page(); await pg.goto('http://localhost:8765/index.html'); await pg.wait_for_timeout(500)
        print(await pg.evaluate("""()=>[2,4,6,8.2,12].map(Rk=>{ const R=Rk/KPC; let qt=0, fr=0; for(let m=0;m<180;m++){ const ph=m*Math.PI/180; grav(R*Math.cos(ph),R*Math.sin(ph),a);
            const FR=-(gX*Math.cos(ph)+gY*Math.sin(ph)), FT=(-gX*Math.sin(ph)+gY*Math.cos(ph)); qt=Math.max(qt,Math.abs(FT)); fr+=FR/180; } return [Rk, +(qt/fr).toFixed(3)] })"""))
        await b.close()
asyncio.run(main())
