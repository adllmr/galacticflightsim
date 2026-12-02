import asyncio, json, sys
from playwright.async_api import async_playwright
JS = r"""([frac, hmin, hmax, T]) => { SAT_HFRAC = frac; SAT_HMIN = hmin; SAT_HMAX = hmax; SAT_HLMC = hmax / 8; const C = satConfig(), E = satMake(C, false), names = SAT_DATA.map(o => o.name);
  const t0 = performance.now(); const pos = {}; const out = new Float64Array(6); const rmax = {};
  const track = ['LMC', 'SMC', 'Sagittarius', 'Fornax', 'Draco', 'Leo I', 'NGC 5139', 'NGC 104', 'NGC 6522'];
  for (let tt = 0; tt <= T; tt += 25) { satAdvance(E, tt / MYR); for (const nm of track) { const k = names.indexOf(nm); if (k < 0) continue; satAt(E, k, tt / MYR, out); (pos[nm] = pos[nm] || []).push([out[0], out[1], out[2]]); } }
  const allEnd = []; for (let k = 0; k < C.n; k++) { satAt(E, k, T / MYR, out); allEnd.push([out[0], out[1], out[2]]); }
  return { ms: performance.now() - t0, steps_per_Gyr: Array.from(C.h).reduce((s, h) => s + 1000 / MYR / h, 0), pos, allEnd, names }; }"""
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(); pg = await b.new_page(); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
        await pg.goto('http://localhost:8765/index.html'); await pg.wait_for_timeout(400)
        await pg.keyboard.press('6'); await pg.click('#launchBtn'); await pg.wait_for_timeout(500)
        T = 3000
        A = await pg.evaluate(JS, [0.05, 0.1, 8, T]); B = await pg.evaluate(JS, [0.0125, 0.025, 2, T])
        print('cost: steps/Gyr', round(A['steps_per_Gyr']), 'ms for 3 Gyr', round(A['ms']), '| fine:', round(B['steps_per_Gyr']), round(B['ms']))
        import math
        for nm in A['pos']:
            ra = [math.hypot(*q) / 30 for q in A['pos'][nm]]; rb = [math.hypot(*q) / 30 for q in B['pos'][nm]]
            dd = max(math.dist(q1, q2) / 30 for q1, q2 in zip(A['pos'][nm], B['pos'][nm]))
            print(f"{nm:12s} r(kpc) min/max {min(ra):7.2f} {max(ra):7.2f}   end {ra[-1]:7.2f} | fine end {rb[-1]:7.2f} | max position difference {dd:.3f} kpc")
        diffs = sorted(math.dist(q1, q2) / 30 for q1, q2 in zip(A['allEnd'], B['allEnd']))
        n = len(diffs); print('all objects, position difference after 3 Gyr (kpc): median', round(diffs[n // 2], 3), '90%', round(diffs[int(n * .9)], 3), 'max', round(diffs[-1], 2))
        worst = sorted(zip([math.dist(q1, q2) / 30 for q1, q2 in zip(A['allEnd'], B['allEnd'])], A['names']))[-5:]; print('worst', worst)
        print('errors', errs); await b.close()
asyncio.run(main())
