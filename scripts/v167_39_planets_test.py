"""v167.39: the planets. The Solar System's eight on JPL's approximate orbits for the date flown (checked against astropy's ephemeris,
get_body, for 27 Nov 2026 11:00 UTC: geocentric RA, Dec and distance), and the exoplanets of the game's stars (NASA Exoplanet Archive,
27 Nov 2026) on Kepler orbits round them: positions finite, Earth's where earthPosAt puts it, a transiting planet between its star and the
Sun at its time of transit, a planet as a target (the bodies' description in the physics the same as the drawing's) and as a frame, Find's
Planets and their factfiles, Saturn drawn as a disc close up, the help's Planets page."""
import asyncio, math
from playwright.async_api import async_playwright
LAUNCHED = "!menuOpen() && !pathInFlight && path.count > 0"
REF = {'Mercury': (224.768, -14.976, 1.1502), 'Venus': (204.268, -9.09, 0.4031), 'Mars': (153.087, 13.474, 1.2084), 'Jupiter': (148.761, 13.508, 5.0877),
       'Saturn': (8.12, 0.672, 8.8452), 'Uranus': (61.229, 20.654, 18.4438), 'Neptune': (1.754, -0.767, 29.4245)}
res = []
def check(name, ok, info=''): res.append(ok); print(('PASS ' if ok else 'FAIL ') + name, info, flush=True)
GEO = """(() => { launchMs = 1795777200000; const L = plList(), E = [0,0,0]; earthPosAt(flightTime, E);
  const { x, y } = sunPos(), R = Math.hypot(x, y), sx = x / R, sy = y / R, out = {};
  for (const p of L.slice(0, 8)) { const P = [0,0,0]; plPosRot(p, flightTime, P); const q = [P[0]-E[0], P[1]-E[1], P[2]-E[2]], g = [-(q[0]*sx + q[1]*sy), -q[0]*sy + q[1]*sx, q[2]];
    const eq = [0,1,2].map(c => EQ2GAL[0][c]*g[0] + EQ2GAL[1][c]*g[1] + EQ2GAL[2][c]*g[2]), n = Math.hypot(...eq);
    out[p.name] = [Math.atan2(eq[1], eq[0])*180/Math.PI, Math.asin(eq[2]/n)*180/Math.PI, n / AU_U()]; }
  return out; })()"""
