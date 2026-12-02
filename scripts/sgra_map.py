import asyncio
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(); pg=await b.new_page(viewport={'width':393,'height':852},device_scale_factor=2)
        errs=[]; pg.on('pageerror',lambda e: errs.append(str(e)))
        await pg.goto('http://localhost:8765/index.html'); await pg.wait_for_timeout(400)
        await pg.keyboard.press('3'); await pg.click('#launchBtn'); await pg.evaluate("setWarp(6)"); await pg.wait_for_timeout(4000)
        await pg.screenshot(path='shots/sgra_pilot_phone.png')
        await pg.evaluate("setView('map')"); await pg.wait_for_timeout(1500)
        await pg.screenshot(path='shots/sgra_map_phone.png')
        print(await pg.evaluate("document.getElementById('readout').textContent"))
        # from the Sun: start and plunge towards centre: check time scaling, no errors
        await pg.evaluate("openMenu()"); await pg.keyboard.press('6'); await pg.click('#launchBtn'); await pg.wait_for_timeout(300)
        r=await pg.evaluate("""()=>{ paused=true; ship.vx=Omega*ship.y; ship.vy=-Omega*ship.x; ship.vz=0; setWarp(8); let n=0, rmin=1e9; const t0=performance.now();
           while(n<20000){ tick(); n++; rmin=Math.min(rmin, Math.hypot(ship.x,ship.y,ship.z)); } paused=false;
           return {ticks:n, ms_per_tick:(performance.now()-t0)/n, rmin_pc: rmin*KPC*1000, lost: shipLost, now_kpc: Math.hypot(ship.x,ship.y,ship.z)*KPC} }""")
        print('radial drop from the Sun at 2500x:', r)
        print('errors', errs[:3]); await b.close()
asyncio.run(main())
