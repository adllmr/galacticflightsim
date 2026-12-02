"""v167.40: orbiting the planets. Every planet (the Sun's eight, the Moon, the exoplanets) pulls the ship; within its sphere of
influence the ship is flown in the planet's own frame (lpK, lp), on Kepler rails when quiet. Checks: the low Earth orbit start (400 km,
7.67 km/s, 92.4 min) holding its height at high warp; escaping the Earth into the Sun's frame; a suborbital path crashing (the flight lost,
"crashed into Earth"); a ship 30,000 km from the Moon switching to the Moon's frame and staying bound; the Moon and Saturn starts;
the Gaia start against JPL Horizons (two reference vectors); the launch menu's Planets list, search and cards; Find's Moon and its
factfile; the help's mentions; no page errors."""
import asyncio, json, math
from playwright.async_api import async_playwright
LAUNCHED = "!menuOpen() && !pathInFlight && path.count > 0"
res = []
def check(name, ok, info=''): res.append(ok); print(('PASS ' if ok else 'FAIL ') + name, info, flush=True)
ST = """(() => { const T = traj.s, km = (x) => x / AU_U() * AU_KM; return { lpK: T.lpK, who: T.lpK >= 0 ? plList()[T.lpK].name : '', r: T.lp ? km(Math.hypot(T.lp[0], T.lp[1], T.lp[2])) : null,
  v: T.lp ? Math.hypot(T.lp[3], T.lp[4], T.lp[5]) * KMS : null, h: flightTime * UNIT_S / 3600, frame: bodyName(FR.k), lost: shipLost, ro: readoutEl ? readoutEl.textContent : '' }; })()"""
SETV = """((f) => { const T = traj.s; for (let c = 3; c < 6; c++) T.lp[c] *= f; T.gOK = false; traj.rail = false; traj.railAt = 0; dirtyPath(); })"""
async def launch(pg, lp):
    await pg.evaluate(f"openMenu(); selectLP('{lp}'); launch()"); await pg.wait_for_function(LAUNCHED, timeout=180000)
