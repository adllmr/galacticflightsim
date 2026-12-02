import asyncio
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(); pg=await b.new_page(); await pg.goto('http://localhost:8765/index.html'); await pg.wait_for_timeout(500)
        for ak in [1, 3, 4, 5]:
            r=await pg.evaluate(f"""()=>{{ a={ak}/KPC; patternKms=35; applyBar(); selectLP('sun'); const s=shipState(); let rmin=1e9,rmax=0; const tr=[];
               for(let i=0;i<3000;i++){{ integrate(s,10); const R=Math.hypot(s.x,s.y)*KPC; rmin=Math.min(rmin,R); rmax=Math.max(rmax,R); if(i%300===0) tr.push(+R.toFixed(2)); }}
               return [+(R_CR*KPC).toFixed(2), +rmin.toFixed(2), +rmax.toFixed(2), tr.join(' ')] }}""")
            print('a =',ak,'kpc: R_CR, Rmin, Rmax over 400 Myr:', r)
        await b.close()
asyncio.run(main())
