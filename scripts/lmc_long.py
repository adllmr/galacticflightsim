import asyncio, json
from playwright.async_api import async_playwright
JS = r"""(dfOn) => {
  const C = satConfig(); if (!dfOn) C.df[C.L] = 0; satMake(C, false);
  const o = new Float64Array(6), rows = []; let prev = 0, dir = 0, peri = [], apo = [], tEnd = null, t10 = null;
  for (let T = 0; T <= 40000; T += 10) {           // Myr
    satLMC(C, T / MYR, o); const r = Math.hypot(o[0], o[1], o[2]) * KPC;
    if (T % 1000 === 0) rows.push([T / 1000, +r.toFixed(1)]);
    const d = Math.sign(r - prev); if (T > 0 && dir > 0 && d < 0) apo.push([+(T / 1000).toFixed(2), +prev.toFixed(0)]); if (T > 0 && dir < 0 && d > 0) peri.push([+(T / 1000).toFixed(2), +prev.toFixed(1)]);
    if (d) dir = d; prev = r;
    if (r < 10 && t10 === null) t10 = T / 1000; if (r < 1 && tEnd === null) { tEnd = T / 1000; break; }
  }
  return { dfOn, every_Gyr: rows, apocentres: apo, pericentres: peri, reaches_10kpc_Gyr: t10, reaches_1kpc_Gyr: tEnd, eps_kpc: [C.eps[C.L] * KPC, C.eps[C.idx ? 0 : 0] * KPC] };
}"""
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(); pg = await b.new_page()
        await pg.goto('http://localhost:8765/index.html'); await pg.wait_for_timeout(400)
        await pg.keyboard.press('6'); await pg.click('#launchBtn'); await pg.wait_for_timeout(500)
        for df in [True, False]:
            r = await pg.evaluate(JS, df); print(json.dumps({k: (v[:14] if isinstance(v, list) else v) for k, v in r.items()}))
        await b.close()
asyncio.run(main())
