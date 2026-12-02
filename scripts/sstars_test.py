"""The S stars round Sgr A* (v144): their measured orbits (Gillessen et al. 2017; GRAVITY 2022; Peissker et al. 2020, 2022) as bodies.
S2: its radial velocity through the 2018 pericentre (+4,000 to -2,000 km/s, as measured), its 16-year period, 120 AU pericentre, and
its pericentre's turn, 12.2 arcmin an orbit (general relativity, as GRAVITY measured); v145: an S2-like orbit flown by the app's own
integrator (Sgr A* generalised Newtonian) turns the same (Paczynski-Wiita gave two-thirds, 8.05 arcmin). A ship round S2 is held by it
(its frame, one orbit at 0.18 AU). The start menu (Sgr A*'s: the S stars and S2's orbit), the map's orbits, the pilot's view, and
lensing scaled for a source just behind the hole."""
import asyncio, sys, math
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=['--use-gl=swiftshader']); pg = await b.new_page(viewport={'width': 1440, 'height': 860}); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        res = []
        def check(name, ok, info=''): res.append(bool(ok)); print(('PASS ' if ok else 'FAIL ') + name, info, flush=True)
        await pg.goto('http://localhost:8765/index.html'); await pg.wait_for_timeout(1500)
        n = await pg.evaluate("SAT_CFG.sstK.length")
        check(f'{n} S stars are bodies (46: S111, unbound, left out)', n == 46, n)
        r = await pg.evaluate("""(() => { const C = SAT_CFG, k = C.sun + 1 + sstJ('S2'), sun = sunPos(), L = [-sun.x, -sun.y, -sun.z], ln = Math.hypot(...L), now = 2000 + (Date.now() - Date.UTC(2000, 0, 1, 12)) / 864e5 / 365.25, yr = 1 / (MYR * 1e6), AU = AU_KPC / KPC;
          let vmax = -1e9, vmin = 1e9, rmin = 1e9, tmin = 0;
          for (let y = 2017.5; y < 2019.5; y += 0.0005) { sstAt(C, k, (y - now) * yr, satTmpP); const v = (satTmpP[3] * L[0] + satTmpP[4] * L[1] + satTmpP[5] * L[2]) / ln * 245, r = Math.hypot(satTmpP[0], satTmpP[1], satTmpP[2]) / AU;
            vmax = Math.max(vmax, v); vmin = Math.min(vmin, v); if (r < rmin) { rmin = r; tmin = y; } }
          // the pericentre's direction at two successive pericentres
          const P = satObj(k).sst.P, pd = (t) => { let best = 1e9, bp = null; for (let d = -0.02; d <= 0.02; d += 1e-6) { sstAt(C, k, (t + d - now) * yr, satTmpP); const r = Math.hypot(satTmpP[0], satTmpP[1], satTmpP[2]); if (r < best) { best = r; bp = [satTmpP[0], satTmpP[1], satTmpP[2]]; } } return bp; };
          const a = pd(tmin), b = pd(tmin + P), sh = Math.acos(Math.min(1, (a[0] * b[0] + a[1] * b[1] + a[2] * b[2]) / Math.hypot(...a) / Math.hypot(...b))) * 180 / Math.PI * 60;
          return [vmax, vmin, rmin, tmin, P, sh]; })()""")
        check('S2: radial velocity through its 2018 pericentre, +3,500 to +4,300 km/s, then -1,500 to -2,300 (receding positive)', 3500 < r[0] < 4300 and -2300 < r[1] < -1500, [round(x) for x in r[:2]])
        check('S2: pericentre 115-125 AU in 2018.3-2018.45, period 15.9-16.1 years', 115 < r[2] < 125 and 2018.3 < r[3] < 2018.45 and 15.9 < r[4] < 16.1, [round(r[2], 1), round(r[3], 3), round(r[4], 3)])
        check("S2's pericentre turns 12.2 arcmin an orbit (general relativity; GRAVITY 2020: 12.1)", 11.9 < r[5] < 12.5, round(r[5], 2))
        pw = await pg.evaluate("""(() => { const AU = AU_KPC / KPC, M = MW.Mbh, aS = 1034 * AU, e = 0.8844, ra = aS * (1 + e), wr = (x) => Math.atan2(Math.sin(x), Math.cos(x));
            const s = { x: ra, y: 0, z: 0, vx: 0, vy: Math.sqrt(M / aS * (1 - e) / (1 + e)) - Omega * ra, vz: 0, a, Om: Omega, OmD: 0, th: 0 }; let rp = [], peris = [];
            for (let n = 0; n < 4e6 && peris.length < 2; n++) { const r = Math.hypot(s.x, s.y, s.z), v = Math.hypot(s.vx - Omega * s.y, s.vy + Omega * s.x, s.vz); integrate(s, 1, 3e-4 * r / v);
              const c = Math.cos(s.th), sn = Math.sin(s.th); rp.push([Math.hypot(s.x, s.y, s.z), Math.atan2(sn * s.x + c * s.y, c * s.x - sn * s.y)]); if (rp.length > 3) rp.shift();
              if (rp.length === 3 && rp[1][0] < rp[0][0] && rp[1][0] <= rp[2][0]) { const [a0, a1, a2] = rp.map(q => q[0]), d = (a0 - a2) / (2 * (a0 - 2 * a1 + a2)); peris.push(rp[1][1] + d * (d > 0 ? wr(rp[2][1] - rp[1][1]) : wr(rp[1][1] - rp[0][1]))); } }
            return wr(peris[1] - peris[0]) * 180 / Math.PI * 60; })()""")

        check("an S2-like orbit flown by the app's own integrator (v145: generalised Newtonian): its pericentre turns as general relativity's, 12.2 arcmin (Paczynski-Wiita: 8.05)", 12.0 < pw < 12.4, round(pw, 3))
        # the start menu: Sgr A*'s, with S2's orbit and the S stars
        await pg.keyboard.press('m'); await pg.wait_for_timeout(300)
        await pg.evaluate("menuPick('sgraS2')"); await pg.wait_for_timeout(300)
        m = await pg.evaluate("[...lpList.querySelectorAll('[data-lp]')].map(b => b.dataset.lp)")
        check("Sgr A*'s menu: its orbits, S2's orbit and the 46 S stars", 'sgraS2' in m and sum(1 for x in m if x.startswith('star:')) == 46, len(m))
        j = await pg.evaluate("sstJ('S2')")
        await pg.evaluate(f"selectLP('star:{j}')"); await pg.wait_for_timeout(200)
        h = await pg.evaluate("document.querySelector('#lpHint').textContent")
        check('S2 as a start: its hint', 'one of the S stars' in h and '16.0 years' in h, h[:120])
        # round S2: in its frame, held at 0.18 AU for an orbit (7.7 days)
        await pg.click('#launchBtn'); await pg.wait_for_timeout(1200)
        r = await pg.evaluate("""(() => { paused = true; const C = SAT_CFG, k = C.sun + 1 + sstJ('S2'), AU = AU_KPC / KPC, day = 1 / (MYR * 1e6 * 365.25); setWarp(4);
          const T0 = flightTime; let dmin = 1e9, dmax = 0, n = 0; while (flightTime - T0 < 8 * day && n < 5e4) { tick(); n++; starPosRot(k, flightTime, satTmpP); const d = Math.hypot(ship.x - satTmpP[0], ship.y - satTmpP[1], ship.z - satTmpP[2]) / AU; dmin = Math.min(dmin, d); dmax = Math.max(dmax, d); }
          return [frameName(), dmin, dmax, n]; })()""")
        check('round S2: its frame, held between 0.17 and 0.19 AU for an orbit', r[0] == 'S2' and 0.17 < r[1] and r[2] < 0.19, r)
        # the pilot's view near Sgr A*: the S stars drawn, labelled
        await pg.keyboard.press('m'); await pg.wait_for_timeout(300)
        await pg.evaluate("selectLP('sgra')"); await pg.click('#launchBtn'); await pg.wait_for_timeout(1200)
        r = await pg.evaluate("""(() => { const F = starsFrame(), C = SAT_CFG; let n = 0; for (let i = 0; i < F.n; i++) if (C.sst[F.k[i]]) n++; return n; })()""")
        check('round Sgr A*: the S stars in the pilot\'s view (over 30 within reach of the eye)', r > 30, r)
        # lensing: a source just behind the hole bent less (s = sqrt(D_ls / D_s)); far behind, as before
        r = await pg.evaluate("""(() => { const L = { Dl: 1, bx: 1, by: 0, bz: 0 }; return [lensScale(1, L, 1.25), lensScale(1, L, 1e9), lensScale(1, L, undefined)]; })()""")
        check('lensing: a source a quarter of the way further than the hole, its Einstein angle x0.45; far behind, unchanged', abs(r[0] - math.sqrt(0.2)) < 1e-9 and abs(r[1] - 1) < 1e-6 and r[2] == 1, r)
        # the map, zoomed in on Sgr A*: the S stars' orbits
        await pg.keyboard.press('m'); await pg.wait_for_timeout(300); await pg.evaluate("selectLP('sgraS2')")
        r = await pg.evaluate("""(async () => { const c = toScreen(0, 0, theta); mapZoomAt(userZoom * 1.5e7 / (scale / KPC), c[0], c[1]); const f = drawSstOrbits; let calls = 0; drawSstOrbits = function (...a) { calls++; return f.apply(this, a); };
          await new Promise(r => setTimeout(r, 400)); drawSstOrbits = f; return calls; })()""")
        check("the map zoomed in on Sgr A*: the S stars' orbits drawn", r > 0, r)
        check('no page errors', not errs, errs[:3])
        print(f"{sum(res)}/{len(res)} passed"); sys.exit(0 if all(res) else 1)
if __name__ == "__main__": asyncio.run(main())
