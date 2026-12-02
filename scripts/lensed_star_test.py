"""A star behind a black hole (v138): both its images, from the outline of its disc (the main image, relApparent, and the second, on the
far side of the hole inside the Einstein ring). Gaia BH1: the ship 500 r_s from the hole, put on the line from its star through it: an
Einstein ring of radius ~theta_E = sqrt(2 r_s / D) (3.6 deg), the star's 0.16 deg spread round it; 3.4 deg off the line: the main image
outside the ring on the star's side, the second inside it on the other side. Cygnus X-1, its supergiant 51 deg across: lined up, a ring
(the star's surface all round, the hole's shadow and a little sky inside). And no slower: the star drawing within a few ms."""
import asyncio, sys, math
from playwright.async_api import async_playwright
SETUP = """(off) => { paused = true; const C = SAT_CFG, kb = C.sun + 1 + window.__jb, ks = C.sun + 1 + window.__js; const a = starPosRot(kb, flightTime, new Float64Array(6)), s = starPosRot(ks, flightTime, new Float64Array(6));
  let u = [a[0] - s[0], a[1] - s[1], a[2] - s[2]]; const n = Math.hypot(...u); u = u.map(x => x / n); let p = [-u[1], u[0], 0]; const pn = Math.hypot(...p); p = p.map(x => x / pn);
  const r = Math.hypot(ship.x - a[0], ship.y - a[1], ship.z - a[2]); const w = u.map((x, i) => x + off * p[i]); const wn = Math.hypot(...w);
  ship.x = a[0] + r * w[0] / wn; ship.y = a[1] + r * w[1] / wn; ship.z = a[2] + r * w[2] / wn; traj.s = shipState(); traj.lag = 0; setNose([-w[0], -w[1], -w[2]]); }"""
