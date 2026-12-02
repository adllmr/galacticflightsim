"""v167.73: the projected orbit from a low orbit reaches a burn far ahead (it jumps on rails, an exact Kepler ellipse, to two orbits before
the burn: before, 48 points an orbit ran out of the 100,000 after ~4 months from LEO); the jump gives the same state as stepping every loop;
the help's Credits and licences tab."""
import asyncio, sys
from playwright.async_api import async_playwright
LAUNCHED = "!menuOpen() && !pathInFlight && path.count > 0"
res = []
def check(name, ok, info=''): res.append(bool(ok)); print(('PASS ' if ok else 'FAIL ') + name, info, flush=True)
SAME = """(() => {
  const run = (on) => { pathJumpOn = on; const st = pathStartState(); const nd = { t: st.t + yrToT(0.2), basis: 'orb', dv: [0.1 / KMS, 0, 0], body: FR.k, done: false };
    const sv = [SATE, PATCH, PATCH_SHIP, PATCH_T]; SATE = satClone(satNow, true); PATCH = true; PATCH_SHIP = true; PATCH_T = -Infinity;
    let r; try { r = buildPath(st, 100000, PATH_IV, null, nd, null, 1.3 * orbitPeriodNow(st), { orbits: 1, fr: FR.k, M: PL_PHYS.L[plIdx(FR.k)].mu }, 1); } finally { [SATE, PATCH, PATCH_SHIP, PATCH_T] = sv; pathJumpOn = true; }
    return { n: r.x.length, stop: r.stop, t: r.end.t, lp: r.end.lp.slice() }; };
  const A = run(true), B = run(false), k = AU_KM / AU_U();
  return [A.n, B.n, A.stop, B.stop, Math.hypot(A.lp[0] - B.lp[0], A.lp[1] - B.lp[1], A.lp[2] - B.lp[2]) * k, Math.abs(A.t - B.t) * MYR * 1e6]; })()"""
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(); pg = await b.new_page(viewport={'width': 1200, 'height': 800}); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)[:300]))
        await pg.goto('http://localhost:8765/index.html'); await pg.wait_for_timeout(1500)
        await pg.evaluate("openMenu(); selectLP('earth'); launch()"); await pg.wait_for_function(LAUNCHED, timeout=120000)
        s = await pg.evaluate(SAME)
        check('from LEO, a burn 0.2 yr ahead: the jump on rails lands where stepping every loop does (within 1 m), with far fewer points', s[2] == s[3] == 'span' and s[4] < 1e-3 and s[0] < 1000 < s[1], s)
        await pg.evaluate("setView('map'); node = { t: flightTime + yrToT(2), basis: 'orb', dv: [0.1 / KMS, 0, 0], body: FR.k, id: ++nodeSeq, armed: false }; nodeChanged()")
        await pg.wait_for_function("!pathInFlight && !pathDirty && path.count > 0 && pathNodeK() >= 0", timeout=120000)
        r = await pg.evaluate("[path.count, path.stop, tToYr(path.t[(path.head + pathNodeK()) % path.n]), Array.from(path.pfAll || []).reduce((a, b) => a + b, 0)]")
        check('from LEO, a burn 2 years ahead: the projected orbit reaches it and goes on after it (before: ran out after ~0.37 yr)', r[1] == 'span' and abs(r[2] - 2) < 0.001 and r[0] < 2000 and r[3] >= 1, r)
        await pg.evaluate("nodeClearAll(); dirtyPath()"); await pg.wait_for_timeout(500)
        c = await pg.evaluate("openHelp('credits'); const S = document.querySelector('section[data-tab=credits]'); [S.hidden, S.querySelectorAll('details').length, /CC\\sBY-NC-SA\\s4\\.0/.test(S.textContent), /CC\\sBY-NC\\s3\\.0\\sIGO/.test(S.textContent)]")
        check("the help's Credits and licences tab: shown, the licence texts, DSS's and Gaia's licences", c == [False, 3, True, True], c)
        check('no page errors', not errs, errs[:3])
        await b.close()
    print(f'{sum(res)}/{len(res)} passed'); return all(res)
sys.exit(0 if asyncio.run(main()) else 1)
