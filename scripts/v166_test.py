"""v166: spiral arms (Reid et al. 2019) lit and dusty, ending at the bar; the bar's lanes thin, curved and clumpy into a clumpy nuclear
ring; the clouds drawn out by the shear and turning with the real maps; the glow by population (checked against Gaia DR3).

Run with the names of parts to run only those: live, arms, light, sky."""
import asyncio, sys, math, json, os
from playwright.async_api import async_playwright
sys.path.insert(0, os.path.dirname(__file__))
_src = open(os.path.join(os.path.dirname(__file__), 'v160_test.py')).read()   # (its MARCH and AIM only: importing it would run it)
exec(_src[_src.index('AIM = '):_src.index('async def main')])
LAUNCHED = "!menuOpen() && !pathInFlight && path.count > 0"
ONLY = sys.argv[1:]
async def main():
    want = lambda s: not ONLY or s in ONLY
    async with async_playwright() as p:
        b = await p.chromium.launch(args=['--use-gl=swiftshader', '--enable-unsafe-swiftshader']); pg = await b.new_page(viewport={'width': 800, 'height': 500}); errs = []
        await pg.add_init_script('Object.defineProperty(navigator, "hardwareConcurrency", { get: () => 4 })')
        pg.on('pageerror', lambda e: errs.append(str(e)))
        res = []
        def check(name, ok, info=''): res.append(bool(ok)); print(('PASS ' if ok else 'FAIL ') + name, info, flush=True)
        await pg.goto('http://localhost:8765/index.html'); await pg.wait_for_timeout(2500)
        await pg.evaluate("try { localStorage.removeItem('gfs-glglow'); localStorage.removeItem('gfs-livedust') } catch (_) {}")
        await pg.evaluate("openMenu(); selectLP('sun'); launch()"); await pg.wait_for_function(LAUNCHED, timeout=90000)
        await pg.wait_for_function("dustReady", timeout=60000)
        if want('arms'):
            r = await pg.evaluate("""(() => { const out = {};
              // the factors' means round circles (1), the oval inside the bar (no arms), the Sun's spot (1 for the young and old stars)
              const ring = (R) => { let y = 0, d = 0, o = 0; for (let k = 0; k < 720; k++) { const p = 2 * Math.PI * k / 720, t = armTab(R * 30 * Math.cos(p), R * 30 * Math.sin(p), [0, 0, 0]); y += t[0]; d += t[1]; o += t[2]; } return [y / 720, d / 720, o / 720].map(v => +v.toFixed(3)); };
              out.ring = [ring(7), ring(10), ring(13)];
              out.bar = [armAt(0.5 * a, 0.2 * a, [0, 0, 0], a).map(v => +v.toFixed(3)), +dustPlane(0.5 * a, 0.2 * a, a, [0, 0, 0])[0].toExponential(2), +dustPlane(-0.5 * a, -0.2 * a, a, [0, 0, 0])[0].toExponential(2)];
              const st = sunState(); out.sun = [+armYoung(st.x, st.y, a).toFixed(3), +armOld(st.x, st.y, a).toFixed(3)];
              // the lanes: on the bar's leading side (+y at +x), thin, gone beyond its ends
              const ln = (x, y) => dustLane(x, y, a); out.lane = [+(ln(0.5 * a, 0.18 * a) / DUST_TAU0).toFixed(1), +(ln(0.5 * a, -0.18 * a) / DUST_TAU0).toFixed(2), +(ln(1.1 * a, 0.2 * a) / DUST_TAU0).toFixed(2)];
              let mx = 0; for (let y = 0; y < 0.3 * a; y += 0.2) mx = Math.max(mx, dustLane(0.5 * a, y, a)); let wd = 0; for (let y = 0; y < 0.3 * a; y += 0.2) if (dustLane(0.5 * a, y, a) > 0.5 * mx) wd += 0.2; out.laneW = +(wd / 30 * 1000).toFixed(0);
              return out; })()""")
            check('the arms\' factors average 1 round each circle (7, 10, 13 kpc; within 3%)', all(abs(v - 1) < 0.03 for rr in r['ring'] for v in rr), r['ring'])
            check('inside the bar\'s oval no arms: the young stars 0.15, the old disc smooth, the disc\'s dust 5% (only the lanes)', r['bar'][0] == [0.15, 0.05, 1.0], r['bar'])
            check('the young and old stars\' factors 1 at the Sun\'s spot (the local luminosity function kept)', r['sun'] == [1.0, 1.0], r['sun'])
            check('the bar\'s lanes on its leading side, gone beyond its ends; a lane under ~250 pc wide (half the peak)', r['lane'][1] < 0.01 and r['lane'][2] == 0 and 30 < r['laneW'] < 250, [r['lane'], r['laneW']])
        if want('live'):
            await pg.evaluate("setView('pilot'); paused = true")
            await pg.wait_for_function("skyGlow.maps.length && skyBlend() && skyGlow.as0", timeout=120000)
            await pg.evaluate("(() => { const c = $('glGlowCheckbox'); c.checked = true; c.dispatchEvent(new Event('change')); })(); GLD.qFix = 4")
            await pg.wait_for_function("GLG.usedDrawn && GLD.used", timeout=60000)
            out = {}
            # places where the procedural dust alone is (beyond the maps' reach): between the arms at 6 kpc, at the bar's end, inside the
            # bar looking along its lane into the ring, and 300 pc above the disc at 9 kpc looking down at an angle
            for nm, pos, tgt in [('disc', [6, 2, 0.01], [3, 6, 0]), ('barEnd', [5.5, 1.5, 0.02], [3, 1.0, 0]), ('lane', [3, 0.9, 0.01], [0, 0.1, 0]), ('above', [-9, 1, 0.3], [-7, 2.5, 0])]:
                await pg.evaluate("""((p) => { ship.x = p[0] / KPC; ship.y = p[1] / KPC; ship.z = p[2] / KPC; ship.vx = ship.vy = ship.vz = 0; shipJumps++; })""", pos)
                await pg.evaluate(AIM + "(%g / KPC, %g / KPC, %g / KPC)" % tuple(tgt))
                out[nm] = await pg.evaluate(MARCH + "([[0.5, 0.5], [0.3, 0.5], [0.7, 0.45], [0.5, 0.6], [0.5, 0.4], [0.2, 0.52]])")
            cap = lambda t: min(t, 10.0)               # (beyond tau 10 the half floats' transmission is 0: inf)
            worst = max(abs(cap(g) - cap(c)) / (0.05 + cap(c)) for v in out.values() for x in v for g, c in zip(x['gpu'], x['cpu']))
            print('tau to 50 pc ... 3.3 kpc, GPU / CPU:', {k: [[round(g, 2) for g in x['gpu']] for x in v[:2]] + [[round(c, 2) for c in x['cpu']] for x in v[:2]] for k, v in out.items()})
            check('the graphics card\'s optical depths (to tau 10) match dustAt\'s where the procedural dust alone is (arms, bar\'s end, the lane into the ring, from above), within 35% + 0.05', worst < 0.35, round(worst, 3))
        if want('light'):
            r = await pg.evaluate("""(() => { const L = popLNow(), k = popKappa(L, a), p = -27 * Math.PI / 180, c = [0, 0, 0, 0]; ARM.off = true;
              let m = 0, l = 0; for (let j = (FO_Z.length - 1) / 2; j < FO_Z.length; j++) { skyPopComps(8.2 * 30 * Math.cos(p), 8.2 * 30 * Math.sin(p), FO_Z[j], a, 3, c); m += FO_W[j] * (c[0] + c[1] + c[2]); l += FO_W[j] * popLightOf(c, L, a) * k; } ARM.off = false;
              skyPopComps(0, 0, 0, a, 3, c); const bul = popLightOf(c, L, a) / (c[0] + c[1] + c[2]);
              return [+(l / m / k).toFixed(4), +bul.toFixed(3)]; })()""")
            check('the glow by population: the Sun\'s column as bright for its mass as before; the bulge\'s centre ~0.6-0.9 (old stars only)', abs(r[0] - 1) < 1e-3 and 0.5 < r[1] < 0.95, r)
        check('no page errors', not errs, errs[:3])
        print(f'{sum(res)} of {len(res)} checks passed'); await b.close()
        sys.exit(0 if all(res) else 1)
asyncio.run(main())
