import asyncio
from playwright.async_api import async_playwright
OLDWARP = "window.oldWarp = (W) => { if (!W) return 0; const r = W * 0.004 * 60 * UNIT_S; let best = 1; for (let i = 1; i < WARP_LEVELS.length; i++) if (Math.abs(Math.log(WARP_LEVELS[i] / r)) < Math.abs(Math.log(WARP_LEVELS[best] / r))) best = i; return best; }; window.WARP_BASE_OLD = 0.004;"
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(); pg=await b.new_page(viewport={'width':393,'height':852})
        errs=[]; pg.on('pageerror',lambda e: errs.append(str(e)))
        await pg.add_init_script(OLDWARP); await pg.goto('http://localhost:8765/index.html'); await pg.wait_for_timeout(500)
        await pg.click('#launchBtn'); await pg.wait_for_timeout(1500)
        print('1x:', await pg.evaluate("[Dt, document.getElementById('warpValue').textContent, document.getElementById('warpNote').textContent]"))
        # ship vs projected orbit while coasting at several warps (kpc)
        for w in range(8):
            r=await pg.evaluate(f"""async ()=>{{ setWarp({w}); pathDirty=true; await new Promise(r=>setTimeout(r,1500));
               let worst=0; for(let i=0;i<60;i++){{ await new Promise(r=>requestAnimationFrame(r));
                 if(path.count && !pathInFlight){{ const k=path.head; const d=Math.hypot(path.x[k]-ship.x,path.y[k]-ship.y,path.z[k]-ship.z); worst=Math.max(worst,d); }} }}
               return [Dt, WARP_LEVELS[warpIdx], path.n, +(worst*KPC*1000).toFixed(2)] }}""")
            print('warp', r[1], 'Dt', r[0], 'path pts', r[2], 'ship to next path point max (pc):', r[3])
        await pg.evaluate("setWarp(oldWarp(1))")
        # thrust: speed gain per real second at full throttle, 1x
        r=await pg.evaluate("""async ()=>{ const v0=Math.hypot(ship.vx,ship.vy,ship.vz); setThrottleFromKeys(1); const t0=performance.now();
            await new Promise(r=>setTimeout(r,1000)); setThrottleFromKeys(0); const dt=(performance.now()-t0)/1000;
            return +((Math.hypot(ship.vx,ship.vy,ship.vz)-v0)*KMS/dt).toFixed(2) }""")
        print('full throttle at 1x: km/s per real second', r)
        print('errors', errs); await b.close()
asyncio.run(main())
