import asyncio
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(); pg=await b.new_page(viewport={'width':1280,'height':800}); errs=[]; pg.on('pageerror',lambda e: errs.append(str(e)))
        await pg.goto('http://localhost:8765/index.html'); await pg.wait_for_timeout(400); await pg.click('#launchBtn'); await pg.wait_for_timeout(1500)
        for on in [True, False]:
            r=await pg.evaluate(f"""()=>{{ document.getElementById('starsCheckbox').checked={str(on).lower()}; let t=0; for(let i=0;i<60;i++){{ simTime+=0.2; const t0=performance.now(); draw(performance.now()); t+=performance.now()-t0; }} return [t/60, !!sky] }}""")
            print('stars on' if on else 'stars off', 'map draw ms/frame (orbits recomputed each frame):', round(r[0],2), 'sky ready', r[1])
        print('default checked:', await pg.evaluate("document.querySelector('#starsCheckbox').defaultChecked"), errs); await b.close()
asyncio.run(main())
