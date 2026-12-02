"""v167.75: in a planetary system the step-by-step coast matches the exact Kepler ellipse (8 days near 1 AU, within 50 km; was ~1,500);
GEO to Sun-Earth L4 (Balanced, Execute all) arrives within 100 km (was ~2,000), its arrival burn centred on its time within 1.5 s."""
import asyncio, sys, time
from playwright.async_api import async_playwright
LAUNCHED = "!menuOpen() && !pathInFlight && path.count > 0"
res = []
def check(name, ok, info=''): res.append(bool(ok)); print(('PASS ' if ok else 'FAIL ') + name, info, flush=True)
COAST = """(() => { const keep = SATE; const o = PL_PHYS.L.map(v => v.off); PL_PHYS.L.forEach(v => v.off = true); try {
  const s0 = trajState(); delete s0.obj; SATE = satClone(satNow, true); const E = SATE, C = E.cfg; spCheck(s0, E); const L0 = s0.sp.slice(), w = L0.slice(3), wn = Math.hypot(...w);
  for (let i = 0; i < 3; i++) L0[3 + i] += w[i] / wn * 3 / KMS; const s = { ...s0 }; s.sp = L0.slice(); spSync(s, E); s.patchK = -1; s.prel = null; s.spA = null;
  const T = yrToT(8 / 365.25), K = jKepProp(L0.slice(0, 3), L0.slice(3), C.m[s0.spK], T)[0], r = jCoast(s, s0.t + T, false); if (!(r.spK >= 0)) spCheck(r, E);
  return Math.hypot(r.sp[0] - K[0], r.sp[1] - K[1], r.sp[2] - K[2]) * AU_KM / AU_U(); } finally { PL_PHYS.L.forEach((v, i) => v.off = o[i]); SATE = keep; } })()"""
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(); pg = await b.new_page(viewport={'width': 1200, 'height': 800}); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)[:300]))
        await pg.add_init_script('Object.defineProperty(navigator, "hardwareConcurrency", { get: () => 6 })')
        await pg.goto('http://localhost:8765/index.html'); await pg.wait_for_timeout(1500)
        await pg.evaluate("openMenu(); selectLP('sunorb'); launch()"); await pg.wait_for_function(LAUNCHED, timeout=120000)
        d = await pg.evaluate(COAST)
        check('8 days near 1 AU off rails: within 50 km of the exact Kepler ellipse (v167.74: ~1,500 km)', d < 50, round(d, 1))
        await pg.evaluate("openMenu(); selectLP('pld:2'); launch()"); await pg.wait_for_function(LAUNCHED, timeout=120000)
        await pg.evaluate("setView('map'); setTarget(pllBody(2, 4), true); J.defK = -1; jOpen(true)"); await pg.wait_for_timeout(300)
        await pg.click('[data-jg="rdv"]'); await pg.click('#jPlan')
        await pg.wait_for_function("!J.busy && J.routes.length && J.routes.every(r => r.fine)", timeout=400000, polling=500)
        await pg.evaluate("(() => { J.sel = J.routes.findIndex(r => r.name.startsWith('Balanced')); jEl.corr.checked = true; jAccept(); })()")
        await pg.wait_for_timeout(3000)
        await pg.evaluate("""window._B = null; setInterval(() => { if (!node || !node.jArr) return; if (throttle > 0 && !window._B) window._B = [(flightTime - node.t) * UNIT_S]; if (window._B && window._B.length === 1 && node.exec === 'down') window._B.push((flightTime - node.t) * UNIT_S); }, 20);
          jOpen(false); nodeOpen(false); nodeExecute(true)""")
        t0 = time.time()
        while time.time() - t0 < 800:
            await pg.wait_for_timeout(4000)
            if await pg.evaluate("nodeAll().length") == 0: break
        await pg.wait_for_timeout(2000)
        r = await pg.evaluate("(() => { const q = spRel(targetBody, [0,0,0,0,0,0]); return [q ? Math.round(Math.hypot(q[0], q[1], q[2]) * AU_KM / AU_U()) : null, window._B]; })()")
        mid = (r[1][0] + r[1][1]) / 2 if r[1] and len(r[1]) == 2 else None
        check('GEO to Sun-Earth L4 (Balanced, Execute all): within 100 km (v167.74: ~2,000); the arrival burn centred within 1.5 s', r[0] is not None and r[0] < 100 and mid is not None and abs(mid) < 1.5, [r, mid])
        check('no page errors', not errs, errs[:3])
        await b.close()
    print(f'{sum(res)}/{len(res)} passed'); return all(res)
sys.exit(0 if asyncio.run(main()) else 1)