async def warp(pg, secs, wait):
    await pg.evaluate(f"setWarp(WARP_LEVELS.findIndex(v => v >= {secs}))"); await pg.wait_for_timeout(wait)
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(); pg = await b.new_page(viewport={'width': 1200, 'height': 760}); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)[:300]))
        await pg.goto('http://localhost:8765/index.html'); await pg.wait_for_timeout(1500)
        await pg.evaluate("window.readoutEl = document.getElementById('readout')")
        # low Earth orbit
        await launch(pg, 'earth')
        s = await pg.evaluate(ST); per = await pg.evaluate("plPeriod(traj.s) * UNIT_S / 60")
        check('LEO start: in the Earth\'s frame, 400 km up at 7.67 km/s, once round in 92.4 min', s['who'] == 'Earth' and s['frame'] == 'Earth' and abs(s['r'] - 6771) < 2 and abs(s['v'] - 7.673) < 0.01 and abs(per - 92.4) < 0.3, (s['r'], s['v'], per))
        await pg.evaluate("setView('pilot')"); await pg.wait_for_timeout(4000)
        o = await pg.evaluate("(() => { occBuild(pilotFocal(), null); const q = PLF.list.find(q => q.p.name === 'Earth'), d = [q.P[0] - ship.x, q.P[1] - ship.y, q.P[2] - ship.z], n = Math.hypot(...d), u = d.map(x => x / n); return [occHidden(u, 1e6 * n), occHidden(u.map(x => -x), 1e6 * n)]; })()")
        check('the Earth hides what is behind it (markers), not what is the other way', o == [True, False], o)
        t = await pg.evaluate("(() => { const P = frameShipPos(), r = Math.hypot(P.x, P.y, P.z); return [(ship.ux * P.x + ship.uy * P.y + ship.uz * P.z) / r, (ship.fx * P.x + ship.fy * P.y + ship.fz * P.z) / r]; })()")
        check('LEO: prograde with the roof away from the Earth at the start (its horizon level; v167.50: again)', t[0] > 0.99 and abs(t[1]) < 0.02, t)
        await warp(pg, 3600, 6000); s = await pg.evaluate(ST)
        t = await pg.evaluate("(() => { const P = frameShipPos(), r = Math.hypot(P.x, P.y, P.z); return [sasLock, (ship.ux * P.x + ship.uy * P.y + ship.uz * P.z) / r, (ship.fx * P.x + ship.fy * P.y + ship.fz * P.z) / r]; })()")
        check('LEO at 1 h/s: the SAS holds prograde exactly (locked), the roll kept (roof still away from the Earth)', t[0] and t[1] > 0.99 and abs(t[2]) < 0.02, t)
        check('LEO at 1 h/s for some hours: still round the Earth, height kept within 30 km', s['who'] == 'Earth' and abs(s['r'] - 6771) < 30 and not s['lost'] and s['h'] > 2, (round(s['r']), round(s['h'], 1)))
        # escape: 11.5 km/s (above the 10.9 km/s escape speed at 400 km)
        await warp(pg, 1, 500); await pg.evaluate(SETV + "(1.5)"); await warp(pg, 86400, 12000); s = await pg.evaluate(ST)
        check('11.5 km/s in LEO: the ship leaves the Earth, into the Sun\'s frame', s['lpK'] in (None, -1) and s['frame'] == 'Sun' and not s['lost'], (s['lpK'], s['frame'], round(s['h'])))
        # suborbital: crash
        await launch(pg, 'earth'); await pg.evaluate(SETV + "(0.7)"); await warp(pg, 60, 15000); s = await pg.evaluate(ST)
        check('5.4 km/s in LEO: the ship hits the ground, the flight is over, "crashed into Earth"', s['lost'] and 'crashed into Earth' in s['ro'], (s['lost'], s['ro'][-60:]))
        # near the Moon
        await launch(pg, 'earth')
        await pg.evaluate("""(() => { const T = traj.s, iM = plList().findIndex(p => p.moon), iE = plList().findIndex(p => p.name === 'Earth'), oE = plOff(iE, T.t, new Float64Array(6)), oM = plOff(iM, T.t, new Float64Array(6)), D = [0,1,2].map(c => oM[c] - oE[c]), V = [0,1,2].map(c => oM[3 + c] - oE[3 + c]);
          const dn = Math.hypot(...D), u = D.map(x => x / dn), r = 30000 / AU_KM * AU_U(), vc = Math.sqrt(PL_PHYS.L[iM].mu / r);
          const n = [V[1] * u[2] - V[2] * u[1], V[2] * u[0] - V[0] * u[2], V[0] * u[1] - V[1] * u[0]], nn = Math.hypot(...n), w = [n[1] * u[2] - n[2] * u[1], n[2] * u[0] - n[0] * u[2], n[0] * u[1] - n[1] * u[0]].map(x => x / nn);
          T.lp = [D[0] + r * u[0], D[1] + r * u[1], D[2] + r * u[2], V[0] + vc * w[0], V[1] + vc * w[1], V[2] + vc * w[2]]; T.gOK = false; traj.rail = false; traj.railAt = 0; dirtyPath(); })()""")
        await warp(pg, 3600, 12000); s = await pg.evaluate(ST)
        check('30,000 km from the Moon: switched into the Moon\'s frame', s['who'] == 'Moon' and s['frame'] == 'Moon', (s['who'], s['frame'], round(s['r'])))
        await warp(pg, 86400, 6000); s = await pg.evaluate(ST); ap = await pg.evaluate("(() => { const a = nextApsides(), km = (x) => x / AU_U() * AU_KM; return [a.peri && km(a.peri.r), a.apo && km(a.apo.r)]; })()")
        check('round the Moon for days: still bound (20,000-40,000 km), its pericentre and apocentre sensible', s['who'] == 'Moon' and 20000 < s['r'] < 40000 and s['h'] > 48 and ap[0] and ap[1] and ap[1] - ap[0] > 500, (round(s['r']), round(s['h']), ap))
        # the Moon's own start, and Saturn's
        await launch(pg, 'pl:8'); s = await pg.evaluate(ST)
        check('Moon start: 100 km up (1,837 km), 1.63 km/s', s['who'] == 'Moon' and abs(s['r'] - 1837.4) < 2 and abs(s['v'] - 1.633) < 0.01, (s['r'], s['v']))
        await warp(pg, 3600, 6000); s = await pg.evaluate(ST)
        check('Moon start after hours: still in orbit, not crashed', s['who'] == 'Moon' and not s['lost'] and 1780 < s['r'] < 1950, (round(s['r']), round(s['h'], 1)))
        await launch(pg, 'pl:5'); s = await pg.evaluate(ST)
        check('Saturn start: round Saturn, 3 radii out (v167.42: the giants further out, to see them whole)', s['who'] == 'Saturn' and abs(s['r'] - 174696) < 20, round(s['r']))
        # Gaia against Horizons
        ref = json.load(open('scripts/planets/data/gaia_horizons.json'))['ref']
        errs_km = []
        for r in ref:
            g = await pg.evaluate(f"(() => {{ const k = gaiaHelio(({r[0]} - 2440587.5) * 864e5); return k.p; }})()")
            errs_km.append(math.dist(g, r[1:4]) * 149597870.7)
        check('Gaia\'s place against JPL Horizons\' reference vectors: within 1,000 km', all(e < 1000 for e in errs_km), [round(e) for e in errs_km])
        await launch(pg, 'gaia'); s = await pg.evaluate(ST); g = await pg.evaluate("(() => { const o = gaiaState().orbit; return [o.r, o.dE * AU_KM / 1e6]; })()")
        check('Gaia start: in the Sun\'s frame, ~1 AU from the Sun, tens of millions of km from the Earth', s['frame'] == 'Sun' and s['lpK'] in (None, -1) and 0.9 < g[0] < 1.2 and 10 < g[1] < 400, g)
        # the launch menu
        await pg.evaluate("openMenu()"); await pg.wait_for_timeout(500)
        t = await pg.evaluate("[[...lpList.querySelectorAll('[data-cat=ss]')].map(b => b.textContent).join(''), !!lpList.querySelector('[data-cat=pl]'), !!lpList.querySelector('.lp[data-lp=earth]')]")
        check('menu: a Solar System category (no Planets category; low Earth orbit inside it)', 'Solar System' in t[0] and not t[1] and not t[2], t)
        await pg.evaluate("openStartSub('ss')"); await pg.wait_for_timeout(400)
        t = await pg.evaluate("[...lpList.querySelectorAll('[data-lp], [data-pl]')].slice(0, 7).map(b => (b.dataset.lp || 'pl' + b.dataset.pl) + '=' + b.querySelector('.nm').textContent)")
        check('menu: the Solar System: Gaia, then the planets (each its own menu, LEO in the Earth\'s: v167.77) with the Moon after the Earth', t[:5] == ['gaia=Gaia’s current location', 'pl0=Mercury ›', 'pl1=Venus ›', 'pl2=Earth ›', 'pl8=Moon ›'], t)
        await pg.evaluate("closeStartSub(); openStartSub('sr'); const s = lpList.querySelector('input[type=search]'); s.value = 'proxima cen b'; s.dispatchEvent(new Event('input'))"); await pg.wait_for_timeout(400)
        t = await pg.evaluate("[...lpList.querySelectorAll('[data-sys]')].map(b => b.textContent)")
        check('menu: Stars, searching a planet\'s name finds its star, a system to open', len(t) >= 1 and 'Proxima' in t[0] and 'planet' in t[0], t[:2])
        await pg.evaluate("lpList.querySelector('[data-sys]').click()"); await pg.wait_for_timeout(400)
        t = await pg.evaluate("[...lpList.querySelectorAll('[data-lp]')].map(b => b.dataset.lp + '=' + b.querySelector('.nm').textContent)")
        t2 = await pg.evaluate("[...lpList.querySelectorAll('[data-pl]')].map(b => b.querySelector('.nm').textContent)")
        check('menu: the star\'s own menu: the star, then its planets (each its own menu)', t[0].startswith('star:') and any('Proxima Cen b' in x for x in t2), [t, t2])
        await pg.evaluate("[...lpList.querySelectorAll('[data-pl]')].find(b => /Proxima Cen b/.test(b.textContent)).click()"); await pg.wait_for_timeout(400)
        await pg.evaluate("lpList.querySelector('[data-lp^=pl]').click()"); await pg.wait_for_timeout(800)
        t = await pg.evaluate("[launchBtn.textContent, scCat.textContent, startCat(startLP), lpList.querySelector('[data-lp^=pl]').getAttribute('aria-checked'), startLP]")
        check('menu: an exoplanet chosen: launch round it, the card an exoplanet\'s, under Stars', t[0] == 'Launch' and 'Exoplanet' in t[1] and 'Proxima Cen' in t[1] and t[2] == 'sr' and t[3] == 'true', t)
        await pg.evaluate("closeStartSub(); closeStartSub(); closeStartSub()"); await pg.wait_for_timeout(300)
        await pg.evaluate("selectLP('pl:8')"); await pg.wait_for_timeout(800)
        t = await pg.evaluate("[launchBtn.textContent, scCat.textContent, scText.textContent]")
        check('menu: the Moon chosen: the button, the card (Orbit round the Earth, the starting orbit)', t[0] == 'Launch' and 'Moon' in t[1] and 'Orbit round the Earth' in t[2] and '100 km' in t[2], t[:2])
        await pg.evaluate("selectLP('gaia')"); await pg.wait_for_timeout(600)
        t = await pg.evaluate("[launchBtn.textContent, lpHint.textContent]")
        check('menu: the Gaia start\'s button and hint', t[0] == 'Launch' and 'Horizons' in t[1], t[0])
        await pg.evaluate("selectLP('earth'); launch()"); await pg.wait_for_function(LAUNCHED, timeout=180000)
        # Find: the Moon
        t = await pg.evaluate("(() => { const e = plFindEntries().find(e => e.name === 'Moon'); const f = plFact(e); return [e.type, f.type, f.secs.map(s => s.t).join('|')]; })()")
        check('Find: the Moon (moon · the Earth), its factfile with its orbit round the Earth', t[0] == 'moon · the Earth' and 'Orbit round the Earth' in t[2], t)
        t = await pg.evaluate("plOfStar(SAT_CFG.sun).map(p => p.name).join(',')")
        check('the Sun\'s planets: eight, the Moon not among them', t.count(',') == 7 and 'Moon' not in t, t)
        h = await pg.evaluate("document.getElementById('instructionScreen').textContent")
        check('help: low Earth orbit, Gaia, orbiting planets', 'Low Earth orbit' in h and 'Gaia' in h and 'sphere of influence' in h)
        check('no page errors', not errs, errs[:3])
        await b.close()
    print(f'{sum(res)}/{len(res)} passed'); return all(res)
import sys; sys.exit(0 if asyncio.run(main()) else 1)
