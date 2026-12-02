import asyncio, math
from playwright.async_api import async_playwright
OLDWARP = "window.oldWarp = (W) => { if (!W) return 0; const r = W * 0.004 * 60 * UNIT_S; let best = 1; for (let i = 1; i < WARP_LEVELS.length; i++) if (Math.abs(Math.log(WARP_LEVELS[i] / r)) < Math.abs(Math.log(WARP_LEVELS[best] / r))) best = i; return best; }; window.WARP_BASE_OLD = 0.004;"
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(); pg=await b.new_page(viewport={'width':390,'height':844}, device_scale_factor=2); errs=[]; pg.on('pageerror',lambda e: errs.append(str(e)))
        await pg.add_init_script(OLDWARP); await pg.goto('http://localhost:8765/index.html'); await pg.wait_for_timeout(500)
        r={}
        r['options']=await pg.evaluate("START_OPTIONS.bar.map(o=>o.key).join(',')")
        await pg.click('.lp[data-lp=sun]'); await pg.wait_for_timeout(200)
        r['launch label, hint']=await pg.evaluate("[document.getElementById('launchBtn').textContent, document.getElementById('lpHint').textContent.slice(0,60)]")
        r['position: R kpc, angle from bar (deg), z pc']=await pg.evaluate("[+(Math.hypot(ship.x,ship.y)*KPC).toFixed(2), +(Math.atan2(ship.y,ship.x)*180/Math.PI).toFixed(1), +(ship.z*KPC*1000).toFixed(1)]")
        r['inertial velocity: v_phi, v_R (out), v_z (km/s); local v_c']=await pg.evaluate("""()=>{ const R=Math.hypot(ship.x,ship.y), ex=ship.x/R, ey=ship.y/R; const vx=ship.vx-Omega*ship.y, vy=ship.vy+Omega*ship.x;
            grav(ship.x,ship.y,a,ship.z); const vc=Math.sqrt(-(gX*ex+gY*ey)*R)*KMS;
            return [+((vx*-ey+vy*ex)*KMS).toFixed(2), +((vx*ex+vy*ey)*KMS).toFixed(2), +(ship.vz*KMS).toFixed(2), +vc.toFixed(1)] }""")
        r['nose along inertial direction of travel (deg off)']=await pg.evaluate("(()=>{ const vx=ship.vx-Omega*ship.y, vy=ship.vy+Omega*ship.x; return +(Math.acos((ship.fx*vx+ship.fy*vy)/Math.hypot(vx,vy))*180/Math.PI).toFixed(3) })()")
        await pg.screenshot(path='shots/sun_menu.png')
        await pg.keyboard.press('6'); r['key 6 -> ']=await pg.evaluate('startLP')
        await pg.click('#launchBtn'); await pg.wait_for_timeout(300)
        r['launched: view, readout']=await pg.evaluate("[viewMode, document.getElementById('readout').textContent.replace(/\\n/g,' | ')]")
        await pg.evaluate("toggleFrame()"); await pg.wait_for_timeout(200)
        r['inertial readout']=await pg.evaluate("document.getElementById('readout').textContent.replace(/\\n/g,' | ')")
        # sun orbit over one Galactic year: radius range
        r['orbit over 230 Myr: R min/max kpc, |z| max pc']=await pg.evaluate("""()=>{ paused=true; setWarp(oldWarp(1)); Dt=DtUser; let rmin=1e9,rmax=0,zmax=0; const n=Math.round(230/MYR/Dt); for(let i=0;i<n;i++){ tick(); const R=Math.hypot(ship.x,ship.y)*KPC; rmin=Math.min(rmin,R); rmax=Math.max(rmax,R); zmax=Math.max(zmax,Math.abs(ship.z)*KPC*1000); } return [+rmin.toFixed(2),+rmax.toFixed(2),+zmax.toFixed(0)] }""")
        await pg.click('#menuBtn'); await pg.evaluate("setGalaxy('ell')"); r['elliptical options']=await pg.evaluate("START_OPTIONS.ell.map(o=>o.key).join(',')")
        for k,v in r.items(): print(f'{k}: {v}')
        print('errors', errs); await b.close()
asyncio.run(main())
