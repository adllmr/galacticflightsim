"""Patched projected orbits round stars (v146), in the Galactic frames: while well bound to a star, the ship's orbit round it is a Kepler
ellipse carried along the star's track, and the projected orbit steps on at the Galaxy's own pace. In Earth's orbit round the Sun and
round Sirius A (a binary's star), the projected orbit in the Sgr A* frame now covers ~3 Galactic orbits (658 Myr, 7.7-10.2 kpc), not a
few years; in the Sun's own frame nothing changes (the ellipse drawn in full). The patched positions agree with the full integration
(100 years round the Sun). A burn that frees the ship hands over to the full integration at once: its Galactic orbit is shown."""
import asyncio, sys, math
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=['--use-gl=swiftshader']); pg = await b.new_page(viewport={'width': 1200, 'height': 760}); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        res = []
        def check(name, ok, info=''): res.append(bool(ok)); print(('PASS ' if ok else 'FAIL ') + name, info, flush=True)
        await pg.goto('http://localhost:8765/index.html'); await pg.wait_for_timeout(1500)
        SPAN = """(() => { const last = (path.head + path.count - 1) % path.n; let R0 = 1e9, R1 = 0; for (let k = 0; k < path.count; k++) { const i = (path.head + k) % path.n, R = Math.hypot(path.x[i], path.y[i]) * KPC; R0 = Math.min(R0, R); R1 = Math.max(R1, R); }
          return [(path.t[last] - path.elapsed) * MYR, R0, R1, frameName()]; })()"""
        for key, nm in [("'sunorb'", "Earth's orbit round the Sun"), ("'star:' + starObjs().findIndex(o => o.name === 'Sirius A')", 'round Sirius A')]:
            await pg.keyboard.press('m'); await pg.wait_for_timeout(300)
            await pg.evaluate(f"selectLP({key})"); await pg.click('#launchBtn'); await pg.wait_for_timeout(300)
            fr = await pg.evaluate("frameName()")
            await pg.wait_for_function("!pathInFlight && !pathDirty && path.count > 0", timeout=90000)
            own = await pg.evaluate(SPAN)
            await pg.evaluate("setFrame(-1, true)")
            await pg.wait_for_function("!pathInFlight && !pathDirty && path.count > 0", timeout=90000)
            r = await pg.evaluate(SPAN)
            check(f"{nm}: in its own frame ({fr}) as before (under 1 Myr); in the Sgr A* frame ~3 Galactic orbits (over 500 Myr, 7.5-10.5 kpc)", own[0] < 1 and r[0] > 500 and 7.4 < r[1] < 8.1 and 9.5 < r[2] < 10.6 and r[3] == 'Sgr A*', [own[0], r])
        # agreement with the full integration, and a freeing burn
        await pg.keyboard.press('m'); await pg.wait_for_timeout(300)
        await pg.evaluate("selectLP('sunorb')"); await pg.click('#launchBtn'); await pg.wait_for_timeout(1000)
        r = await pg.evaluate("""(() => { paused = true; const AU = AU_KPC / KPC, yr = 1 / (MYR * 1e6); const st0 = pathStartState(); delete st0.obj; const keep = SATE;
          // round the Sun: the full integration and the patched one over 100 of its periods (relative to the Sun)
          const rel = (S) => { const C = SAT_CFG, th = barAng(C, S.t), c = Math.cos(th), sn = Math.sin(th), xi = c * S.x - sn * S.y, yi = sn * S.x + c * S.y; const q = satAt(SATE, C.sun, S.t, new Float64Array(6)); return [xi - q[0], yi - q[1], S.z - q[2]]; };
          const ang = (u, v) => Math.atan2(u[0] * v[1] - u[1] * v[0], u[0] * v[0] + u[1] * v[1]);
          const PLK = PL_PHYS; PL_PHYS = null;   // (v167.59: the planets off for this comparison: the full integration now has their pull and its indirect term, the rails none)
          SATE = satStoreMake(SAT_CFG); PATCH = false; const A = { ...st0 }, r0 = rel(A), mu = SAT_CFG.m[SAT_CFG.sun], Pk = 2 * Math.PI * Math.sqrt(Math.hypot(...r0) ** 3 / mu);
          while (A.t - st0.t < 100 * Pk) canonStep(A, null);
          const rA = rel(A);
          SATE = satStoreMake(SAT_CFG); PATCH = true; const B = { ...st0 }; let np = 0;
          while (B.t < A.t - 1e-15) { const nd = { t: Math.min(A.t, B.t + yr), done: false, basis: 'orb', dv: [0, 0, 0], body: -1 }; if (patchStep(B, nd) > 0) np++; else break; }
          const rB = rel(B), B2 = { ...st0 }; while (B2.t < st0.t + 100 * Pk - 1e-15) { const nd = { t: Math.min(st0.t + 100 * Pk, B2.t + yr), done: false, basis: 'orb', dv: [0, 0, 0], body: -1 }; patchStep(B2, nd); }
          const back = Math.hypot(...rel(B2).map((v, i) => v - r0[i])) / AU, dR = Math.abs(Math.hypot(...rA) - Math.hypot(...rB)) / AU, dph = Math.abs(ang(rA, rB));
          PL_PHYS = PLK;
          // a burn a year on, 60 km/s along the Galactic orbit (the Sun's escape speed at 1 AU: 42 km/s): the ship freed
          SATE = satStoreMake(SAT_CFG); PATCH = true; const C = { ...st0 }; const nd = { t: st0.t + yr, done: false, basis: 'orb', dv: [60 / KMS, 0, 0], body: -1 };
          const P = buildPath(C, 30000, 1, null, nd, null, 300 / MYR, null);
          const sunAt = (t) => { const q = satAt(SATE, SAT_CFG.sun, t, new Float64Array(6)); return q; };
          let after = 0, patchedAfter = 0; const ks = P.node ? P.node.k : -1;
          PATCH = false; SATE = keep;
          return { back, dR, dph, np, burnK: ks, nPts: P.x.length, endMyr: P.endT * MYR, endR: Math.hypot(P.end.x, P.end.y) * KPC, lostPatch: P.end.patchK }; })()""")
        # (v161: the phase's drift 0.15-0.155 rad with v160.1's code too, depending on the date (Earth's start): allowed 0.2)
        # (v160: Earth's start on its real ellipse, e = 0.0167: the radius then also differs by up to a e times the phase's drift, and the
        # '100 periods' (from the starting radius, not the semi-major axis) can be 99 years of 1-year patch steps)
        check('round the Sun, 100 orbits: the patched orbit\'s radius as the full integration\'s (within 1e-5 AU, and a e times the phase\'s drift: Earth\'s orbit eccentric since v160), its phase within the full integration\'s own drift (314 steps an orbit: ~0.1 rad in 100 orbits; the patch is Kepler\'s exact ellipse)', r['dR'] < 1e-5 + 0.02 * r['dph'] and r['dph'] < 0.2 and r['np'] >= 98, r)
        check('a burn that frees the ship (60 km/s): the full integration takes over, its Galactic orbit followed (300 Myr)', r['burnK'] >= 0 and r['endMyr'] > 299 and r['lostPatch'] == -1, r)
        check('no page errors', not errs, errs[:3])
        print(f"{sum(res)}/{len(res)} passed"); sys.exit(0 if all(res) else 1)
if __name__ == "__main__": asyncio.run(main())
