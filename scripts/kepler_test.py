"""Orbits round a star are Kepler ellipses (v128): round Aldebaran (radius 0.2 AU), pericentre 0.85 AU, apocentre ~4.5 AU (its
start, 20 radii out, with the speed cut there), over 10 orbits: the pericentre's direction (the eccentricity vector) turns by
under 0.2 degree (0.10: the variable step's leapfrog), and a and e are kept. Before, the star's pull was Plummer-softened by its radius at every distance: 8% short
at 0.85 AU, and the pericentre turned by degrees an orbit."""
import asyncio, sys
from playwright.async_api import async_playwright
EV = r"""((k) => { const o = satAtRot(satNow, k, flightTime, new Float64Array(6)), m = SAT_CFG.m[k], AU = AU_KPC / KPC;
  const r = [ship.x - o[0], ship.y - o[1], ship.z - o[2]], u = [ship.vx - Omega * ship.y - (o[3] - Omega * o[1]), ship.vy + Omega * ship.x - (o[4] + Omega * o[0]), ship.vz - o[5]];
  const rr = Math.hypot(...r), v2 = u[0] ** 2 + u[1] ** 2 + u[2] ** 2, rv = r[0] * u[0] + r[1] * u[1] + r[2] * u[2];
  const e = [0, 1, 2].map(c => ((v2 - m / rr) * r[c] - rv * u[c]) / m), a = 1 / (2 / rr - v2 / m);
  return { a: a / AU, e: Math.hypot(...e), ang: Math.atan2(e[1], e[0]) * 180 / Math.PI, t_yr: flightTime * MYR * 1e6, P_yr: 2 * Math.PI * Math.sqrt(a ** 3 / m) * MYR * 1e6 }; })"""
async def main(port):
    async with async_playwright() as p:
        b = await p.chromium.launch(); pg = await b.new_page(viewport={'width': 1440, 'height': 860}); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        res = []
        def check(name, ok, info=''): res.append(bool(ok)); print(('PASS ' if ok else 'FAIL ') + name, info, flush=True)
        await pg.goto(f'http://localhost:{port}/index.html'); await pg.wait_for_timeout(1500)
        await pg.evaluate("selectLP('star:' + starObjs().findIndex(o => o.name === 'Aldebaran'))"); await pg.click('#launchBtn'); await pg.wait_for_timeout(1500)
        await pg.evaluate("PL_PHYS = null")   # (v167.40: Aldebaran b would pull the orbit round: the star's pull alone is tested)
        k = await pg.evaluate("SAT_CFG.sun + 1 + starObjs().findIndex(o => o.name === 'Aldebaran')")
        # at the start (an apocentre), the speed for a pericentre of 0.85 AU
        await pg.evaluate(f"""(() => {{ const k = {k}, o = satAtRot(satNow, k, flightTime, new Float64Array(6)), m = SAT_CFG.m[k], AU = AU_KPC / KPC;
          const r = [ship.x - o[0], ship.y - o[1], ship.z - o[2]], ra = Math.hypot(...r), rp = 0.85 * AU;
          const ui = [ship.vx - Omega * ship.y - (o[3] - Omega * o[1]), ship.vy + Omega * ship.x - (o[4] + Omega * o[0]), ship.vz - o[5]], ui0 = Math.hypot(...ui);
          const v = Math.sqrt(2 * m * rp / (ra * (ra + rp))), f = v / ui0;
          for (let c = 0; c < 3; c++) ui[c] *= f;
          ship.vx = ui[0] + o[3] - Omega * o[1] + Omega * ship.y; ship.vy = ui[1] + o[4] + Omega * o[0] - Omega * ship.x; ship.vz = ui[2] + o[5]; shipJumps++; pathDirty = true; }})()""")
        r0 = await pg.evaluate(f"({EV})({k})")
        r1 = await pg.evaluate(f"""async () => {{ paused = true; await new Promise(r => setTimeout(r, 50)); setWarp(warpCap()); const T = flightTime + 10 * {r0['P_yr']} / (MYR * 1e6);
          let n = 0; while (flightTime < T && n < 2e5) {{ tick(); n++; }} paused = false; return ({EV})({k}); }}""")
        turn = (r1['ang'] - r0['ang'] + 180) % 360 - 180
        check('round Aldebaran, peri 0.85 AU: a Kepler ellipse over 10 orbits (pericentre turned, deg; a, e kept)',
              abs(turn) < 0.2 and abs(r1['a'] / r0['a'] - 1) < 1e-3 and abs(r1['e'] - r0['e']) < 1e-3 and r1['t_yr'] - r0['t_yr'] > 9.9 * r0['P_yr'],
              {'turn_deg': round(turn, 5), 'a': [round(r0['a'], 4), round(r1['a'], 4)], 'e': [round(r0['e'], 5), round(r1['e'], 5)], 'P_yr': round(r0['P_yr'], 3), 'orbits': round((r1['t_yr'] - r0['t_yr']) / r0['P_yr'], 2)})
        check('no page errors', not errs, errs[:3])
        print(f"{sum(res)}/{len(res)} passed"); await b.close()
        sys.exit(0 if all(res) else 1)
asyncio.run(main(sys.argv[1] if len(sys.argv) > 1 else 8765))
