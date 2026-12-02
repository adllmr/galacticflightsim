import asyncio, json
from playwright.async_api import async_playwright
JS = r"""(variant) => {
  const C = satConfig();
  if (variant === 'no SMC pull on LMC') { const f = satPull; window.__pull = f; satPull = function (C2, k, dx, dy, dz, acc) { if (k === C2.S && satPairFlag) return; f(C2, k, dx, dy, dz, acc); }; }
  if (variant === 'old (SMC separate)') C.S = -1;
  const E = satMake(C, false), o = new Float64Array(6); let t10 = null, t1 = null; const peri = []; let prev = 0, dir = 0;
  for (let T = 0; T <= 8000; T += 10) { satAdvance(E, T / MYR); satAt(E, C.L, T / MYR, o); const r = Math.hypot(o[0], o[1], o[2]) * KPC;
    const d = Math.sign(r - prev); if (T > 0 && dir < 0 && d > 0) peri.push([+(T / 1000).toFixed(2), +prev.toFixed(1)]); if (d) dir = d; prev = r;
    if (r < 10 && t10 === null) t10 = T / 1000; if (r < 1) { t1 = T / 1000; break; } }
  if (window.__pull) { satPull = window.__pull; window.__pull = null; }
  return { variant, pericentres: peri.slice(0, 5), within10kpc_Gyr: t10, within1kpc_Gyr: t1 };
}"""
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch()
        for v in ['current', 'no SMC pull on LMC', 'old (SMC separate)']:
            pg = await b.new_page(); await pg.goto('http://localhost:8765/index.html'); await pg.wait_for_timeout(400)
            await pg.keyboard.press('6'); await pg.click('#launchBtn'); await pg.wait_for_timeout(500)
            if v == 'no SMC pull on LMC':
                # mark calls made for the LMC's acceleration inside satPairAcc
                await pg.evaluate("""() => { window.satPairFlag = false; const g = satPairAcc; satPairAcc = function (C, t) { const P = satPair, A = satPairA; satPairFlag = true;
                  satMW(C, P[0], P[1], P[2], t); satReflex(C, P[0], P[1], P[2], satAcc); if (C.df[C.L]) satDF(C, C.L, P[0], P[1], P[2], P[3], P[4], P[5], t); satPairFlag = false;
                  A[0] = satAcc[0]; A[1] = satAcc[1]; A[2] = satAcc[2];
                  satMW(C, P[6], P[7], P[8], t); satPull(C, C.L, P[6] - P[0], P[7] - P[1], P[8] - P[2], satAcc); satReflex(C, P[0], P[1], P[2], satAcc);
                  if (C.df[C.S]) satDF(C, C.S, P[6], P[7], P[8], P[9], P[10], P[11], t);
                  satDFHost(C, C.S, C.L, P[6] - P[0], P[7] - P[1], P[8] - P[2], P[9] - P[3], P[10] - P[4], P[11] - P[5], satAcc); A[3] = satAcc[0]; A[4] = satAcc[1]; A[5] = satAcc[2]; }; }""")
                print(json.dumps(await pg.evaluate(JS, 'current-but-patched')))
            else:
                print(json.dumps(await pg.evaluate(JS, v)))
            await pg.close()
        await b.close()
asyncio.run(main())
