"""Famous binaries (v121) and alpha Centauri's three (v122): the pairs' data (Kepler's third law, the stars about their barycentre),
the stars moving on their orbits, Proxima where Kervella et al. 2017 put it relative to A and B, the menu's small menu for a
system, starts round a pair (circumbinary), round all three, and round one of the stars, with the right frame, the orbits kept."""
import asyncio, json
from playwright.async_api import async_playwright
REL = """((k, m) => { const o = satAtRot(satNow, k, flightTime, new Float64Array(6)); const dx = ship.x - o[0], dy = ship.y - o[1], dz = ship.z - o[2];
  const ux = ship.vx - Omega * ship.y - (o[3] - Omega * o[1]), uy = ship.vy + Omega * ship.x - (o[4] + Omega * o[0]), uz = ship.vz - o[5];
  const r = Math.hypot(dx, dy, dz), v2 = ux * ux + uy * uy + uz * uz, E = 0.5 * v2 - m / r;
  return { r_AU: r * KPC * 1000 * 206264.8, a_AU: -m / (2 * E) * KPC * 1000 * 206264.8, t_yr: flightTime * MYR * 1e6, frame: $('frameBtn').textContent }; })"""
IDX = "(n => starObjs().findIndex(o => o.name === n))"
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=['--use-gl=swiftshader']); pg = await b.new_page(viewport={'width': 1440, 'height': 860}); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        res = []
        def check(name, ok, info=''): res.append(bool(ok)); print(('PASS ' if ok else 'FAIL ') + name, info, flush=True)
        await pg.goto('http://localhost:8765/index.html'); await pg.wait_for_timeout(1500)
        # data: a^3/P^2 = M (AU, yr, solar masses), separation within a(1-e)..a(1+e), the stars' mass-weighted mean on the pair's track
        d = await pg.evaluate("""(() => { const C = SAT_CFG, AU = AU_KPC / KPC, out = []; const A = new Float64Array(6), B = new Float64Array(6), S = new Float64Array(6);
          for (const o of starObjs()) if (o.bary) { const k = C.sun + 1 + o.j, Bn = o.bin, M = Bn.s[0][1] + Bn.s[1][1];
            const ka = C.sun + 1 + o.comps[0], kb = C.sun + 1 + o.comps[1], t = 3;
            satObjTo(satNow, k, t); satAt(satNow, k, t, S); satAt(satNow, ka, t, A); satAt(satNow, kb, t, B);
            let cm = 0; for (let c = 0; c < 3; c++) cm = Math.max(cm, Math.abs((Bn.s[0][1] * A[c] + Bn.s[1][1] * B[c]) / M - S[c]));
            const sep = Math.hypot(B[0] - A[0], B[1] - A[1], B[2] - A[2]) / AU;
            out.push({ name: o.name, kep: Bn.a ** 3 / Bn.P ** 2 / M, sep, lo: Bn.a * (1 - Bn.e), hi: Bn.a * (1 + Bn.e), cm: cm / AU, m: C.m[k] }); }
          return out; })()""")
        check('the pairs, triples and quadruples (29 orbits, v132)', len(d) == 29, [x['name'] for x in d])
        check("Kepler's third law: a^3/P^2 = M within 3%", all(abs(x['kep'] - 1) < 0.03 for x in d), [(x['name'], round(x['kep'], 4)) for x in d])
        check('separation within a(1-e)..a(1+e); the stars about the pair\'s track; the pair massless', all(x['lo'] * 0.999 <= x['sep'] <= x['hi'] * 1.001 and x['cm'] < 1e-6 and x['m'] == 0 for x in d),
              [(x['name'], round(x['sep'], 2), x['cm']) for x in d])
        # the stars move: Sirius B about A over 10 years (a fifth of its 50-year period)
        mv = await pg.evaluate("""(() => { const C = SAT_CFG, o = starObjs().find(o => o.name === 'Sirius'), k = C.sun + 1 + o.j, yr = 1 / (MYR * 1e6);
          const a = binRel(C, k, 0, new Float64Array(6)), b = binRel(C, k, 10 * yr, new Float64Array(6));
          return 57.2958 * Math.acos((a[0] * b[0] + a[1] * b[1] + a[2] * b[2]) / Math.hypot(a[0], a[1], a[2]) / Math.hypot(b[0], b[1], b[2])); })()""")
        check('Sirius B moves round A (10 years)', mv > 10, f'{mv:.1f} deg')
        # Proxima relative to alpha Cen AB today: Kervella et al. 2017, Table B.1 (Galactic X, Y, Z: -0.05622, -0.00198, -0.02785 pc)
        pr = await pg.evaluate("""(() => { const C = SAT_CFG, so = starObjs(), f = n => C.sun + 1 + so.findIndex(o => o.name === n), AU = AU_KPC / KPC;
          const sun = sunState(), R = Math.hypot(sun.x, sun.y), sx = sun.x / R, sy = sun.y / R, tx = -sy, ty = sx, kp = f('Proxima Centauri'), ka = f('α Centauri AB');
          satObjTo(satNow, kp, 0); const P = satAt(satNow, kp, 0, new Float64Array(6)), A = satAt(satNow, ka, 0, new Float64Array(6));
          const r = [-0.05622, -0.00198, -0.02785], want = [-r[0] * sx + r[1] * tx, -r[0] * sy + r[1] * ty, r[2]].map(x => x * 206264.8);
          return [Math.hypot(...[0, 1, 2].map(c => (P[c] - A[c]) / AU - want[c])), Math.hypot(...[0, 1, 2].map(c => (P[3 + c] - A[3 + c]) * KMS * 1000))]; })()""")
        check('Proxima where Kervella et al. put it (AU off), moving at 273 m/s relative to A and B', pr[0] < 1 and abs(pr[1] - 273) < 2, pr)
        # the menu: alpha Centauri one entry; its small menu: all three, the pair, A, B, Proxima
        await pg.click('[data-cat="sr"]'); await pg.wait_for_timeout(300)
        top = await pg.evaluate("[...lpList.querySelectorAll('.lp.item .nm')].slice(0, 2).map(e => e.textContent)")
        await pg.fill('.sub-head input[type=search]', 'toliman'); await pg.wait_for_timeout(300)
        await pg.click('[data-sys]'); await pg.wait_for_timeout(300)
        sub = await pg.evaluate("[...lpList.querySelectorAll('.lp.item[data-lp^=star] .nm')].map(e => e.textContent)")   # (v167.40: the stars; their planets follow them)
        check('menu: a system is one entry, its small menu lists the choices', top[0] == 'α Centauri ›' and sub == ['All three stars', 'α Centauri AB (both)', 'Rigil Kentaurus (α Cen A)', 'Toliman (α Cen B)', 'Proxima Centauri'], [top, sub])
        await pg.click('[data-back]'); await pg.click('[data-back]'); await pg.wait_for_timeout(200)
        # starts: their frames and the orbits kept (Sirius B at 0.01 AU: the positions' rounding at 8 kpc, as for Proxima in stars_test;
        # Capella Aa at 0.15 AU with Ab 0.74 AU away: Ab's tide changes the orbit by a few per cent, which is real)
        first = True
        for name, mode, ticks, tol in [('α Centauri', 'bary', 1500, None), ('α Centauri AB', 'bary', 3000, None), ('Sirius', 'bary', 3000, None), ('Sirius B', 'comp', 3000, 6e-3),
                                       ('Rigil Kentaurus (α Cen A)', 'comp', 3000, 2e-3), ('Capella Aa', 'comp', 3000, 0.08)]:
            if not first: await pg.keyboard.press('m'); await pg.wait_for_timeout(300)
            first = False
            j = await pg.evaluate(f"{IDX}({json.dumps(name)})")
            await pg.evaluate(f"selectLP('star:{j}')"); await pg.wait_for_timeout(200)
            await pg.click('#launchBtn'); await pg.wait_for_timeout(1200)
            k, m = await pg.evaluate(f"(() => {{ const C = SAT_CFG, tot = (o) => o.bary ? o.comps.reduce((s, c) => s + tot(starObjs()[c]), 0) : C.m[C.sun + 1 + o.j]; return [C.sun + 1 + {j}, tot(starObjs()[{j}])]; }})()")
            r0 = await pg.evaluate(f"({REL})({k}, {m})")
            rs = await pg.evaluate(f"""async () => {{ paused = true; await new Promise(r => setTimeout(r, 50)); setWarp(Math.min(warpCap(), WARP_LEVELS.indexOf(1e6 * YR))); const rs = [];   // (v154: on rails there is no orbit limit: held to 1 Myr/s, ~50 Myr)
              for (let i = 0; i < {ticks}; i++) {{ tick(); if (i % 50 === 0) rs.push(({REL})({k}, {m}).r_AU); }} paused = false; return rs; }}""")
            r1 = await pg.evaluate(f"({REL})({k}, {m})")
            if mode == 'bary':
                # (round a pair the orbit is not quite a Kepler ellipse: kept within 25% of where it started; all three: ~40 orbits, its eccentricity no longer pumped by the LMC's tensor)
                ok = r0['frame'] == f'Frame: {name}' == r1['frame'] and r0['r_AU'] / 1.25 < min(rs) and max(rs) < 1.25 * r0['r_AU'] and r1['t_yr'] > 200
                check(f'{name}: round the pair, its frame, kept bound', ok, [r0, r1, round(min(rs), 1), round(max(rs), 1)])
            else:
                ok = r0['frame'] == f'Frame: {name}' == r1['frame'] and abs(r1['a_AU'] / r0['a_AU'] - 1) < tol and r1['t_yr'] > 0.005
                check(f'{name}: round the star, its frame, orbit kept', ok, [r0, r1])
        check('no page errors', not errs, errs[:3])
        print(f"{sum(res)}/{len(res)} passed")
if __name__ == "__main__": asyncio.run(main())
