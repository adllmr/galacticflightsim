import asyncio, json, sys
from playwright.async_api import async_playwright
JS = r"""() => { const res = []; for (let rep = 0; rep < 3; rep++) { const C = satConfig(), E = satMake(C, false); const t0 = performance.now(); satAdvance(E, 1000 / MYR); res.push(performance.now() - t0); }
  res.sort((a, b) => a - b); const o = new Float64Array(6); const C = satConfig(), E = satMake(C, false); satAdvance(E, 3000 / MYR);
  const fin = {}; for (const nm of ['LMC', 'SMC', 'Fornax', 'NGC 5139', 'NGC 104', 'Sagittarius']) { const k = SAT_DATA.findIndex(q => q.name === nm); satAt(E, k, 3000 / MYR, o); fin[nm] = [o[0], o[1], o[2]].map(v => +(v * KPC).toFixed(3)); }
  return { ms_per_Gyr: Math.round(res[0]), at_3Gyr_kpc: fin }; }"""
async def main():
    async with async_playwright() as p:
        for name in sys.argv[1:]:
            b = await p.chromium.launch(); pg = await b.new_page(); await pg.goto(f'http://localhost:8765/{name}'); await pg.wait_for_timeout(400)
            await pg.keyboard.press('6'); await pg.click('#launchBtn'); await pg.wait_for_timeout(500)
            print(name, json.dumps(await pg.evaluate(JS))); await b.close()
asyncio.run(main())
