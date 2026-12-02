"""v167.41: the planets' Lagrange points (bodies 'pll': the Sun's planets' and the Moon's, from the planet's place scaled (L1-L3, the
collinear quintic) or turned 60 deg (L4, L5)): their places against the textbook (Sun-Earth L1/L2 ~1.5 million km), starts there that keep
near the point (L2 for days; L4 for months; Earth-Moon L1 in the Earth's frame), Find's entries and factfile, targeting one; the distant
orbits (geostationary; Saturn's) and the giants' lower orbits further out; the planet's own menu (orbits and the five points);
and the SAS: prograde round a planet, rolled by hand, the roll kept (not forced back)."""
import asyncio, json
from playwright.async_api import async_playwright
LAUNCHED = "!menuOpen() && !pathInFlight && path.count > 0"
res = []
def check(name, ok, info=''): res.append(bool(ok)); print(('PASS ' if ok else 'FAIL ') + name, info, flush=True)
DL = """((i, n) => { const P = [0, 0, 0], km = (x) => x / AU_U() * AU_KM; pllPosRot(i, n, flightTime, P); return km(Math.hypot(P[0] - ship.x, P[1] - ship.y, P[2] - ship.z)); })"""
async def launch(pg, lp):
    await pg.evaluate(f"openMenu(); selectLP('{lp}'); launch()"); await pg.wait_for_function(LAUNCHED, timeout=180000)
