import asyncio, json
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(); pg = await b.new_page(); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
        await pg.goto('http://localhost:8765/index.html'); await pg.wait_for_timeout(400)
        await pg.keyboard.press('6'); await pg.click('#launchBtn'); await pg.wait_for_timeout(800)
        r = await pg.evaluate("""() => { const C = SAT_CFG; if (!C) return 'no cfg';
          const hs = Array.from(C.h), names = SAT_DATA.map(o => o.name);
          const stepsPerGyr = hs.reduce((s, h) => s + 1000 / MYR / h, 0);
          const E = satMake(C), out = {}, t0 = performance.now();
          const track = (name) => { const k = names.indexOf(name); return k; };
          const L = C.L, rec = { LMC: [], SMC: [], Sagittarius: [], Fornax: [], 'NGC 5139': [] };
          for (let T = 0; T <= 3000; T += 50) { satAdvance(E, T / MYR);
            for (const nm in rec) { const k = names.indexOf(nm), q = satAt(E, k, T / MYR, new Float64Array(6)); rec[nm].push(+(Math.hypot(q[0], q[1], q[2]) * KPC).toFixed(1)); } }
          const ms = performance.now() - t0;
          return { n: C.n, L: names[L], h_min: Math.min(...hs), h_med: hs.slice().sort((a, b) => a - b)[hs.length >> 1], steps_per_Gyr: Math.round(stepsPerGyr), ms_for_3Gyr: Math.round(ms),
                   LMC_mass: C.mb[L] * MW_MU, LMC_a_kpc: C.a[L] * KPC, r_kpc_every_50Myr: rec }; }""")
        print(json.dumps(r, indent=0)[:3000]); print('errors', errs); await b.close()
asyncio.run(main())
