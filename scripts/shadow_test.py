"""Sgr A*'s shadow close in (v146): on the plunging orbit, 77 s before its 3 r_s pericentre (0.58 c to an observer at rest there, the
shadow ~80 degrees across and through the aberration), the view turned round in the plane from 30 degrees one side of prograde to
180: the shadow's share of the screen changes smoothly (no step over 0.13 between 10-degree steps), is there from ~-20 to ~140 degrees
and not beyond. v145 drew a disc of a rough size whenever part of the shadow's edge was behind the pilot (much too big, stars inside it)
and nothing when its centre was: it jumped and vanished as the view turned."""
import asyncio, sys
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=['--use-gl=swiftshader']); pg = await b.new_page(viewport={'width': 1200, 'height': 760}); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        res = []
        def check(name, ok, info=''): res.append(bool(ok)); print(('PASS ' if ok else 'FAIL ') + name, info, flush=True)
        await pg.goto('http://localhost:8765/index.html'); await pg.wait_for_timeout(1500)
        await pg.keyboard.press('m'); await pg.wait_for_timeout(300)
        await pg.evaluate("selectLP('sgraEcc')"); await pg.click('#launchBtn'); await pg.wait_for_timeout(800)
        r = await pg.evaluate("""(() => { paused = true; setSas('off'); const sec = 1 / (MYR * 1e6 * 3.156e7); const s = { ...traj.s, gOK: false }; let rmin = 1e99, tmin = 0;
          while (true) { canonStep(s, null); const r = Math.hypot(s.x, s.y, s.z); if (r < rmin) { rmin = r; tmin = s.t; } else if (r > 1.5 * rmin && rmin < 10 * MW_RS) break; }
          const tgt = tmin - 77 * sec; setWarp(WARP_LEVELS.length - 1); let n = 0; while (flightTime < tgt - 600 * sec && n < 3e5) { tick(); n++; }
          setWarp(WARP_ONE); while (flightTime < tgt && n < 6e5) { tick(); n++; } return [Math.hypot(ship.x, ship.y, ship.z) / MW_RS, REL.b]; })()""")
        check('77 s before pericentre: 3.02 r_s, 0.575 c (to an observer at rest)', abs(r[0] - 3.02) < 0.02 and abs(r[1] - 0.575) < 0.01, r)
        fr = []
        for ang in range(-30, 181, 10):
            await pg.evaluate(f"""(() => {{ const ux = ship.vx - Omega * ship.y, uy = ship.vy + Omega * ship.x, n = Math.hypot(ux, uy), a = {ang} * Math.PI / 180, c = Math.cos(a), s = Math.sin(a);
              setNose([(c * ux - s * uy) / n, (s * ux + c * uy) / n, 0]); }})()""")
            await pg.wait_for_timeout(250)
            v = await pg.evaluate("(() => { const d = ctx.getImageData(0, 0, ctx.canvas.width, ctx.canvas.height).data; let n = 0, t = 0; for (let q = 0; q < d.length; q += 64) { t++; if (d[q] + d[q + 1] + d[q + 2] < 6) n++; } return n / t; })()")
            fr.append((ang, round(v, 3)))
        steps = max(abs(fr[i + 1][1] - fr[i][1]) for i in range(len(fr) - 1)); d = dict(fr)
        check('turning the view: the shadow\'s share of the screen changes smoothly (no step over 0.13 between 10-degree steps)', steps < 0.13, fr)
        check('it is there from -20 to 140 degrees off prograde (over half the view at 40-80), and not at -30 or 150-180', d[-30] < 0.01 and all(d[a] > 0.005 for a in range(-20, 141, 10)) and all(d[a] > 0.5 for a in (40, 50, 60, 70, 80)) and all(d[a] < 0.01 for a in (150, 160, 170, 180)), fr)
        # (v147) the S stars' images through pericentre, tick by tick (77 s before to 150 s after): no jump over 1 degree between ticks
        # (v144-v146: a star crossing 90 degrees from the hole jumped 10-45 degrees, between unlensed and fully lensed)
        r = await pg.evaluate("""(() => { const sec = 1 / (MYR * 1e6 * 3.156e7), C = SAT_CFG, prev = new Map(), out = [0, 0, 0]; let worst = 0, who = '', n = 0; const T0 = flightTime;
          while (flightTime - T0 < 227 * sec) { tick(); relUpdate(); n++; const L = bhLens(pilotFocal()); if (!L) continue;
            for (const k of C.sstK) { starPosRot(k, flightTime, satTmpP); const dx = satTmpP[0] - ship.x, dy = satTmpP[1] - ship.y, dz = satTmpP[2] - ship.z, d = Math.hypot(dx, dy, dz);
              relApparent(dx, dy, dz, L, out, d); const p = prev.get(k); if (p) { const a = Math.acos(Math.min(1, out[0] * p[0] + out[1] * p[1] + out[2] * p[2])) * 180 / Math.PI; if (a > worst) { worst = a; who = satObj(k).name; } }
              prev.set(k, [out[0], out[1], out[2]]); } }
          return [worst, who, n]; })()""")
        check("through pericentre, the S stars' images move smoothly (no jump over 1 degree between ticks)", r[0] < 1, r)
        check('no page errors', not errs, errs[:3])
        print(f"{sum(res)}/{len(res)} passed"); sys.exit(0 if all(res) else 1)
if __name__ == "__main__": asyncio.run(main())
