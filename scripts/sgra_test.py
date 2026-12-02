import asyncio
from playwright.async_api import async_playwright
OLDWARP = "window.oldWarp = (W) => { if (!W) return 0; const r = W * 0.004 * 60 * UNIT_S; let best = 1; for (let i = 1; i < WARP_LEVELS.length; i++) if (Math.abs(Math.log(WARP_LEVELS[i] / r)) < Math.abs(Math.log(WARP_LEVELS[best] / r))) best = i; return best; }; window.WARP_BASE_OLD = 0.004;"
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(); pg=await b.new_page(viewport={'width':393,'height':852})
        errs=[]; pg.on('pageerror',lambda e: errs.append(str(e)))
        await pg.add_init_script(OLDWARP); await pg.goto('http://localhost:8765/index.html'); await pg.wait_for_timeout(400)
        print('options:', await pg.evaluate("[...document.querySelectorAll('.lp')].map(b=>b.dataset.lp).join(',')"))
        await pg.keyboard.press('3'); await pg.wait_for_timeout(200)
        print('selected', await pg.evaluate("[startLP, document.getElementById('launchBtn').textContent, document.getElementById('lpHint').textContent.slice(0,60)]"))
        await pg.click('#launchBtn'); await pg.wait_for_timeout(500)
        r=await pg.evaluate("""()=>{ const R=Math.hypot(ship.x,ship.y,ship.z); const vi=[ship.vx-Omega*ship.y, ship.vy+Omega*ship.x, ship.vz];
           return {R_rs: R/MW_RS, R_AU: R/KPC*1000*206265, v_c: Math.hypot(...vi)/C_LIGHT, rs_AU: MW_RS/KPC*1000*206265, scale: timeScale(ship.x,ship.y,ship.z), Dt}}""")
        print('start:', r)
        # run 1 orbit at 50x (idx 6? find): simulate ticks directly
        r=await pg.evaluate("""()=>{ paused=true; setWarp(oldWarp(100)); const P=bhOrbitTime(SGRA_R0*MW_RS); let t=0, n=0, rmin=1e9, rmax=0;
           const t0=performance.now(); while (t < P && n < 200000) { tick(); t += Dt; n++; const R=Math.hypot(ship.x,ship.y,ship.z)/MW_RS; rmin=Math.min(rmin,R); rmax=Math.max(rmax,R); }
           const ms=performance.now()-t0; paused=false; return {warp: WARP_LEVELS[warpIdx], ticks: n, real_s: n/60, rmin_rs: rmin, rmax_rs: rmax, ms_per_tick: ms/n, lost: shipLost} }""")
        print('one orbit:', r)
        # path consistency
        await pg.evaluate("setWarp(oldWarp(1)); pathDirty=true"); await pg.wait_for_timeout(300)
        await pg.wait_for_function("!pathInFlight && !pathDirty && path.count > 0", timeout=60000)   # (v149: waits for it, rather than 2.5 s: the first after the menu's can take longer)
        print('path:', await pg.evaluate("({n:path.n, count:path.count, span_orbits: path.t[(path.head+path.count-1)%path.n]/bhOrbitTime(SGRA_R0*MW_RS), first_ahead: path.t[path.head]-path.elapsed, inflight: pathInFlight})"))
        # plunge: kill velocity -> fall in
        r=await pg.evaluate("""()=>{ paused=true; ship.vx=Omega*ship.y; ship.vy=-Omega*ship.x; ship.vz=0; setWarp(oldWarp(100)); let n=0; while(!shipLost && n<200000){ tick(); n++; } paused=false; return {lost: shipLost, ticks: n, Dt, warp: WARP_LEVELS[warpIdx]} }""")
        print('radial plunge:', r)
        print('errors', errs); await b.close()
asyncio.run(main())
