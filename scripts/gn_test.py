"""Sgr A*'s and the stellar black holes' gravity as general relativity's (v145): the generalised Newtonian law of Tejeda & Rosswog
(2013), flown by the app's own integrator (its velocity terms in an implicit kick). A circular orbit at 30 r_s keeps its radius; just
outside the innermost stable orbit (3.2 r_s, nudged) stays, just inside (2.9 r_s) falls in; the plunging start reaches 3 r_s and whirls
160 degrees round at each pass; along it the law's own energy and angular momentum are kept. A ship round Gaia BH1 at 500 r_s stays
there. The map: the orbits within binaries drawn, and the effective-potential contours in a body's frame too (v145)."""
import asyncio, sys
from playwright.async_api import async_playwright
RUN = """const AU = AU_KPC / KPC, M = MW.Mbh, rs = MW_RS, wr = (x) => Math.atan2(Math.sin(x), Math.cos(x));
  const run = (st, maxPeris, tmax, fac, cons) => { const s = { ...st, a, Om: Omega, OmD: 0, th: 0 }; let rp = [], peris = [], t = 0, rmin = 1e99, rmax = 0, n = 0, dE = 0, dH = 0, E0 = null, H0 = null;
    const EH = () => { const c = Math.cos(s.th), sn = Math.sin(s.th), x = c * s.x - sn * s.y, y = sn * s.x + c * s.y, z = s.z, ux = s.vx - Omega * s.y, uy = s.vy + Omega * s.x, vx = c * ux - sn * uy, vy = sn * ux + c * uy, vz = s.vz;
      const r = Math.hypot(x, y, z), vr = (x * vx + y * vy + z * vz) / r, vt2 = vx * vx + vy * vy + vz * vz - vr * vr, f = r / (r - rs);
      return [0.5 * (f * f * vr * vr + f * vt2) - M / r + phiMW(s.x, s.y, a, s.z, false), f * r * Math.sqrt(vt2)]; };
    while (peris.length < maxPeris && t < tmax && n < 4e6) { const r = Math.hypot(s.x, s.y, s.z), v = Math.hypot(s.vx - Omega * s.y, s.vy + Omega * s.x, s.vz), h = fac * r / v;
      integrate(s, 1, h); t += h; n++; const c = Math.cos(s.th), sn = Math.sin(s.th), rr = Math.hypot(s.x, s.y, s.z);
      if (cons) { const [E, H] = EH(); if (E0 === null) { E0 = E; H0 = H; } dE = Math.max(dE, Math.abs(E - E0) / (M / rs)); dH = Math.max(dH, Math.abs(H / H0 - 1)); }
      rmin = Math.min(rmin, rr); rmax = Math.max(rmax, rr); if (rr < 1.5 * rs) return { lost: true, t, rmin: rmin / rs };
      rp.push([rr, Math.atan2(sn * s.x + c * s.y, c * s.x - sn * s.y)]); if (rp.length > 3) rp.shift();
      if (rp.length === 3 && rp[1][0] < rp[0][0] && rp[1][0] <= rp[2][0]) { const [a0, a1, a2] = rp.map(q => q[0]), d = (a0 - a2) / (2 * (a0 - 2 * a1 + a2));
        peris.push([rp[1][1] + d * (d > 0 ? wr(rp[2][1] - rp[1][1]) : wr(rp[1][1] - rp[0][1])), a1 / rs]); } }
    return { peris, rmin: rmin / rs, rmax: rmax / rs, n, t, dE, dH }; };"""
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=['--use-gl=swiftshader']); pg = await b.new_page(viewport={'width': 1440, 'height': 860}); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        res = []
        def check(name, ok, info=''): res.append(bool(ok)); print(('PASS ' if ok else 'FAIL ') + name, info, flush=True)
        await pg.goto('http://localhost:8765/index.html'); await pg.wait_for_timeout(1500)
        r = await pg.evaluate("(() => { " + RUN + """ const st = sgraState(), v = Math.hypot(st.vx - Omega * st.y, st.vy + Omega * st.x); const R = run(st, 1e9, 3 * 2 * Math.PI * 30 * rs / v, 3e-4); return [R.rmin, R.rmax]; })()""")
        check('circular orbit at 30 r_s: radius kept to 1e-4 over 3 orbits', abs(r[0] - 30) < 3e-3 and abs(r[1] - 30) < 3e-3, r)
        r = await pg.evaluate("(() => { " + RUN + """ const out = []; for (const R0 of [3.2, 2.9]) { const R = R0 * rs; grav(0, -R, a, 0); const v = Math.sqrt(-(gY * -R) * R / (R - 1.5 * rs)) * (1 - 1e-4);
          const q = run({ x: 0, y: -R, z: 0, vx: v + Omega * -R, vy: 0, vz: 0 }, 1e9, 40 * 2 * Math.PI * R / v, 3e-4); out.push(q.lost ? 'lost' : q.rmin); } return out; })()""")
        check('innermost stable orbit at 3 r_s: nudged at 3.2 r_s it stays; at 2.9 r_s it falls in', r[0] != 'lost' and r[0] > 3.15 and r[1] == 'lost', r)
        r = await pg.evaluate("(() => { " + RUN + """ const q = run(sgraEccState(), 2, 1e9, 3e-4, true); return [q.peris.map(p => p[1]), q.peris.length > 1 ? wr(q.peris[1][0] - q.peris[0][0]) * 180 / Math.PI : null, q.dE, q.dH, q.rmax * rs / AU]; })()""")
        check('plunging orbit: pericentres at 3.00 r_s, whirling 155-165 degrees round each pass, apocentre 2,000 AU', all(abs(x - 3) < 0.02 for x in r[0]) and r[1] is not None and 155 < abs(r[1]) < 165 and abs(r[4] - 2000) < 5, r)
        check("along it, the law's energy (within 1e-5 of GM/r_s, at the pericentre passage) and angular momentum (1e-6) are kept", r[2] < 1e-5 and r[3] < 1e-6, r[2:4])
        # round Gaia BH1, 500 r_s, two orbits
        await pg.keyboard.press('m'); await pg.wait_for_timeout(300)
        j = await pg.evaluate("starObjs().findIndex(o => o.name === 'Gaia BH1 (black hole)')")
        await pg.evaluate(f"selectLP('star:{j}')"); await pg.click('#launchBtn'); await pg.wait_for_timeout(800)
        r = await pg.evaluate(f"""(() => {{ paused = true; const C = SAT_CFG, k = C.sun + 1 + {j}, st = starStartState({j}), P = 2 * Math.PI * st.orbit.r / st.orbit.v, rs = 0.5 * C.a[k]; setWarp(WARP_ONE);
          const T0 = flightTime; let dmin = 1e9, dmax = 0; while (flightTime - T0 < 2 * P) {{ tick(); starPosRot(k, flightTime, satTmpP); const d = Math.hypot(ship.x - satTmpP[0], ship.y - satTmpP[1], ship.z - satTmpP[2]) / rs; dmin = Math.min(dmin, d); dmax = Math.max(dmax, d); }}
          paused = false; return [dmin, dmax, shipLost]; }})()""")
        check('round Gaia BH1 (500 r_s, circular in the law): kept within 1% for two orbits', 495 < r[0] and r[1] < 505 and not r[2], r)
        # the map: orbits within binaries; contours in a body's frame
        await pg.keyboard.press('m'); await pg.wait_for_timeout(300)
        j = await pg.evaluate("starObjs().findIndex(o => o.name === 'Castor')")
        await pg.evaluate(f"selectLP('star:{j}')"); await pg.click('#launchBtn'); await pg.wait_for_timeout(1000)
        r = await pg.evaluate("""(async () => { viewMode = 'map'; mapZoomAt(userZoom * (Math.min(W, H) / 2 / (300 * AU_KPC / KPC)) / scale, W / 2, H / 2);
          const f = ctx.stroke.bind(ctx); let n = 0; const d0 = drawBinOrbits; drawBinOrbits = function (...a) { const s0 = ctx.stroke; let m = 0; ctx.stroke = function () { m++; return s0.apply(this, arguments); }; const r = d0.apply(this, a); ctx.stroke = s0; n += m; return r; };
          const sc = strokeContours; let nc = 0; strokeContours = function (...a) { nc++; return sc.apply(this, a); };
          mapZoomAt(userZoom / 3e6, W / 2, H / 2); await new Promise(r => setTimeout(r, 300)); const ncFar = nc;
          mapZoomAt(userZoom * 3e6, W / 2, H / 2); n = 0; await new Promise(r => setTimeout(r, 300));
          drawBinOrbits = d0; strokeContours = sc; return [n, ncFar, FR.k >= 0]; })()""")
        check("the map round Castor: its stars' orbits drawn; zoomed out in its frame, the contours drawn", r[0] > 0 and r[1] > 0 and r[2], r)
        check('no page errors', not errs, errs[:3])
        print(f"{sum(res)}/{len(res)} passed"); sys.exit(0 if all(res) else 1)
if __name__ == "__main__": asyncio.run(main())
