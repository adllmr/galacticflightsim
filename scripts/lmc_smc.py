import asyncio, json
from playwright.async_api import async_playwright
JS = r"""() => {
  const C = satConfig(); const E = satMake(C, false), names = SAT_DATA.map(o => o.name), L = names.indexOf('LMC'), S = names.indexOf('SMC');
  const a = new Float64Array(6), b = new Float64Array(6), rows = [];
  satAt(E, L, 0, a); satAt(E, S, 0, b);
  const dx = [b[0]-a[0], b[1]-a[1], b[2]-a[2]], dv = [b[3]-a[3], b[4]-a[4], b[5]-a[5]], r = Math.hypot(...dx), v = Math.hypot(...dv);
  const M = C.m[L], aL = C.a[L], phi = -M / (r + aL), vesc = Math.sqrt(-2 * phi);
  for (let T = 0; T <= 3000; T += 100) { satAdvance(E, T / MYR); satAt(E, L, T / MYR, a); satAt(E, S, T / MYR, b);
    rows.push([T / 1000, +(Math.hypot(b[0]-a[0], b[1]-a[1], b[2]-a[2]) * KPC).toFixed(1), +(Math.hypot(a[0], a[1], a[2]) * KPC).toFixed(0), +(Math.hypot(b[0], b[1], b[2]) * KPC).toFixed(0)]); }
  // reflex check: the MW centre's acceleration from the LMC vs what Newton's third law would give
  satAt(E, L, 0, a); const d = Math.hypot(a[0], a[1], a[2]);
  const aMW = C.mb[L] / ((d + aL) ** 2);                      // used
  satMW(C, a[0], a[1], a[2], 0); const gL = Math.hypot(satAcc[0], satAcc[1], satAcc[2]);   // MW's pull on the LMC
  return { sep0_kpc: +(r * KPC).toFixed(1), vrel_kms: +(v * KMS).toFixed(0), vesc_LMC_kms: +(vesc * KMS).toFixed(0),
    sep_LMCr_SMCr_every_100Myr: rows, reflex_aMW_kms_per_Myr: +(aMW * KMS / MYR).toFixed(3),
    MW_mass_within_d_if_momentum_conserved: ((C.mb[L] * gL / aMW) * MW_MU).toExponential(2), LMC_d_kpc: +(d * KPC).toFixed(1) };
}"""
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(); pg = await b.new_page()
        await pg.goto('http://localhost:8765/index.html'); await pg.wait_for_timeout(400)
        await pg.keyboard.press('6'); await pg.click('#launchBtn'); await pg.wait_for_timeout(600)
        print(json.dumps(await pg.evaluate(JS))); await b.close()
asyncio.run(main())
