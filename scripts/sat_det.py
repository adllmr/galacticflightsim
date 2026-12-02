import asyncio, json
from playwright.async_api import async_playwright
JS = r"""() => {
  paused = true;
  const S0 = trajState();
  const run = (E, n) => { SATE = E; const s = { ...S0 }; const out = []; for (let i = 0; i < n; i++) { pathStep(s); if (i % 500 === 0) out.push([s.t, s.x, s.y, s.z]); } SATE = satNow; return out; };
  const A = run(satClone(satNow, false), 6000), B = run(satClone(satNow, true), 6000);
  const fresh = satMake(SAT_CFG, false); satAdvance(fresh, S0.t); const Cc = run(fresh, 6000);
  const d = (P, Q) => P.map((p, i) => +(Math.hypot(p[1] - Q[i][1], p[2] - Q[i][2], p[3] - Q[i][3]) * KPC * 1e3).toExponential(2));
  // satellite positions: eager vs lazy-then-caught-up at a later time
  const E1 = satClone(satNow, false), E2 = satClone(satNow, true), t = S0.t + 300, o1 = new Float64Array(6), o2 = new Float64Array(6);
  satAdvance(E1, t); let worst = 0;
  for (let k = 0; k < SAT_CFG.n; k++) { if (k === SAT_CFG.L) continue; satObjTo(E2, k, t); satAt(E1, k, t, o1); satAt(E2, k, t, o2); worst = Math.max(worst, Math.hypot(o1[0] - o2[0], o1[1] - o2[1], o1[2] - o2[2])); }
  return { eager_vs_lazy_pc: d(A, B), eager_vs_fresh_pc: d(A, Cc), sat_eager_vs_lazy_units: worst, t0: S0.t };
}"""
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(); pg = await b.new_page(); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
        await pg.goto('http://localhost:8765/index.html'); await pg.wait_for_timeout(400)
        await pg.keyboard.press('6'); await pg.click('#launchBtn'); await pg.wait_for_timeout(500)
        await pg.evaluate("setWarp(WARP_NAMES.indexOf('10 Myr/s'))"); await pg.wait_for_timeout(1500)
        print(json.dumps(await pg.evaluate(JS)))
        print('errors', errs); await b.close()
asyncio.run(main())
