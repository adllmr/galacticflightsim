import asyncio, json
from playwright.async_api import async_playwright
JS = r"""async ([name, rpc]) => {
  const k = SAT_DATA.findIndex(o => o.name === name), C = SAT_CFG, o = new Float64Array(6);
  satAtRot(satNow, k, flightTime, o);
  const r = rpc * PC, M = C.mb[k], aa = C.a[k], vc = C.kind[k] === 0 ? Math.sqrt(M * r * r / (r * r + aa * aa) ** 1.5) : Math.sqrt(C.m[k] * r) / (r + aa);
  // relative velocity set in the inertial frame, then converted to the simulation's (rotating) frame
  const oi = satAt(satNow, k, flightTime, new Float64Array(6)), th = C.Om * flightTime, c = Math.cos(th), sn = Math.sin(th);
  const xi = oi[0] + r * c, yi = oi[1] + r * sn, vxi = oi[3] - vc * sn, vyi = oi[4] + vc * c;
  ship.x = c * xi + sn * yi; ship.y = -sn * xi + c * yi; ship.z = oi[2];
  const rvx = c * vxi + sn * vyi, rvy = -sn * vxi + c * vyi;
  ship.vx = rvx + C.Om * ship.y; ship.vy = rvy - C.Om * ship.x; ship.vz = oi[5];
  shipJumps++; pathDirty = true; path.count = 0;
  setWarp(WARP_LEVELS.length - 1); await new Promise(res => setTimeout(res, 300));
  paused = true; const d = []; let rmin = 1e9, rmax = 0;
  const T0 = flightTime;
  for (let n = 0; n < (rpc > 100 ? 180 : 3000); n++) { tick(); satAtRot(satNow, k, flightTime, o); const dd = Math.hypot(ship.x - o[0], ship.y - o[1], ship.z - o[2]) / PC; rmin = Math.min(rmin, dd); rmax = Math.max(rmax, dd); }
  paused = false;
  const torb = 2 * Math.PI * r / vc * UNIT_S / 3.156e7;
  return { name, start_pc: rpc, vcirc_kms: +(vc * KMS).toFixed(2), orbit_yr: Math.round(torb), warp: WARP_NAMES[warpEff], why: warpWhy, flown_orbits: +((flightTime - T0) * UNIT_S / 3.156e7 / torb).toFixed(1), r_min_pc: +rmin.toFixed(2), r_max_pc: +rmax.toFixed(2) };
}"""
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(); pg = await b.new_page(); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
        await pg.goto('http://localhost:8765/index.html'); await pg.wait_for_timeout(400)
        await pg.keyboard.press('6'); await pg.click('#launchBtn'); await pg.wait_for_timeout(500)
        for args in [['NGC 5139', 20], ['NGC 104', 10], ['Fornax', 1000], ['LMC', 8700]]:
            print(await pg.evaluate(JS, args))
        print('errors', errs); await b.close()
asyncio.run(main())
