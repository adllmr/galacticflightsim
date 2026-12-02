import asyncio, json
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(); pg = await b.new_page()
        await pg.goto('http://localhost:8765/index.html'); await pg.wait_for_timeout(400)
        await pg.keyboard.press('6'); await pg.click('#launchBtn'); await pg.wait_for_timeout(600)
        print(await pg.evaluate("""() => { const C = SAT_CFG, acc = new Float64Array(3), p = satLMC(C, 0, new Float64Array(6)); satReflex(C, p[0], p[1], p[2], acc);
          const aMW = Math.hypot(...acc) * KMS / UNIT_S * 3.156e13;   // km/s per Myr
          // the LMC's speed and the Milky Way's reflex velocity over the next 500 Myr (integrating the reflex acceleration)
          let v = [0, 0, 0]; const T = 500 / MYR, n = 500; for (let i = 0; i < n; i++) { const t = (i + 0.5) * T / n, q = satLMC(C, t, new Float64Array(6)), a = new Float64Array(3); satReflex(C, q[0], q[1], q[2], a); for (let c = 0; c < 3; c++) v[c] -= a[c] * T / n; }
          return { reflex_accel_km_s_per_Myr: +aMW.toFixed(3), MW_reflex_speed_after_500Myr_kms: +(Math.hypot(...v) * KMS).toFixed(1), LMC_bound_mass_1e10: C.mb[C.L] * MW_MU / 1e10 }; }"""))
        await b.close()
asyncio.run(main())
