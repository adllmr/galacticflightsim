"""Stars of the clusters and dwarf galaxies: place the ship near objects (comoving), look at their
centres, and report the star pool (counts, magnitude limit, stars on screen) with screenshots."""
import asyncio, json, sys
from playwright.async_api import async_playwright
OUT = sys.argv[1] if len(sys.argv) > 1 else '.'
PLACE = r"""async ([name, rpc, dir, warp, look]) => {
  const k = SAT_DATA.findIndex(o => o.name === name), C = SAT_CFG;
  const oi = satAt(satNow, k, flightTime, new Float64Array(6)), th = C.Om * flightTime, c = Math.cos(th), sn = Math.sin(th);
  const n = Math.hypot(...dir), r = rpc * PC, xi = oi[0] + r * dir[0] / n, yi = oi[1] + r * dir[1] / n, zi = oi[2] + r * dir[2] / n;
  ship.x = c * xi + sn * yi; ship.y = -sn * xi + c * yi; ship.z = zi;
  const rvx = c * oi[3] + sn * oi[4], rvy = -sn * oi[3] + c * oi[4];
  ship.vx = rvx + C.Om * ship.y; ship.vy = rvy - C.Om * ship.x; ship.vz = oi[5];
  // nose at the object's centre (or along `look`, in the simulation frame), roof roughly +z
  const o = satAtRot(satNow, k, flightTime, new Float64Array(6));
  let F = look || [o[0] - ship.x, o[1] - ship.y, o[2] - ship.z]; const fn = Math.hypot(...F); F = F.map(v => v / fn);
  let U = [0, 0, 1]; const d = U[0] * F[0] + U[1] * F[1] + U[2] * F[2]; U = U.map((v, i) => v - d * F[i]); let un = Math.hypot(...U);
  if (un < 1e-6) { U = [1, 0, 0]; un = 1; } U = U.map(v => v / un);
  const R = [U[1] * F[2] - U[2] * F[1], U[2] * F[0] - U[0] * F[2], U[0] * F[1] - U[1] * F[0]];
  ship.fx = F[0]; ship.fy = F[1]; ship.fz = F[2]; ship.ux = U[0]; ship.uy = U[1]; ship.uz = U[2]; ship.rx = R[0]; ship.ry = R[1]; ship.rz = R[2];
  ship.wy = ship.wp = ship.wr = 0;
  shipJumps++; pathDirty = true; path.count = 0;
  setWarp(WARP_NAMES.indexOf(warp));
  await new Promise(res => setTimeout(res, 2500));
  const bins = []; for (const I of sst.info.values()) bins.push([SAT_DATA[I.k].name, Array.from(I.count).reduce((a, b) => a + b, 0), Math.round(Array.from(I.target).reduce((a, b) => a + b, 0)), I.frozen]);
  return { name, rpc, n: sst.n, mlim: +sst.mlim.toFixed(2), shown: sst.shown, active: bins, eff: WARP_NAMES[warpEff], mwStars: sky2.n, mapMass: !!skyGlow.mass };
}"""
CASES = [
    ('omega_cen_50pc', ['NGC 5139', 50, [1, 0.3, 0.2], '1 kyr/s', None]),
    ('omega_cen_inside_3pc', ['NGC 5139', 3, [1, 0.3, 0.2], '1 yr/s', None]),
    ('47tuc_300pc', ['NGC 104', 300, [0.2, 1, 0.3], '1 kyr/s', None]),
    ('fornax_1kpc', ['Fornax', 1000, [0.3, 0.2, 1], '1 kyr/s', None]),
    ('lmc_inside_2kpc', ['LMC', 2000, [1, 0, 0], '1 kyr/s', None]),
    ('lmc_from_25kpc', ['LMC', 25000, [0.3, 1, 0.5], '1 kyr/s', None]),
]
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=['--use-gl=swiftshader'])
        pg = await b.new_page(viewport={'width': 900, 'height': 600}); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e))); pg.on('console', lambda m: errs.append(m.text) if m.type == 'error' else None)
        await pg.goto('http://localhost:8765/index.html'); await pg.wait_for_timeout(500)
        await pg.keyboard.press('6'); await pg.click('#launchBtn'); await pg.wait_for_timeout(1200)
        await pg.evaluate("setView('pilot')"); await pg.wait_for_timeout(500)
        print('at the Sun:', await pg.evaluate("({ n: sst.n, active: sst.info.size })"))
        # from the Sun, looking between the Magellanic Clouds
        await pg.evaluate("""() => { const o = satAtRot(satNow, SAT_DATA.findIndex(q => q.name === 'LMC'), flightTime, new Float64Array(6)), o2 = satAtRot(satNow, SAT_DATA.findIndex(q => q.name === 'SMC'), flightTime, new Float64Array(6));
          let F = [0.5 * (o[0] + o2[0]) - ship.x, 0.5 * (o[1] + o2[1]) - ship.y, 0.5 * (o[2] + o2[2]) - ship.z]; const n = Math.hypot(...F); F = F.map(v => v / n);
          let U = [0, 0, 1]; const d = F[2]; U = U.map((v, i) => v - d * F[i]); const un = Math.hypot(...U); U = U.map(v => v / un);
          const R = [U[1] * F[2] - U[2] * F[1], U[2] * F[0] - U[0] * F[2], U[0] * F[1] - U[1] * F[0]];
          ship.fx = F[0]; ship.fy = F[1]; ship.fz = F[2]; ship.ux = U[0]; ship.uy = U[1]; ship.uz = U[2]; ship.rx = R[0]; ship.ry = R[1]; ship.rz = R[2]; glowAtt = null; }""")
        await pg.wait_for_timeout(2500); await pg.screenshot(path=f'{OUT}/sst_sun_magellanic.png')
        for tag, args in CASES:
            r = await pg.evaluate(PLACE, args); print(json.dumps(r))
            await pg.screenshot(path=f'{OUT}/sst_{tag}.png')
        print('errors', errs[:5]); await b.close()
asyncio.run(main())
