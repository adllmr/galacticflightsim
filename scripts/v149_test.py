"""v149: the map's fixed axes (the Sun on the left, +x to the left and +y up; in the Sgr A* frame x through the Sun's position today
whatever the frames switched through, in the bar frame the bar along x; the launch menu the same), the coordinate button (cylindrical,
spherical, Cartesian; r left of |v|) and the readout's fixed width, the factfile (the engine's orbit from now with its next pericentre
and apocentre, no eccentricity; thumbnails for S stars, Sgr A*, Lagrange points, streams; a multiple system's own orbits), the S stars
among the stars, the (L_z, E) panel's burn (km/s to velocity units), and the planner near Sgr A* (an eccentric orbit's period, and a
projected orbit ending at capture)."""
import asyncio, sys, math
from playwright.async_api import async_playwright
PLUNGE = """(() => { const Ra = 0.2e-3 / KPC, rp = 5 * MW_RS, rs = MW_RS, M = MW.Mbh, x = 0, y = -Ra;
  const h2 = 2 * (M / Ra - M / rp + phiMW(0, -rp, a, 0, false) - phiMW(0, -Ra, a, 0, false)) / ((Ra - rs) / Ra ** 3 - (rp - rs) / rp ** 3), v = Math.sqrt(h2) * (Ra - rs) / (Ra * Ra);
  Object.assign(ship, { x, y, z: 0, vx: v + Omega * y, vy: -Omega * x, vz: 0 }); pathDirty = true; })()"""
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=['--use-gl=swiftshader']); pg = await b.new_page(viewport={'width': 1440, 'height': 900}); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        res = []
        def check(name, ok, info=''): res.append(bool(ok)); print(('PASS ' if ok else 'FAIL ') + name, info, flush=True)
        await pg.goto('http://localhost:8765/index.html'); await pg.wait_for_timeout(1500)
        SUN = "(() => { const s = sunPos(), [x, y] = toScreen(s.x, s.y, theta); return [x - cx, y - cy]; })()"
        r = await pg.evaluate(SUN)
        check('launch menu: the Sun on the left, on the x-axis', r[0] < -50 and abs(r[1]) < 1, r)
        await pg.click('#launchBtn'); await pg.wait_for_timeout(1000); await pg.evaluate("setView('map')")
        r = await pg.evaluate(SUN); check('Sgr A* frame at launch: the Sun\'s start on the left, on the x-axis', r[0] < -50 and abs(r[1]) < 1, r)
        await pg.evaluate("setWarp(WARP_LEVELS.indexOf(1e6*YR))"); await pg.wait_for_timeout(2000); await pg.evaluate("setWarp(WARP_LEVELS.indexOf(1))")
        r = await pg.evaluate("(() => { const th = barAng(SAT_CFG, flightTime), c = Math.cos(th), s = Math.sin(th), p = sunPos(), xi = c * p.x - s * p.y, yi = s * p.x + c * p.y; return [flightTime * MYR, theta - (barAng(SAT_CFG, flightTime) - sunPhi0() + Math.PI), toScreen(ship.x, ship.y, theta)[1] - cy]; })()")
        check('later: the axes fixed in space (theta = bar angle - the Sun\'s start angle + 180 deg); the ship, ahead of its start, above the axis (clockwise from the north)', abs(r[1]) < 1e-9 and r[2] < -1, r)
        th0 = await pg.evaluate("theta")
        await pg.evaluate("frameCheckbox.checked = true; frameCheckbox.dispatchEvent(new Event('change'))"); await pg.wait_for_timeout(300)
        r = await pg.evaluate("[theta, (() => { const [x, y] = toScreen(LPs.L1.x, LPs.L1.y, theta); return [x - cx, y - cy]; })()]")
        check('bar frame: the bar along x (L1 on the axis)', abs(r[0] - math.pi) < 1e-9 and abs(r[1][1]) < 1, r)
        await pg.evaluate("frameCheckbox.checked = false; frameCheckbox.dispatchEvent(new Event('change'))"); await pg.wait_for_timeout(300)
        th1 = await pg.evaluate("theta")
        check('back to Sgr A*: the same axes as before the switch', abs(th1 - th0) < 1e-3, [th0, th1])
        # coordinates
        out = {}
        for c in ['cyl', 'sph', 'cart']:
            await pg.evaluate(f"setCoords('{c}')"); await pg.wait_for_timeout(250)
            out[c] = await pg.evaluate("[[...$('readout').querySelectorAll('.k')].slice(0, 8).map(e => e.textContent), $('readout').getBoundingClientRect().width, $('coordBtn').textContent]")
        check('coordinates: cylindrical, spherical, Cartesian; positions left, r (or R) before |v|', out['cyl'][0] == ['R', 'vR', 'φ', 'vφ', 'z', 'vz', 'r', '|v|'] and out['sph'][0] == ['r', 'vr', 'θ', 'vθ', 'φ', 'vφ', 'R', '|v|'] and out['cart'][0] == ['x', 'vx', 'y', 'vy', 'z', 'vz', 'r', '|v|'], out)
        check('the readout\'s width fixed (276 px in every system)', all(abs(v[1] - 276) < 1 for v in out.values()), [v[1] for v in out.values()])
        await pg.evaluate("setCoords('cyl')")
        r = await pg.evaluate("(() => { const j = starObjs().findIndex(o => o.name === 'HDE 226868 (Cygnus X-1 supergiant)'); const w0 = [$('frameBtn').getBoundingClientRect().width, $('readout').getBoundingClientRect().width]; setFrame(SAT_CFG.sun + 1 + j); readoutTime = 0; return w0; })()")
        await pg.wait_for_timeout(400)
        r2 = await pg.evaluate("[$('frameBtn').getBoundingClientRect().width, $('readout').getBoundingClientRect().width, $('frameBtn').title]")
        check('frame button and readout: the same widths with a long frame name (cut, in full on hover)', abs(r[0] - r2[0]) < 0.5 and abs(r[1] - r2[1]) < 0.5 and 'Cygnus X-1 supergiant' in r2[2], [r, r2])
        await pg.evaluate("setFrame(-1, true)")
        # factfile
        await pg.evaluate("openFind()")
        r = await pg.evaluate("[findDB().find(e => e.name === 'S2').cat, findDB().find(e => e.kind === 'sgra').cat, $('findCats').getBoundingClientRect().height]")
        check('S stars among the stars (Sgr A* a black hole); the categories on one line, no scrolling', r[0] == 'sr' and r[1] == 'bh' and r[2] < 40, r)
        await pg.evaluate("findSelect(findDB().find(e => e.kind === 'body' && e.k === SAT_DATA.findIndex(o => o.name === 'NGC 104')))")
        await pg.wait_for_function("GORB.cache.has(SAT_DATA.findIndex(o => o.name === 'NGC 104') + '|' + satVer)", timeout=60000); await pg.evaluate("renderFact()")
        r = await pg.evaluate("[findFact.textContent, findFact.querySelectorAll('canvas.ff-thumb').length]")
        check('a cluster: next pericentre and apocentre, no eccentricity, no note under the thumbnail', 'Next pericentre' in r[0] and 'Next apocentre' in r[0] and 'Eccentricity' not in r[0] and 'potential' not in r[0] and r[1] == 1, r[0][-260:])
        for nm, js, n in [('S2', "findDB().find(e => e.name === 'S2')", 1), ('Sgr A*', "findDB().find(e => e.kind === 'sgra')", 1), ('L4', "findDB().find(e => e.name === 'L4')", 1), ('GD-1', "findDB().find(e => e.name === 'GD-1')", 1)]:
            await pg.evaluate(f"findSelect({js})"); await pg.wait_for_timeout(200)
            r = await pg.evaluate("[findFact.querySelectorAll('canvas.ff-thumb').length, [...findFact.querySelectorAll('canvas.ff-thumb')].every(c => c.height > 50)]")
            check(f'{nm}: a thumbnail', r[0] == n and r[1], r)
        await pg.evaluate("{ const e = findDB().find(e => e.name === 'α Centauri'); FIND.sys = e.sys; findSelect({ ...starEntry(e.k), name: 'α Centauri (centre of mass)', sys: undefined }); }")
        await pg.wait_for_function("GORB.cache.has((SAT_CFG.sun + 1 + starObjs().findIndex(o => o.name === 'α Centauri')) + '|' + satVer)", timeout=60000); await pg.evaluate("renderFact()")
        r = await pg.evaluate("[findFact.querySelectorAll('canvas.ff-thumb').length, [...findFact.querySelectorAll('.ff-ttl')].map(e => e.textContent)]")
        check('α Centauri: its Galactic orbit and its two levels, face-on', r[0] == 3 and len(r[1]) == 2 and 'Proxima' in r[1][0] and 'face-on' in r[1][1], r)
        await pg.evaluate('closeFind()')
        # the (L_z, E) panel's burn: km/s to velocity units
        r = await pg.evaluate("(() => { nodeEnsure(); node.dv = [10, 0, 0]; const ux = ship.vx - Omega * ship.y, uy = ship.vy + Omega * ship.x, n = Math.hypot(ux, uy); setNose([ux / n, uy / n, 0]); const s = elzShip(); nodeClear(); return [s.dE, (n * 10 / KMS + 0.5 * (10 / KMS) ** 2) * ELZ_E]; })()")
        check('E-L_z: a 10 km/s prograde burn: dE = u dv (+ dv^2 / 2), not 245 times that', abs(r[0] - r[1]) < 0.02 * r[1], r)
        # the planner near Sgr A*
        await pg.evaluate("openMenu(); selectLP('sgraEcc'); launch()"); await pg.wait_for_timeout(1500)
        await pg.evaluate(PLUNGE); await pg.wait_for_timeout(100)
        r = await pg.evaluate("galPeriod(trajState()) * MYR * 1e6")
        check('0.2 pc to 5 r_s: its period 1,400-1,450 years (Kepler: 1,428; before, the circular period at its apocentre, 4,024)', 1400 < r < 1450, r)
        await pg.wait_for_function("!pathInFlight && !pathDirty", timeout=60000)
        await pg.click('#nodeBtn'); await pg.wait_for_timeout(300)
        lat = []
        for dv in ['1', '-2']:
            await pg.fill('#nodeV0', dv); await pg.evaluate("document.activeElement.blur()")
            t0 = await pg.evaluate("performance.now()"); await pg.wait_for_timeout(50)
            await pg.wait_for_function("!pathInFlight && !pathDirty", timeout=120000, polling=50)
            lat.append([dv, round(await pg.evaluate("performance.now()") - t0), await pg.evaluate("[path.count, Math.hypot(path.x[path.count - 1], path.y[path.count - 1], path.z[path.count - 1]) / MW_RS]")])
        check('planner there: +1 km/s answered within 8 s (was 11)', lat[0][1] < 8000, lat)
        check('-2 km/s (into the hole): the projected orbit ends at capture, within 3 s (was 4 minutes)', lat[1][1] < 3000 and lat[1][2][1] < 1.5 and lat[1][2][0] < 20000, lat)
        r = await pg.evaluate("(async () => { selectLP('sun'); openMenu(); launch(); await new Promise(r => setTimeout(r, 300)); return [galPeriod(trajState()) * MYR, 2 * Math.PI * Math.hypot(ship.x, ship.y) / Math.hypot(ship.vx - Omega * ship.y, ship.vy + Omega * ship.x) * MYR]; })()")
        check('the Sun: its period about once round (the azimuthal period, within 10% of the circular one)', abs(r[0] / r[1] - 1) < 0.1, r)
        check('no page errors', not errs, errs[:3])
        await b.close(); print(f'{sum(res)}/{len(res)} passed'); sys.exit(0 if all(res) else 1)
asyncio.run(main())
