import asyncio
from playwright.async_api import async_playwright
OLDWARP = "window.oldWarp = (W) => { if (!W) return 0; const r = W * 0.004 * 60 * UNIT_S; let best = 1; for (let i = 1; i < WARP_LEVELS.length; i++) if (Math.abs(Math.log(WARP_LEVELS[i] / r)) < Math.abs(Math.log(WARP_LEVELS[best] / r))) best = i; return best; }; window.WARP_BASE_OLD = 0.004;"
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(); pg=await b.new_page()
        errs=[]; pg.on('pageerror',lambda e: errs.append(str(e)))
        await pg.add_init_script(OLDWARP); await pg.goto('http://localhost:8765/index.html'); await pg.wait_for_timeout(400)
        await pg.click('#launchBtn'); await pg.wait_for_timeout(300)
        r=await pg.evaluate("""()=>{ paused=true;
          // 0.1 pc out, falling nearly radially with a small sideways speed: periapsis ~ tens of r_s
          const R=0.1*PC; ship.x=R; ship.y=0; ship.z=0; const vt=Math.sqrt(2*MW.Mbh*60*MW_RS)/R; ship.vx=0+Omega*0; ship.vy=vt-Omega*R; ship.vz=0;
          shipJumps++; setWarp(oldWarp(1)); let n=0, rmin=1e9, realS=0, nanSeen=false;
          while(n<60*1800 && !shipLost){ tick(); n++; const r=Math.hypot(ship.x,ship.y,ship.z); if(!isFinite(r)) {nanSeen=true;break;} if(r<rmin) rmin=r; if (r < 200*MW_RS) break; }
          const atArrival={ticks:n, real_min:(n/60/60).toFixed(1), r_rs:(Math.hypot(ship.x,ship.y,ship.z)/MW_RS).toFixed(0), clock: fmtRate(Dt*60*MYR*1e6)};
          // now burn retrograde at full throttle until bound and roughly circular, using SAS retro
          setSas('retro'); for(let i=0;i<300;i++) tick();      // turn
          setWarp(WARP_LEVELS.length - 1); const f0 = fuel, tb0 = flightTime;      // burn at full warp (the engine is a real 0.1 g)
          let burn=0; const E=()=>{ const r=Math.hypot(ship.x,ship.y,ship.z), vi=Math.hypot(ship.vx-Omega*ship.y, ship.vy+Omega*ship.x, ship.vz); return 0.5*vi*vi - MW.Mbh/(r-MW_RS); };
          while (E() > -0.3*MW.Mbh/Math.hypot(ship.x,ship.y,ship.z) && burn < 60*3600 && fuel > 0 && !shipLost) { setThrottleFromKeys(1); inp=null; tick(); burn++; }
          setThrottleFromKeys(0);
          return {nanSeen, atArrival, burn_s_at_2500x: (burn/60).toFixed(1), fuel_used_kms: Math.round(f0 - fuel), burn_game_days: +((flightTime - tb0) * UNIT_S / 86400).toFixed(1), bound: E()<0, lost: shipLost, r_rs:(Math.hypot(ship.x,ship.y,ship.z)/MW_RS).toFixed(1)} }""")
        print(r); print('errors', errs[:3]); await b.close()
asyncio.run(main())
