"""v167.50: the small map round a planet at the orbit's scale; Saturn's rings drawn close in; the Lagrange points only for a targeted
body or point; low orbits start prograde (distant ones on Centre); the journey planner to the Moon from LEO (Lambert round the Earth),
flown with Execute all into a low lunar orbit."""
import asyncio, sys, time
from playwright.async_api import async_playwright
LAUNCHED = "!menuOpen() && !pathInFlight && path.count > 0"
res = []
def check(name, ok, info=''): res.append(bool(ok)); print(('PASS ' if ok else 'FAIL ') + name, info, flush=True)
async def launch(pg, lp):
    await pg.evaluate(f"openMenu(); selectLP('{lp}'); launch()"); await pg.wait_for_function(LAUNCHED, timeout=120000); await pg.wait_for_timeout(1200)
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(); pg = await b.new_page(viewport={'width': 1200, 'height': 800}); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)[:300]))
        await pg.add_init_script('Object.defineProperty(navigator, "hardwareConcurrency", { get: () => 6 })')
        await pg.goto('http://localhost:8765/index.html'); await pg.wait_for_timeout(1500)
        await launch(pg, 'earth'); await pg.evaluate("setView('pilot')"); await pg.wait_for_timeout(2500)
        m = await pg.evaluate("[insetExtent() / AU_U() * AU_KM, sasMode, (() => { const P = frameShipPos(), r = Math.hypot(P.x, P.y, P.z); return (ship.fx * P.x + ship.fy * P.y + ship.fz * P.z) / r; })()]")
        check('LEO: the small map a few times the orbit (not hundreds of parsecs); the start prograde (SAS Prograde, the nose across the radius)', 6800 < m[0] < 40000 and m[1] == 'pro' and abs(m[2]) < 0.02, m)
        await launch(pg, 'pld:2'); c = await pg.evaluate("sasMode")
        check('a distant orbit starts on Centre', c == 'centre', c)
        # Lagrange points: none on the map untargeted; the Earth targeted: its five
        await pg.evaluate("setView('map'); setFrame(SAT_CFG.sun); setTarget(-1); mapPan = [0, 0]; userZoom = Math.min(W, H) / 2 / (2 * AU_U()) / fitScale; scale = fitScale * userZoom; placeView()"); await pg.wait_for_timeout(800)
        n0 = await pg.evaluate("mapHits.filter(h => isPllBody(h.k)).length")
        await pg.evaluate("setTarget(plBody(2), true)"); await pg.wait_for_timeout(800); n1 = await pg.evaluate("mapHits.filter(h => isPllBody(h.k)).map(h => pllOf(h.k).n).sort().join('')")
        await pg.evaluate("setFrame(plBody(2)); mapPan = [0, 0]; userZoom = Math.min(W, H) / 2 / (0.03 * AU_U()) / fitScale; scale = fitScale * userZoom; placeView()"); await pg.wait_for_timeout(800)
        n2 = await pg.evaluate("mapHits.filter(h => isPllBody(h.k)).map(h => pllOf(h.k).n).sort().join('')")
        check('the Lagrange points: none shown until the Earth is targeted, then its five (L3-L5 at 2 AU, L1 and L2 close in)', n0 == 0 and n1 == '345' and n2 == '12', [n0, n1, n2])
        # Saturn's rings close in
        await launch(pg, 'pl:5'); await pg.evaluate("setView('pilot')"); await pg.wait_for_timeout(2500)
        k = await pg.evaluate("""(() => { const q = PLF.list.find(q => q.p.name === 'Saturn'); let n = 0; const old = ctx.fill; ctx.fill = function (...a) { n++; return old.apply(this, a); };
          try { const f = pilotFocal(), S = ship; const g = plRing(q, f, W / 2, H / 2, S.fx, S.fy, S.fz, S.rx, S.ry, S.rz, S.ux, S.uy, S.uz); if (g) { g(false); g(true); } return [!!g, n, Math.hypot(...q.D) / AU_U() * AU_KM]; } finally { ctx.fill = old; } })()""")
        check("Saturn's rings drawn from 3 of its radii (filled, not dropped)", k[0] and k[1] >= 1, k)
        # (v167.51) the projected orbit round a planet after high time warp (its start brought to the clock's time on rails)
        await launch(pg, 'pld:2'); await pg.evaluate("setWarp(WARP_LEVELS.findIndex(v => v >= 86400))"); await pg.wait_for_timeout(7000)
        g = await pg.evaluate("""(() => { const k = AU_KM / AU_U(), O = path.bod.get(FR.k), rs = []; for (let kk = 0; kk < pathN(); kk += 5) { const i = (path.head + kk) % path.n, t = path.t0 + path.t[i], a = barAng(SAT_CFG, t), c = Math.cos(a), s = Math.sin(a);
          rs.push(Math.hypot(c * path.x[i] - s * path.y[i] - O[3 * i], s * path.x[i] + c * path.y[i] - O[3 * i + 1], path.z[i] - O[3 * i + 2]) * k); } return [pathN(), Math.round(Math.min(...rs)), Math.round(Math.max(...rs))]; })()""")
        await pg.evaluate("setWarp(0)")
        check('geostationary at 1 day/s: the projected orbit stays at 42,164 km (within 100 km)', g[0] > 20 and g[1] > 42060 and g[2] < 42260, g)
        # the Moon from LEO
        await launch(pg, 'earth'); await pg.evaluate("setView('map'); setTarget(plBody(8), true); J.defK = -1; jOpen(true)"); await pg.wait_for_timeout(300)
        await pg.click('[data-jg="orbit"]'); d = await pg.evaluate("[jEl.max.value, jEl.maxU.value]"); t0 = time.time(); await pg.click('#jPlan')
        await pg.wait_for_function("!J.busy && J.routes.length && J.routes.every(r => r.fine)", timeout=300000, polling=500)
        R = await pg.evaluate("J.routes.filter(r => r.fine && r.ok).map(r => [r.name, +jTot(r).toFixed(2), +(tToYr(r.tD - flightTime) * 365.25).toFixed(2), +(tToYr(r.tA - r.tD) * 365.25).toFixed(2)])")
        ch = [r for r in R if r[0].startswith('Cheapest')]
        check('LEO to a lunar orbit: allowed 20 days; Cheapest under 5 km/s, a flight of 2-6 days within 16 days', d == ['20', 'days'] and ch and ch[0][1] < 5 and 2 < ch[0][3] < 6 and ch[0][2] < 16, [R, round(time.time() - t0)])
        tot = await pg.evaluate("(() => { J.sel = J.routes.findIndex(r => r.name.startsWith('Cheapest')); const t = jTot(J.routes[J.sel]); jEl.corr.checked = true; jAccept(); return t; })()")
        await pg.wait_for_timeout(3000); await pg.evaluate("window._f0 = fuel; jOpen(false); nodeOpen(false); nodeExecute(true)")
        for i in range(200):
            await pg.wait_for_timeout(3000)
            if await pg.evaluate("nodeAll().length") == 0: break
        await pg.wait_for_timeout(2000)
        o = await pg.evaluate("""(() => { const s = traj.s; if (!(s.lpK >= 0)) return [bodyName(FR.k)]; const L = s.lp, mu = PL_PHYS.L[s.lpK].mu, r = Math.hypot(L[0], L[1], L[2]), v2 = L[3] ** 2 + L[4] ** 2 + L[5] ** 2, a = 1 / (2 / r - v2 / mu), rv = L[0] * L[3] + L[1] * L[4] + L[2] * L[5];
          const e = Math.hypot(...[0, 1, 2].map(i => ((v2 - mu / r) * L[i] - rv * L[3 + i]) / mu)), k = AU_KM / AU_U(), R = plList()[s.lpK].R; return [plList()[s.lpK].name, Math.round(a * (1 - e) * k - R), Math.round(a * (1 + e) * k - R), _f0 - fuel]; })()""")
        check('Execute all: in orbit round the Moon (30-500 km up), the speed used within 0.8 km/s of the plan', o[0] == 'Moon' and o[1] > 30 and o[2] < 500 and o[3] < tot + 0.8, [tot, o])
        check('no page errors', not errs, errs[:3])
        await b.close()
    print(f'{sum(res)}/{len(res)} passed'); return all(res)
sys.exit(0 if asyncio.run(main()) else 1)
