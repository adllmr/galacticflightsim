"""The Sun as a body (v116): Earth's orbit start (1 AU, 29.8 km/s, the Sun's frame, the warp held to ~1 yr/s);
1,000 orbits keep the semi-major axis to 1e-4; the projected orbit closes round the Sun; 13 km/s more escapes; the
solar neighbourhood start (1 pc away, the full warp, the real stars); the Sun drawn in the pilot's view; its name."""
import asyncio, json
from playwright.async_api import async_playwright
REL = """(() => { const o = satAtRot(satNow, SAT_CFG.sun, flightTime, new Float64Array(6)); const dx = ship.x - o[0], dy = ship.y - o[1], dz = ship.z - o[2];
  const ux = ship.vx - Omega * ship.y - (o[3] - Omega * o[1]), uy = ship.vy + Omega * ship.x - (o[4] + Omega * o[0]), uz = ship.vz - o[5];
  const r = Math.hypot(dx, dy, dz), v2 = ux * ux + uy * uy + uz * uz, m = 1 / MW_MU, E = 0.5 * v2 - m / r;
  return { r_AU: r * KPC * 1000 * 206264.8, v_kms: Math.sqrt(v2) * KMS, a_AU: -m / (2 * E) * KPC * 1000 * 206264.8, E, u: [ux, uy, uz] }; })()"""
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=['--use-gl=swiftshader']); pg = await b.new_page(viewport={'width': 1440, 'height': 860}); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        res = []
        def check(name, ok, info=''): res.append(bool(ok)); print(('PASS ' if ok else 'FAIL ') + name, info, flush=True)
        await pg.goto('http://localhost:8765/index.html'); await pg.wait_for_timeout(1500)
        await pg.evaluate("selectLP('sunorb')"); await pg.wait_for_timeout(300); await pg.click('#launchBtn'); await pg.wait_for_timeout(1500)
        r = await pg.evaluate(REL); fr = await pg.evaluate("[$('frameBtn').textContent, WARP_NAMES[warpCap()], bodyName(SAT_CFG.sun)]")
        check("Earth's orbit: 1 AU, 29.8 km/s, the Sun's frame, on rails (v154: no orbit limit, 1 Gyr/s; was held to 1 yr/s)", abs(r['r_AU'] - 1) < 1e-6 and abs(r['v_kms'] - 29.78) < 0.01 and fr == ['Frame: Sun', '1 Gyr/s', 'Sun'], [r['r_AU'], r['v_kms'], fr])
        # the projected orbit: its points 1 AU from the Sun (at their times)
        await pg.wait_for_function("!pathInFlight && path.count > 100", timeout=15000)
        pr = await pg.evaluate("""(() => { let lo = 1e9, hi = 0; const o = new Float64Array(6);
          for (let k = 0; k < path.count; k += 7) { const i = (path.head + k) % path.n; satAtRot(satNow, SAT_CFG.sun, path.t0 + path.t[i], o);
            const d = Math.hypot(path.x[i] - o[0], path.y[i] - o[1], path.z[i] - o[2]) * KPC * 1000 * 206264.8; lo = Math.min(lo, d); hi = Math.max(hi, d); }
          return [lo, hi, (path.t[(path.head + path.count - 1) % path.n] - path.elapsed) * MYR * 1e6]; })()""")
        check('projected orbit: round the Sun at 1 AU', pr[1] - pr[0] < 1e-3 and pr[2] > 2, pr)
        # 1,000 years at 1 yr/s
        a = await pg.evaluate("""async () => { paused = true; await new Promise(r => setTimeout(r, 50)); setWarp(WARP_NAMES.indexOf('1 yr/s'));
          const f = () => """ + REL + """.a_AU; const a0 = f(), t0 = performance.now(); for (let i = 0; i < 60000; i++) tick();
          const out = [a0, f(), flightTime * MYR * 1e6, (performance.now() - t0) / 60000]; paused = false; return out; }""")
        check('1,000 orbits: semi-major axis kept to 3e-4', abs(a[1] - a[0]) < 3e-4 and a[2] > 999, a)
        # 13 km/s more, along the orbit: unbound
        e = await pg.evaluate("""(() => { const q = """ + REL + """, n = Math.hypot(...q.u), dv = 13 / KMS; ship.vx += dv * q.u[0] / n; ship.vy += dv * q.u[1] / n; ship.vz += dv * q.u[2] / n; return """ + REL + """.E; })()""")
        check('13 km/s more escapes the Sun', e > 0, e)
        # the Sun in the pilot's view: nose at it, the middle of the screen bright
        await pg.evaluate("setFrame(SAT_CFG.sun); resetShip(); setView('pilot'); (() => { const o = satAtRot(satNow, SAT_CFG.sun, flightTime, new Float64Array(6)); setNose([o[0] - ship.x, o[1] - ship.y, o[2] - ship.z]); })()")
        await pg.wait_for_timeout(800)
        px = await pg.evaluate("[W / 2 - 10, 40].map(x0 => { const d = ctx.getImageData(x0, x0 === 40 ? 300 : H / 2 - 10, 21, 21).data; let s = 0; for (let i = 0; i < d.length; i += 4) s += d[i] + d[i + 1] + d[i + 2]; return s / (3 * 441); })")
        check('the Sun drawn: its glare bright round the middle of the view', px[0] > 150 and px[0] > 5 * px[1], px)
        # the solar neighbourhood
        await pg.keyboard.press('m'); await pg.wait_for_timeout(300); await pg.keyboard.press('6'); await pg.wait_for_timeout(300); await pg.click('#launchBtn'); await pg.wait_for_timeout(2500)
        n = await pg.evaluate("[(" + REL + ").r_AU / 206264.8, WARP_NAMES[warpCap()], $('frameBtn').textContent, (() => { let r = 0; for (let i = 0; i < sky2.n; i++) r += sky2.real[i]; return r; })()]")
        check('solar neighbourhood: 1 pc away, warp as from the Sun (its galactic orbit only), Sgr A* frame, real stars', abs(n[0] - 1) < 1e-3 and n[1] in ('100 Myr/s', '1 Gyr/s') and n[2] == 'Frame: Sgr A*' and n[3] > 10000, n)
        check('no page errors', not errs, errs[:3])
        print(f"{sum(res)}/{len(res)} passed")
asyncio.run(main())
