import asyncio, json
from playwright.async_api import async_playwright
JS = r"""async () => {
  paused = true; await new Promise(r => setTimeout(r, 100));
  setWarp(WARP_NAMES.indexOf('100 Myr/s'));
  const out = [];
  for (let n = 0; n < 400; n++) {
    tick();
    if (n % 40 !== 0) continue;
    // compare the ship's engine with a fresh one at the canonical state
    const s = traj.s, F = satMake(SAT_CFG, false); satAdvance(F, s.t);
    satShipAcc(satNow, s.x, s.y, s.z, s.t); const g1 = Array.from(satG);
    satShipAcc(F, s.x, s.y, s.z, s.t); const g2 = Array.from(satG);
    let worstObj = null, wd = 0; const o1 = new Float64Array(6), o2 = new Float64Array(6);
    for (let k = 0; k < SAT_CFG.n; k++) { satAt(satNow, k, s.t, o1); satAt(F, k, s.t, o2); const d = Math.hypot(o1[0] - o2[0], o1[1] - o2[1], o1[2] - o2[2]); if (d > wd) { wd = d; worstObj = [SAT_DATA[k].name, satNow.j[k], F.j[k], SAT_CFG.h[k], s.t]; } }
    out.push({ n, dg: Math.hypot(g1[0] - g2[0], g1[1] - g2[1], g1[2] - g2[2]), satPosDiff: wd, worstObj });
  }
  return out;
}"""
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(); pg = await b.new_page(); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
        await pg.goto('http://localhost:8765/index.html'); await pg.wait_for_timeout(400)
        await pg.keyboard.press('6'); await pg.click('#launchBtn'); await pg.wait_for_timeout(500)
        for r in await pg.evaluate(JS): print(r)
        print('errors', errs); await b.close()
asyncio.run(main())
