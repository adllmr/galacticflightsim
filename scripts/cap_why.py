import asyncio
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(); pg = await b.new_page(viewport={'width': 800, 'height': 600})
        await pg.goto('http://localhost:8765/index.html'); await pg.wait_for_timeout(400)
        await pg.keyboard.press('6'); await pg.click('#launchBtn'); await pg.wait_for_timeout(800)
        await pg.evaluate("ship.x = 0; ship.y = 30 / KPC; ship.z = 0; ship.vx = 0.5 + Omega * ship.y; ship.vy = -Omega * ship.x; ship.vz = 0.3; shipJumps++;")
        for i in range(6):
            r = await pg.evaluate("""() => { setWarp(WARP_LEVELS.length-1); const E = satNow, C = E.cfg, t = flightTime, th = C.Om*t, c=Math.cos(th), s=Math.sin(th);
              const xi = c*ship.x - s*ship.y, yi = s*ship.x + c*ship.y; const out=[];
              const K = satCandidates(E, xi, yi, ship.z, t);
              for (let i=0;i<K.n;i++){const k=K.list[i]; if(!satNear(E,k,xi,yi,ship.z,t)) continue; const q=satAt(E,k,t,satTmpP);
                out.push([C.names ? C.names[k] : k, (Math.hypot(xi-q[0],yi-q[1],ship.z-q[2])*KPC).toFixed(1), (C.a[k]*KPC).toFixed(2), (C.mb[k]*MW_MU).toExponential(2)]);}
              return [WARP_NAMES[warpEff], (Math.hypot(ship.x,ship.y,ship.z)*KPC).toFixed(1), satStepLimit(E, ship.x, ship.y, ship.z, t), out]; }""")
            print(r); await pg.wait_for_timeout(1500)
        await b.close()
asyncio.run(main())