GO = """((name, dist, side) => { const L = plList(), p = L.find(q => q.name === name), P = [0,0,0]; plPosRot(p, flightTime, P); const S = PL_H6.slice(0, 3), au = AU_U();
  const u = [S[0]-P[0], S[1]-P[1], S[2]-P[2]], n = Math.hypot(...u), v = u.map(c => c / n), w = [-v[1], v[0], 0], wn = Math.hypot(...w) || 1, o = [0,1,2].map(c => v[c] + side * w[c] / wn), on = Math.hypot(...o);
  ship.x = P[0] + dist * au * o[0] / on; ship.y = P[1] + dist * au * o[1] / on; ship.z = P[2] + dist * au * o[2] / on; setNose([P[0]-ship.x, P[1]-ship.y, P[2]-ship.z]); dirtyPath(); })"""
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(); pg = await b.new_page(viewport={'width': 900, 'height': 600}); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)[:300]))
        await pg.goto('http://localhost:8765/index.html'); await pg.wait_for_timeout(1500)
        await pg.evaluate("openMenu(); selectLP('sunorb'); launch()"); await pg.wait_for_function(LAUNCHED, timeout=180000)
        n = await pg.evaluate("[plList().length, plList().filter(p => p.ss && !p.moon).length, plList().hosts.size, plList().every(p => { const P = [0,0,0]; plPosRot(p, flightTime, P); return P.every(isFinite); })]")
        check('8 planets of the Sun and over 350 exoplanets round over 200 stars, every position finite', n[1] == 8 and n[0] > 358 and n[2] > 200 and n[3], n)
        geo = await pg.evaluate(GEO); worst = 0; info = {}
        for k, (ra, de, d) in REF.items():
            g = geo[k]; dra = ((g[0] - ra + 180) % 360 - 180) * math.cos(math.radians(de)); sep = math.hypot(dra, g[1] - de); worst = max(worst, sep); info[k] = round(sep, 3)
            if abs(g[2] - d) > 0.002 * d: worst = 99
        check('seen from Earth on 27 Nov 2026 11:00 UTC: within 0.1 deg of astropy (JPL table 1 is good to ~4 arcmin for Saturn), distances within 0.2%', worst < 0.1, info)
        e = await pg.evaluate("(() => { const P = [0,0,0], E = [0,0,0]; plPosRot(plList().find(p => p.name === 'Earth'), flightTime, P); earthPosAt(flightTime, E); return Math.hypot(P[0]-E[0], P[1]-E[1], P[2]-E[2]) / AU_U() * AU_KM; })()")
        check("Earth the planet is where earthPosAt (the start, the laser sail's array) puts it", e < 1, round(e, 3))
        tr = await pg.evaluate("""(() => { const p = plList().find(q => q.name === 'GJ 1214 b'), o = new Float64Array(6), d = p.d; plOffset(d, d.ms0e + 5 * d.nd ** -1 * 2 * Math.PI * 864e5, o);
          const row = STAR_DATA[EXO_DATA.find(x => x[0] === 'GJ 1214 b')[1]], A = plAxes(), dg = Math.hypot(row[1], row[2], row[3]), u = A.g2s([row[1]/dg, row[2]/dg, row[3]/dg]);
          return -(o[0]*u[0] + o[1]*u[1] + o[2]*u[2]) / Math.hypot(o[0], o[1], o[2]); })()""")
        check('a transiting planet (GJ 1214 b), five periods after its time of transit: between its star and the Sun', tr > 0.995, tr)
        await pg.evaluate("setTarget(plBody(plList().find(q => q.name === 'Jupiter').i), true)"); await pg.wait_for_timeout(5000)
        c = await pg.evaluate("(() => { const k = targetBody, p = plList()[plIdx(k)], A = new Float64Array(6), B = [0,0,0]; bodyAtRotNow(k, A); plPosRot(p, flightTime, B); return [bodyName(k), Math.hypot(A[0]-B[0], A[1]-B[1], A[2]-B[2]) / AU_U() * AU_KM, path.count]; })()")
        check('Jupiter as the target: its body in the physics where it is drawn (< 1 km), the orbit projected', c[0] == 'Jupiter' and c[1] < 1 and c[2] > 0, c)
        await pg.evaluate("setFrame(plBody(plList().find(q => q.name === 'Mars').i))"); await pg.wait_for_timeout(5000)
        f = await pg.evaluate("[bodyName(FR.k), path.count, FR.D.every(isFinite)]")
        check('Mars as the frame', f[0] == 'Mars' and f[1] > 0 and f[2], f)
        await pg.evaluate("setFrame(SAT_CFG.sun); setTarget(targetBody)")
        await pg.evaluate("openFind(); FIND.cat = 'pl'; findRender(); findSelect(findDB().find(e => e.name === 'Saturn'))"); await pg.wait_for_timeout(400)
        fs = await pg.evaluate("[findDB().filter(e => e.cat === 'pl' && isPlBody(e.k)).length, plList().length, findFact.innerText]")
        check("Find: a Planets category with every planet; Saturn's factfile", fs[0] == fs[1] and 'ORBIT ROUND THE SUN' in fs[2].upper() and '58,232 km' in fs[2], fs[:2])
        await pg.evaluate("findSelect(findDB().find(e => e.name === 'Proxima Cen b'))"); await pg.wait_for_timeout(300)
        fx = await pg.evaluate("findFact.innerText")
        check("an exoplanet's factfile: its star, the archive, the estimates marked", 'proxima centauri' in fx.lower() and 'nasa exoplanet archive' in fx.lower() and 'est.' in fx and 'minimum mass' in fx.lower(), fx[:120].replace('\n', ' | '))
        await pg.evaluate("findSelect(findDB().find(e => e.name === 'Sun'))"); await pg.wait_for_timeout(300)
        check("the Sun's factfile lists its planets", 'Mercury, Venus, Earth' in await pg.evaluate("findFact.innerText"))
        # (v167.70: launched afresh first: GEO pinned the date (launchMs) for the comparison with astropy, but the physics' planets stayed on
        # the launch's date, ~3 days (2.5 million km of Saturn's orbit) apart, and the maps now place things from the ship's own state)
        await pg.evaluate("closeFind(); openMenu(); selectLP('sunorb'); launch()"); await pg.wait_for_function(LAUNCHED, timeout=180000); await pg.wait_for_timeout(1000)
        await pg.evaluate("setView('pilot'); setSas('off')"); await pg.evaluate(GO + "('Saturn', 0.006, 0.2)"); await pg.wait_for_timeout(2500)
        px = await pg.evaluate("(() => { const c = document.querySelector('canvas'), g = c.getContext('2d'); let best = [0, 0, 0, 0]; for (let dy = 8; dy <= 30; dy += 2) for (const dx of [-12, 0, 12]) { const x = Array.from(g.getImageData(Math.round(c.width / 2 + dx * dpr), Math.round(c.height / 2 - dy * dpr), 1, 1).data); if (x[0] > 120 && x[1] > 105 && x[2] > 60) return x; if (x[0] > best[0]) best = x; } return best; })()")   # (v167.40: the frame's centre marker crosses the disc: any of a few pixels)
        check("Saturn from 900,000 km: a disc at the view's centre (its sunlit colour, just above the boresight)", px[0] > 120 and px[1] > 105 and px[2] > 60, px)
        await pg.evaluate("openHelp('planets')"); await pg.wait_for_timeout(500)
        h = await pg.evaluate("[document.querySelector('#helpBody section[data-tab=\"planets\"]').hidden, (document.querySelector('#helpBody section[data-tab=\"planets\"] img') || {}).naturalWidth || 0]")
        check("the help's Planets page, with its picture", h[0] is False and h[1] > 100, h)
        check('no page errors', not errs, errs[:3])
        await b.close()
    print(f'{sum(res)}/{len(res)} passed')
asyncio.run(main())