INFO = """() => { const C = SAT_CFG, ks = C.sun + 1 + window.__js, L = bhLens(pilotFocal()), f = pilotFocal(); const g = discLens.get(ks);
  relAberr(L.bx, L.by, L.bz, discTmp); const F = [ship.fx, ship.fy, ship.fz]; return { g, thE: Math.sqrt(2 / L.D), f, D: L.D }; }"""
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=['--use-gl=swiftshader']); pg = await b.new_page(viewport={'width': 1440, 'height': 860}); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        res = []
        def check(name, ok, info=''): res.append(bool(ok)); print(('PASS ' if ok else 'FAIL ') + name, info, flush=True)
        await pg.goto('http://localhost:8765/index.html'); await pg.wait_for_timeout(1500)
        for bh, st in [('Gaia BH1 (black hole)', 'Gaia BH1 star'), ('Cygnus X-1 (black hole)', 'HDE 226868 (Cygnus X-1 supergiant)')]:
            await pg.keyboard.press('m'); await pg.wait_for_timeout(300)
            jb = await pg.evaluate(f"starObjs().findIndex(o => o.name === {bh!r})"); js = await pg.evaluate(f"starObjs().findIndex(o => o.name === {st!r})")
            await pg.evaluate(f"window.__jb = {jb}; window.__js = {js}")
            await pg.evaluate(f"selectLP('star:{jb}')"); await pg.click('#launchBtn'); await pg.evaluate("setSas('kill')"); await pg.wait_for_timeout(1000)   # (v148: the start's SAS default is 'centre'; this test sets the attitude itself)
            for off in ([0.0, 0.06] if 'Gaia' in bh else [0.0]):
                await pg.evaluate(f"({SETUP})({off})"); await pg.wait_for_timeout(500)
                r = await pg.evaluate(f"({INFO})()")
                g = r['g']
                if not g: check(f'{bh[:8]} off {off}: lensed', False, r); continue
                rad = lambda F: math.sqrt(abs(F[2] * F[5] - F[3] * F[4]))
                RE = r['f'] * math.tan(r['thE'])
                if off == 0:
                    r1, r2 = rad(g['fit1']), rad(g['fit2'])
                    ok = g['ring'] and r2 < r1 and (abs((r1 + r2) / 2 / RE - 1) < 0.08 if 'Gaia' in bh else r2 < 0.5 * RE)
                    check(f"{bh[:8]} lined up: a ring, outer {r1:.0f} px, inner {r2:.0f} px (Einstein radius {RE:.0f} px)", ok, g)
                else:
                    c1, c2 = g['fit1'][:2], g['fit2'][:2] if g['fit2'] else None
                    L = await pg.evaluate("(() => { const L = bhLens(pilotFocal()), f = pilotFocal(); relAberr(L.bx, L.by, L.bz, discTmp); const F = [ship.fx, ship.fy, ship.fz], R = [ship.rx, ship.ry, ship.rz], U = [ship.ux, ship.uy, ship.uz], d = discTmp, fw = d[0]*F[0]+d[1]*F[1]+d[2]*F[2]; return [W/2 + f*(d[0]*R[0]+d[1]*R[1]+d[2]*R[2])/fw, H/2 - f*(d[0]*U[0]+d[1]*U[1]+d[2]*U[2])/fw]; })()")
                    ok = g['sec'] and c2 and (c1[0] - L[0]) * (c2[0] - L[0]) + (c1[1] - L[1]) * (c2[1] - L[1]) < 0 and math.hypot(c1[0] - L[0], c1[1] - L[1]) > RE > math.hypot(c2[0] - L[0], c2[1] - L[1])
                    check(f"{bh[:8]} 3.4 deg off the line: the main image outside the Einstein ring, the second inside it, on the other side", ok, [c1, c2, L, RE])
            t = await pg.evaluate("""async () => { paused = false; const f = starsDraw; const ts = []; starsDraw = function (...a) { const t0 = performance.now(); const r = f.apply(this, a); if (a[0] !== 'point') ts.push(performance.now() - t0); return r; };
              await new Promise(r => setTimeout(r, 2000)); starsDraw = f; ts.sort((a, b) => a - b); return [ts.length, ts[ts.length >> 1], ts[Math.floor(0.95 * ts.length)]]; }""")
            check(f'{bh[:8]}: the stars drawn in a few ms (median under 5, 95% under 15: v150, a busy machine\'s stalls allowed for)', t[0] > 10 and t[1] < 5 and t[2] < 15, t)
        # (v139) the starts round the black holes: lined up with their companions a quarter of an orbit on (at 1 s/s)
        for bh, st in [('Gaia BH1 (black hole)', 'Gaia BH1 star'), ('Gaia BH3 (black hole)', 'Gaia BH3 star'), ('Cygnus X-1 (black hole)', 'HDE 226868 (Cygnus X-1 supergiant)')]:
            await pg.keyboard.press('m'); await pg.wait_for_timeout(300)
            j = await pg.evaluate(f"starObjs().findIndex(o => o.name === {bh!r})"); js = await pg.evaluate(f"starObjs().findIndex(o => o.name === {st!r})")
            await pg.evaluate(f"selectLP('star:{j}')"); await pg.click('#launchBtn'); await pg.evaluate('paused = true')
            r = await pg.evaluate(f"""async () => {{ paused = true; await new Promise(r => setTimeout(r, 50)); setWarp(WARP_ONE); const C = SAT_CFG, kb = C.sun + 1 + {j}, ks = C.sun + 1 + {js};
              const ang = () => {{ const a = starPosRot(kb, flightTime, new Float64Array(6)), s = starPosRot(ks, flightTime, new Float64Array(6)); const u = [a[0] - ship.x, a[1] - ship.y, a[2] - ship.z], v = [s[0] - ship.x, s[1] - ship.y, s[2] - ship.z];
                return Math.acos(Math.min(1, (u[0] * v[0] + u[1] * v[1] + u[2] * v[2]) / Math.hypot(...u) / Math.hypot(...v))) * 57.2958; }};
              const st = starStartState({j}), P = 2 * Math.PI * st.orbit.r / st.orbit.v, T0 = flightTime; let mn = 1e9, at = 0;
              while (flightTime - T0 < 0.5 * P) {{ tick(); const g = ang(); if (g < mn) {{ mn = g; at = flightTime / P; }} }} paused = false; return [mn, at]; }}""")
            check(f'{bh[:10]}: its start lines its companion up behind it a quarter of an orbit on', r[0] < 0.5 and abs(r[1] - 0.25) < 0.02, r)
        # (v140) the ship between the star and the hole, looking at the hole (3/4 of an orbit on): the star behind the pilot is not drawn
        # over the screen (v139 filled it: A0620-00's mean brightness 249); only its second image, bent right round the hole, a thin ring by the shadow
        for bh, st in [('A0620-00 (black hole)', 'V616 Mon (A0620-00 donor)'), ('Cygnus X-1 (black hole)', 'HDE 226868 (Cygnus X-1 supergiant)')]:
            await pg.keyboard.press('m'); await pg.wait_for_timeout(300)
            j = await pg.evaluate(f"starObjs().findIndex(o => o.name === {bh!r})"); js = await pg.evaluate(f"starObjs().findIndex(o => o.name === {st!r})")
            await pg.evaluate(f"selectLP('star:{j}')"); await pg.click('#launchBtn'); await pg.evaluate("paused = true; setSas('centre')")
            r = await pg.evaluate(f"""async () => {{ const st = starStartState({j}), P = 2 * Math.PI * st.orbit.r / st.orbit.v; setWarp(WARP_ONE); while (flightTime < 0.75 * P) tick();
              paused = false; await new Promise(r => setTimeout(r, 150)); paused = true; const g = discLens.get(SAT_CFG.sun + 1 + {js}); const d = ctx.getImageData(0, 0, W, H).data; let s = 0; for (let q = 0; q < d.length; q += 64) s += d[q] + d[q + 1] + d[q + 2];
              return [s / (d.length / 64) / 3, g && g.prim, g && g.anti, g && g.fit2 && Math.sqrt(Math.abs(g.fit2[2] * g.fit2[5] - g.fit2[3] * g.fit2[4]))]; }}""")
            check(f"{bh[:10]}: between it and its star, the star (behind) does not fill the view", r[0] < 60 and r[1] is False, r)
        # (v142) the hole crossing the middle of Cygnus X-1's supergiant (lined up, then 1.8 deg either side): the light's middle on the
        # screen moves smoothly (v141: it jumped ~32 px as the hole crossed: the glare and bloom were round the image of the disc's centre,
        # which jumps across the Einstein ring)
        await pg.keyboard.press('m'); await pg.wait_for_timeout(300)
        jb = await pg.evaluate("starObjs().findIndex(o => o.name === 'Cygnus X-1 (black hole)')"); js = await pg.evaluate("starObjs().findIndex(o => o.name === 'HDE 226868 (Cygnus X-1 supergiant)')")
        await pg.evaluate(f"window.__jb = {jb}; window.__js = {js}"); await pg.evaluate(f"selectLP('star:{jb}')"); await pg.click('#launchBtn'); await pg.wait_for_timeout(800)
        cs = []
        for off in [x * 0.004 for x in range(-8, 9)]:
            await pg.evaluate(f"({SETUP})({off})"); await pg.evaluate("(() => { const a = starPosRot(SAT_CFG.sun + 1 + window.__jb, flightTime, new Float64Array(6)); setNose([a[0] - ship.x, a[1] - ship.y, a[2] - ship.z]); })()")
            c = await pg.evaluate("""async () => { for (let i = 0; i < 3; i++) await new Promise(r => requestAnimationFrame(r)); const d = ctx.getImageData(0, 0, W, H).data, w = Math.round(W * dpr); let s = 0, sx = 0, sy = 0;
              for (let y = 0; y < H; y += 2) for (let x = 0; x < W; x += 2) { const q = 4 * (y * w + x), v = d[q] + d[q + 1] + d[q + 2]; s += v; sx += v * x; sy += v * y; } return [sx / s, sy / s]; }""")
            cs.append(c)
        jump = max(math.hypot(cs[i + 1][0] - cs[i][0], cs[i + 1][1] - cs[i][1]) for i in range(len(cs) - 1))
        check('Cygnus X-1: the hole crossing the middle of its star, the light on the screen moves smoothly (no step over 6 px)', jump < 6, [round(jump, 1), [[round(v) for v in c] for c in cs]])
        # (v143) the hole on the limb of Cygnus X-1's supergiant (just inside, on it, just outside): the outlines of both images are smooth
        # on the screen, no straight step over 8 px (v142: the limb's few points near the hole spread round the Einstein ring, steps of ~100 px)
        for frac in [0.97, 1.0, 1.03]:
            r = await pg.evaluate(f"""async () => {{ const C = SAT_CFG, kb = C.sun + 1 + window.__jb, ks = C.sun + 1 + window.__js, o = satObj(ks);
              const lim = (off) => {{ ({SETUP})(off); const a = starPosRot(kb, flightTime, new Float64Array(6)), s = starPosRot(ks, flightTime, new Float64Array(6));
                const u = [a[0] - ship.x, a[1] - ship.y, a[2] - ship.z], v = [s[0] - ship.x, s[1] - ship.y, s[2] - ship.z], dv = Math.hypot(...v);
                return Math.acos(Math.min(1, (u[0] * v[0] + u[1] * v[1] + u[2] * v[2]) / Math.hypot(...u) / dv)) - {frac} * Math.asin(o.a / KPC / dv); }};
              let lo = 0, hi = 0.6; for (let i = 0; i < 40; i++) {{ const m = 0.5 * (lo + hi); if (lim(m) < 0) lo = m; else hi = m; }} lim(lo);
              const a = starPosRot(kb, flightTime, new Float64Array(6)); setNose([a[0] - ship.x, a[1] - ship.y, a[2] - ship.z]);
              for (let i = 0; i < 3; i++) await new Promise(r => requestAnimationFrame(r));
              const g = discLens.get(ks); if (!g) return null;
              const mx = (P, n) => {{ let m = 0; for (let i = 0, j = n - 1; i < n; j = i++) {{ const x0 = P[2 * j], y0 = P[2 * j + 1], x1 = P[2 * i], y1 = P[2 * i + 1];
                if (x0 > 0 && x0 < W && y0 > 0 && y0 < H && x1 > 0 && x1 < W && y1 > 0 && y1 < H) m = Math.max(m, Math.hypot(x1 - x0, y1 - y0)); }} return m; }};
              return [lo, g.n1, g.n2, mx(discPts, g.n1), g.n2 ? mx(discPts2, g.n2) : 0]; }}""")
            check(f"Cygnus X-1: the hole at {frac} of the star's radius from its centre: its images' outlines smooth (no step over 8 px)", r and r[3] < 8 and r[4] < 8, r)
        # (v147) the hole coming over the limb of Cygnus X-1's supergiant and in (2.0 to 0 of its radius from its middle, steps of 0.1):
        # the bloom's size steady (v146: 268 to 455 px at once as the hole came within reach) and the screen's brightness without a step
        # beyond the steady rise as the disc comes into view (v146: +56 of 255 at once); the images' shading keeps the white middle
        rows = []
        for frac in [round(2.0 - 0.1 * i, 2) for i in range(21)]:
            rows.append(await pg.evaluate(f"""async () => {{ const C = SAT_CFG, kb = C.sun + 1 + window.__jb, ks = C.sun + 1 + window.__js, o = satObj(ks);
              const lim = (off) => {{ ({SETUP})(off); const a = starPosRot(kb, flightTime, new Float64Array(6)), s = starPosRot(ks, flightTime, new Float64Array(6));
                const u = [a[0] - ship.x, a[1] - ship.y, a[2] - ship.z], v = [s[0] - ship.x, s[1] - ship.y, s[2] - ship.z], dv = Math.hypot(...v);
                return Math.acos(Math.min(1, (u[0] * v[0] + u[1] * v[1] + u[2] * v[2]) / Math.hypot(...u) / dv)) - {frac} * Math.asin(o.a / KPC / dv); }};
              let lo = 0, hi = 1.2; if ({frac} > 0) {{ for (let i = 0; i < 50; i++) {{ const m = 0.5 * (lo + hi); if (lim(m) < 0) lo = m; else hi = m; }} }} lim(lo);
              const a = starPosRot(kb, flightTime, new Float64Array(6)); setNose([a[0] - ship.x, a[1] - ship.y, a[2] - ship.z]);
              for (let i = 0; i < 3; i++) await new Promise(r => requestAnimationFrame(r));
              const d = ctx.getImageData(0, 0, ctx.canvas.width, ctx.canvas.height).data; let s = 0, n = 0, nw = 0; for (let q = 0; q < d.length; q += 16) {{ s += d[q] + d[q + 1] + d[q + 2]; n++; if (d[q] > 240 && d[q + 1] > 240 && d[q + 2] > 240) nw++; }}
              const gl = discGlare.get(ks); return [{frac}, s / n / 3, gl ? gl[2] : 0, nw / n]; }}"""))
        bl = [r[2] for r in rows]; br = [r[1] for r in rows]; stp = max(abs(br[i + 1] - br[i]) for i in range(len(br) - 1))
        check('Cygnus X-1: the hole over the limb and in: the bloom steady (within 5%), the brightness without a jump (no step over 10)', max(bl) / min(bl) < 1.05 and stp < 10, [[round(r[0], 1), round(r[1]), round(r[2]), round(r[3], 3)] for r in rows[::4]] + [round(stp, 1)])
        check('... and the lensed images keep the star\'s white middle (white pixels on both sides of the limb)', all(r[3] > 0.01 for r in rows if r[0] <= 1.4), [round(r[3], 3) for r in rows])
        check('no page errors', not errs, errs[:3])
        print(f"{sum(res)}/{len(res)} passed"); sys.exit(0 if all(res) else 1)
if __name__ == "__main__": asyncio.run(main())
