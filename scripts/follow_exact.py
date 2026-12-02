import asyncio, json
from playwright.async_api import async_playwright
OLDWARP = "window.oldWarp = (W) => { if (!W) return 0; const r = W * 0.004 * 60 * UNIT_S; let best = 1; for (let i = 1; i < WARP_LEVELS.length; i++) if (Math.abs(Math.log(WARP_LEVELS[i] / r)) < Math.abs(Math.log(WARP_LEVELS[best] / r))) best = i; return best; }; window.WARP_BASE_OLD = 0.004;"
JS = r"""async () => {
  const phi0 = phiMW(0, 0, a, 0, false), P = phiMW(ship.x, ship.y, a, 0, true), v = Math.sqrt(2 * (phi0 + 1.0 - P));
  ship.vx = v + Omega * ship.y; ship.vy = -Omega * ship.x; ship.vz = 0; setWarp(oldWarp(100)); pathDirty = true;
  await new Promise(r => setTimeout(r, 1500));
  paused = true; await new Promise(r => setTimeout(r, 100));
  // copy the projected orbit as it stands, with absolute times
  const t0 = simTime - path.elapsed, P0 = new Map();
  for (let k = 0; k < path.count; k++) { const i = (path.head + k) % path.n; P0.set(t0 + path.t[i], [path.x[i], path.y[i], path.z[i]]); }
  const times = [...P0.keys()]; let worst = 0, checks = 0, ticks = 0;
  const seq = [500, 10, 2500, 1, 50, 2500, 100];
  for (const W of seq) { setWarp(oldWarp(W));
    for (let n = 0; n < 400; n++) { tick(); ticks++;
      // the trajectory's own state: compare with the copied point at the same time, where there is one
      let lo = 0, hi = times.length - 1; while (hi - lo > 1) { const m = (lo + hi) >> 1; if (times[m] < simTime - traj.lag) lo = m; else hi = m; }
      for (const j of [lo, hi]) if (Math.abs(times[j] - (simTime - traj.lag)) < 1e-9 * Math.max(1, simTime)) { const q = P0.get(times[j]); worst = Math.max(worst, Math.hypot(q[0] - traj.s.x, q[1] - traj.s.y, q[2] - traj.s.z)); checks++; }
    } }
  return { checks, ticks, worst_pc: worst * KPC * 1000, flown_Myr: (simTime - t0) * MYR, r_kpc: Math.hypot(ship.x, ship.y) * KPC };
}"""
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(); pg = await b.new_page(); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
        await pg.add_init_script(OLDWARP); await pg.goto('http://localhost:8765/index.html'); await pg.wait_for_timeout(400)
        await pg.keyboard.press('3'); await pg.click('#launchBtn'); await pg.wait_for_timeout(800)
        print(await pg.evaluate(JS), errs)
        await b.close()
asyncio.run(main())