async def warp(pg, secs, wait):
    await pg.evaluate(f"setWarp(WARP_LEVELS.findIndex(v => v >= {secs}))"); await pg.wait_for_timeout(wait)
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(); pg = await b.new_page(viewport={'width': 1200, 'height': 760}); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)[:300]))
        await pg.goto('http://localhost:8765/index.html'); await pg.wait_for_timeout(1500)
        d = await pg.evaluate("""(() => { const i = plList().findIndex(p => p.name === 'Earth'), P = [0, 0, 0], E = [0, 0, 0], km = (x) => x / AU_U() * AU_KM; const out = [];
          plPosRot(plList()[i], 0, E); for (let n = 1; n <= 5; n++) { pllPosRot(i, n, 0, P); out.push(km(Math.hypot(P[0] - E[0], P[1] - E[1], P[2] - E[2]))); } return out; })()""")
        check('Sun-Earth L1, L2 ~1.49 and 1.50 million km from the Earth; L3 ~2 AU; L4, L5 ~1 AU', 1.46e6 < d[0] < 1.51e6 and 1.47e6 < d[1] < 1.52e6 and 2.9e8 < d[2] < 3.05e8 and 1.45e8 < d[3] < 1.53e8 and 1.45e8 < d[4] < 1.53e8, [round(x) for x in d])
        # (v167.43) the surfaces: maps loaded; the Earth turned right (the subsolar point at 12:00 UTC 27 Nov 2026: 21.2 S, 3.1 W), the Moon's near side to the Earth
        await pg.wait_for_timeout(1500)
        g = await pg.evaluate("""(() => { const m0 = launchMs; launchMs = Date.UTC(2026, 10, 27, 12, 0, 0); const L = plList(), E = L.find(p => p.name === 'Earth'), M = L.find(p => p.moon), P = [0,0,0], Q = [0,0,0], S = [0,0,0];
          plPosRot(E, flightTime, P); starPosRot(SAT_CFG.sun, flightTime, S); plPosRot(M, flightTime, Q);
          const ll = (nm, v) => { const B = plTexAxes(nm), n = Math.hypot(...v), u = v.map(x => x / n), dot = (a, b) => a[0]*b[0]+a[1]*b[1]+a[2]*b[2]; return [Math.asin(dot(u, B[2])) * 180 / Math.PI, Math.atan2(dot(u, B[1]), dot(u, B[0])) * 180 / Math.PI]; };
          const out = [Object.keys(PLTEX).sort().join(','), ll('Earth', [S[0]-P[0], S[1]-P[1], S[2]-P[2]]), ll('Moon', [P[0]-Q[0], P[1]-Q[1], P[2]-Q[2]])]; launchMs = m0; return out; })()""")
        check('surfaces: the Earth (day and night), Moon and Mars maps loaded; the Sun overhead at 21.2 S, 3.1 W at noon UTC on 27 Nov 2026; the Earth within 8 deg of the Moon\'s near-side centre', g[0] == 'Earth,EarthNight,Jupiter,Mars,Mercury,Moon,Neptune,Saturn,Uranus,Venus' and abs(g[1][0] + 21.2) < 0.3 and abs(g[1][1] + 3.1) < 0.5 and abs(g[2][0]) < 8 and abs(g[2][1]) < 8, g)
        # (v167.45) clouds: a made-up map drawn over the Earth without errors; the setting there; no fetch in tests
        c = await pg.evaluate("""(() => { const w = 64, h = 32, d = new Uint8Array(w * h).fill(200); Object.assign(PLCLOUD, { d, w, h, at: Date.now() }); return [!!document.getElementById('cloudCheckbox'), typeof plCloudFetch]; })()""")
        check('clouds: the setting and the fetcher there', c == [True, 'function'], c)
        # L2
        await launch(pg, 'pll:2:2')
        s = await pg.evaluate(f"[{DL}(2, 2), bodyName(targetBody), bodyName(FR.k), sasMode]")
        check('start at Sun-Earth L2: there, the point the target, in its own frame (v167.80: a Lagrange point\'s sphere)', s[0] < 500 and s[1] == 'Sun–Earth L2' and s[2] == 'Sun–Earth L2', s)
        await warp(pg, 86400, 8000)
        for _ in range(20):
            if await pg.evaluate('flightTime * UNIT_S / 86400') > 4.2: break
            await pg.wait_for_timeout(1000)
        s = await pg.evaluate(f"[{DL}(2, 2), flightTime * UNIT_S / 86400]")   # (v167.80: on until 4 days, however slow the headless frames)
        check('at L2 for days: still within 30,000 km of it', s[0] < 30000 and s[1] > 4, s)
        # L4
        await launch(pg, 'pll:2:4'); await warp(pg, 30 * 86400, 8000); s = await pg.evaluate(f"[{DL}(2, 4), flightTime * UNIT_S / 86400]")
        check('at Sun-Earth L4 for months: stays near it (within 0.03 AU)', s[0] < 0.03 * 1.496e8 and s[1] > 60, s)
        # Earth-Moon L1
        await launch(pg, 'pll:8:1'); s = await pg.evaluate(f"[{DL}(8, 1), bodyName(FR.k), traj.s.lpK]")
        check('start at Earth-Moon L1: in its own frame (v167.80: its sphere, ~31,000 km, inside the Moon\'s, the smaller wins)', s[0] < 200 and s[1] == 'Earth–Moon L1', s)
        await warp(pg, 3600, 6000); s = await pg.evaluate(f"[{DL}(8, 1), flightTime * UNIT_S / 3600]")
        check('at Earth-Moon L1 for hours: within 3,000 km', s[0] < 3000 and s[1] > 2, s)
        # orbits
        await launch(pg, 'pld:2'); s = await pg.evaluate("[Math.hypot(...traj.s.lp.slice(0, 3)) / AU_U() * AU_KM, plPeriod(traj.s) * UNIT_S / 3600]")
        check('geostationary: 42,164 km, once round in 23.93 h', abs(s[0] - 42164) < 5 and abs(s[1] - 23.934) < 0.01, s)
        SUB = """(() => { const q = PLF.list.find(q => q.p.name === 'Earth'), B = plTexAxes('Earth'), v = q.D.map(x => -x), n = Math.hypot(...v), u = v.map(x => x / n), dot = (a, b) => a[0]*b[0]+a[1]*b[1]+a[2]*b[2];
          return [Math.asin(dot(u, B[2])) * 180 / Math.PI, Math.atan2(dot(u, B[1]), dot(u, B[0])) * 180 / Math.PI]; })()"""
        await pg.wait_for_timeout(1000); g0 = await pg.evaluate(SUB); await warp(pg, 3600, 6000); g1 = await pg.evaluate(SUB)
        check('geostationary (v167.44): over 0 N 0 E, and still there hours later (eastward with the Earth)', all(abs(x) < 0.3 for x in g0 + g1), [g0, g1])
        await launch(pg, 'earth'); a0 = await pg.evaluate(SUB); await warp(pg, 60, 3000); a1 = await pg.evaluate(SUB)
        check('LEO goes eastward (prograde) over the turning Earth', 0 < ((a1[1] - a0[1]) % 360) < 180, [a0, a1])
        await launch(pg, 'pl:5'); s1 = await pg.evaluate("Math.hypot(...traj.s.lp.slice(0, 3)) / AU_U() * AU_KM")
        await launch(pg, 'pld:5'); s2 = await pg.evaluate("[Math.hypot(...traj.s.lp.slice(0, 3)) / AU_U() * AU_KM, bodyName(FR.k)]")
        check('Saturn: the default orbit 3 radii out (174,700 km), the distant one 20 radii', abs(s1 - 3 * 58232) < 50 and abs(s2[0] - 20 * 58232) < 300 and s2[1] == 'Saturn', [s1, s2])
        # menu
        await pg.evaluate("openMenu(); openStartSub('ss'); lpList.querySelector('[data-pl=\"2\"]').click()"); await pg.wait_for_timeout(400)
        t = await pg.evaluate("[...lpList.querySelectorAll('[data-lp]')].map(b => b.dataset.lp)")
        check('menu: the Earth\'s own menu: LEO, geostationary, L1-L5', t == ['earth', 'pld:2', 'pll:2:1', 'pll:2:2', 'pll:2:3', 'pll:2:4', 'pll:2:5'], t)
        await pg.evaluate("closeStartSub(); closeStartSub(); selectLP('earth'); launch()"); await pg.wait_for_function(LAUNCHED, timeout=180000)
        # Find and targeting
        t = await pg.evaluate("(() => { const e = plFindEntries().find(e => e.name === 'Sun–Earth L2'); return [!!e, JSON.stringify(pllFact(e))]; })()")
        check('Find: Sun-Earth L2, its factfile (unstable, JWST)', t[0] and 'JWST' in t[1] and 'unstable' in t[1], t[1][:120])
        t = await pg.evaluate("(() => { setTarget(pllBody(2, 2), true); const q = new Float64Array(6); bodyAtRotNow(targetBody, q); return [bodyName(targetBody), Math.hypot(q[0] - ship.x, q[1] - ship.y, q[2] - ship.z) / AU_U() * AU_KM]; })()")
        check('Sun-Earth L2 as the target from LEO: ~1.5 million km away', t[0] == 'Sun–Earth L2' and 1.4e6 < t[1] < 1.6e6, t)
        await pg.evaluate("setTarget(targetBody)")
        # the SAS's roll, in LEO (v167.80: it ran at L2, whose start is now in L2's own frame, where 'prograde' is relative to the point)
        await launch(pg, 'earth'); await pg.evaluate("setView('pilot'); setSas('pro')"); await pg.wait_for_timeout(3000); await warp(pg, 3600, 1500)   # (v167.46: the start is on Centre now)
        R = "(() => { const q = PLF.list.find(q => q.p.name === 'Earth'), D = q.D, n = Math.hypot(...D); return [sasMode, sasLock, (D[0] * ship.ux + D[1] * ship.uy + D[2] * ship.uz) / n]; })()"
        a = await pg.evaluate(R); await pg.keyboard.down('e'); await pg.wait_for_timeout(2500); await pg.keyboard.up('e'); await pg.wait_for_timeout(5000); b2 = await pg.evaluate(R); await pg.wait_for_timeout(2000); c = await pg.evaluate(R)
        check('prograde held (locked) at 1 h/s; rolled by hand the roll stays where it was left', a[1] and b2[1] and abs(b2[2] - a[2]) > 0.05 and abs(c[2] - b2[2]) < 0.02, [a, b2, c])
        check('no page errors', not errs, errs[:3])
        await b.close()
    print(f'{sum(res)}/{len(res)} passed'); return all(res)
import sys; sys.exit(0 if asyncio.run(main()) else 1)
