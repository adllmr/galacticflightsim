import asyncio
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(); pg=await b.new_page(viewport={'width':393,'height':852}, device_scale_factor=2); errs=[]; pg.on('pageerror',lambda e: errs.append(str(e)))
        await pg.goto('http://localhost:8765/index.html'); await pg.wait_for_timeout(300)
        await pg.click('#launchBtn'); await pg.click('#viewBtn'); await pg.wait_for_timeout(1800)
        r={}
        r['start']=await pg.evaluate("[rotatingFrame, frameCheckbox.checked, document.getElementById('frameBtn').textContent, document.getElementById('readout').textContent.split('\\n')[0]]")
        await pg.screenshot(path='shots/frame_rot.png')
        await pg.click('#frameBtn'); await pg.wait_for_timeout(1500)
        r['after tap']=await pg.evaluate("[rotatingFrame, frameCheckbox.checked, document.getElementById('frameBtn').textContent, document.getElementById('readout').textContent.split('\\n')[0]]")
        r['expected inertial speed Omega*R_CR (km/s)']=await pg.evaluate("(Omega*Math.hypot(ship.x,ship.y)*KMS).toFixed(1)")
        r['prograde direction (inertial), unit vector']=await pg.evaluate("(()=>{const [vx,vy]=frameVelocity(); const n=Math.hypot(vx,vy); return [+(vx/n).toFixed(3), +(vy/n).toFixed(3), 'ship at', +ship.x.toFixed(0), +ship.y.toFixed(0)]})()")
        r['minimap rotates with theta']=await pg.evaluate("async()=>{const t0=theta; await new Promise(r=>setTimeout(r,500)); return [+(t0).toFixed(3), +theta.toFixed(3)]}")
        await pg.screenshot(path='shots/frame_inertial.png')
        await pg.keyboard.press('f'); r['F key back to rotating']=await pg.evaluate("[rotatingFrame, theta]")
        await pg.click('#menuBtn'); await pg.evaluate("setGalaxy('ell')"); await pg.click('#launchBtn'); await pg.wait_for_timeout(300)
        r['elliptical: frame button hidden']=await pg.evaluate("getComputedStyle(document.getElementById('frameBtn')).display")
        for k,v in r.items(): print(f'{k}: {v}')
        print('errors:', errs); await b.close()
asyncio.run(main())
