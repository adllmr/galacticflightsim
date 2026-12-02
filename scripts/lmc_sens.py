import asyncio, json
from playwright.async_api import async_playwright
JS = r"""(f) => {
  const C = satConfig(), L = C.L, S = C.S, q = C.mb[S] / (C.m[L] + C.mb[S]);
  for (let c = 3; c < 6; c++) C.ic[6 * L + c] += f * q * (C.ic[6 * S + c] - C.ic[6 * L + c]);
  C.S = -1;
  const E = satMake(C, false), o = new Float64Array(6); let t10 = null; const peri = []; let prev = 0, dir = 0;
  for (let T = 0; T <= 8000; T += 10) { satAdvance(E, T / MYR); satAt(E, L, T / MYR, o); const r = Math.hypot(o[0], o[1], o[2]) * KPC;
    const d = Math.sign(r - prev); if (T > 0 && dir < 0 && d > 0) peri.push([+(T / 1000).toFixed(2), +prev.toFixed(1)]); if (d) dir = d; prev = r;
    if (r < 10) { t10 = T / 1000; break; } }
  return { shift_kms: +(f * q * Math.hypot(C.ic[6*S+3]-C.ic[6*L+3], C.ic[6*S+4]-C.ic[6*L+4], C.ic[6*S+5]-C.ic[6*L+5]) * KMS).toFixed(2), first_pericentres: peri.slice(0, 2), within10kpc_Gyr: t10 };
}"""
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch()
        for f in [0, 1, -1]:
            pg = await b.new_page(); await pg.goto('http://localhost:8765/index.html'); await pg.wait_for_timeout(400)
            await pg.keyboard.press('6'); await pg.click('#launchBtn'); await pg.wait_for_timeout(500)
            print(f, json.dumps(await pg.evaluate(JS, f))); await pg.close()
        await b.close()
asyncio.run(main())
