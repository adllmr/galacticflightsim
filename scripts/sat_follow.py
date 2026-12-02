import asyncio, json
from playwright.async_api import async_playwright
JS = r"""async ([start]) => {
  await new Promise(r => setTimeout(r, 1500));
  paused = true; await new Promise(r => setTimeout(r, 100));
  // copy the projected orbit as it stands (absolute times = flight time)
  const t0 = traj.s.t - path.elapsed + traj.lag, P0 = new Map(); let t0b = flightTime - path.elapsed;
  for (let k = 0; k < path.count; k++) { const i = (path.head + k) % path.n; P0.set(t0b + path.t[i], [path.x[i], path.y[i], path.z[i]]); }
  const times = [...P0.keys()]; let worst = 0, checks = 0;
  const seq = ['1 Myr/s', '100 kyr/s', '10 Myr/s', '1 kyr/s', '100 Myr/s', '10 Myr/s'];
  const t1 = performance.now(); let ticks = 0;
  for (const lv of seq) { setWarp(WARP_NAMES.indexOf(lv));
    for (let n = 0; n < 200; n++) { tick(); ticks++;
      const tc = traj.s.t; let lo = 0, hi = times.length - 1; while (hi - lo > 1) { const m = (lo + hi) >> 1; if (times[m] < tc) lo = m; else hi = m; }
      for (const j of [lo, hi]) if (Math.abs(times[j] - tc) < 1e-9 * Math.max(1, tc)) { const q = P0.get(times[j]); worst = Math.max(worst, Math.hypot(q[0] - traj.s.x, q[1] - traj.s.y, q[2] - traj.s.z)); checks++; }
    } }
  const ms = (performance.now() - t1) / ticks;
  return { start, checks, ticks, worst_pc: worst * KPC * 1000, flown_Myr: flightTime * MYR, ms_per_tick: +ms.toFixed(2) };
}"""
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(); errs = []
        for key in ['6', '3']:
            pg = await b.new_page(); pg.on('pageerror', lambda e: errs.append(str(e)))
            await pg.goto('http://localhost:8765/index.html'); await pg.wait_for_timeout(400)
            await pg.keyboard.press(key); await pg.click('#launchBtn'); await pg.wait_for_timeout(500)
            await pg.evaluate("setWarp(WARP_NAMES.indexOf('10 Myr/s'))")
            print(await pg.evaluate(JS, [key]))
            await pg.close()
        print('errors', errs); await b.close()
asyncio.run(main())
