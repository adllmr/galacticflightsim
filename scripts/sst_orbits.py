"""Stars of a cluster / dwarf / the LMC disc: energy conservation of their orbits (leapfrog in the
object's potential) and equilibrium (mean radius and kinetic energy of the pool's stars stay put)."""
import asyncio, json
from playwright.async_api import async_playwright
JS = r"""async ([name, rpc, warp, ticks]) => {
  const k = SAT_DATA.findIndex(o => o.name === name), C = SAT_CFG;
  const oi = satAt(satNow, k, flightTime, new Float64Array(6)), th = C.Om * flightTime, c = Math.cos(th), sn = Math.sin(th);
  const r = rpc * PC, xi = oi[0] + r, yi = oi[1], zi = oi[2];
  ship.x = c * xi + sn * yi; ship.y = -sn * xi + c * yi; ship.z = zi;
  const rvx = c * oi[3] + sn * oi[4], rvy = -sn * oi[3] + c * oi[4];
  ship.vx = rvx + C.Om * ship.y; ship.vy = rvy - C.Om * ship.x; ship.vz = oi[5];
  shipJumps++; pathDirty = true; path.count = 0; setWarp(WARP_NAMES.indexOf(warp));
  await new Promise(res => setTimeout(res, 800)); paused = true;
  const phi = (x, y, z) => { const rr = Math.hypot(x, y, z), a = C.a[k]; if (C.kind[k] === 0) return -C.m[k] / Math.sqrt(rr * rr + a * a); if (rr >= C.rt[k]) return -C.mb[k] / rr - (C.m[k] / (C.rt[k] + a) - C.mb[k] / C.rt[k]); return -C.m[k] / (rr + a); };
  // follow 200 stars by identity: tag them through their position (the pool reorders on removals)
  const tag = new Map(); for (let i = 0; i < Math.min(200, sst.n); i++) { const o = 3 * i; tag.set(sst.p[o], { i, E0: 0.5 * (sst.v[o] ** 2 + sst.v[o + 1] ** 2 + sst.v[o + 2] ** 2) + phi(sst.p[o], sst.p[o + 1], sst.p[o + 2]) }); }
  const stats = () => { let R = 0, K = 0, n = 0; for (let i = 0; i < sst.n; i++) { if (sst.obj[i] !== k) continue; const o = 3 * i; R += Math.hypot(sst.p[o], sst.p[o + 1], sst.p[o + 2]); K += sst.v[o] ** 2 + sst.v[o + 1] ** 2 + sst.v[o + 2] ** 2; n++; } return [+(R / n / PC).toFixed(2), +(Math.sqrt(K / n) * KMS).toFixed(2), n]; };
  const s0 = stats(), idx = [...tag.values()].map(q => q.i), E0 = [...tag.values()].map(q => q.E0), P0 = idx.map(i => [sst.p[3 * i], sst.p[3 * i + 1], sst.p[3 * i + 2]]);
  // a fixed sample, integrated by the same code path but untouched by pool upkeep: copy them out and step alone
  const p = new Float64Array(3 * idx.length), v = new Float64Array(3 * idx.length);
  idx.forEach((i, j) => { for (let q = 0; q < 3; q++) { p[3 * j + q] = sst.p[3 * i + q]; v[3 * j + q] = sst.v[3 * i + q]; } });
  const I = sst.info.get(k), h = Dt, ns = Math.max(1, Math.ceil(h / I.hmax)), dt = h / ns, acc = new Float64Array(3);
  const t0 = flightTime;
  for (let n = 0; n < ticks; n++) {
    tick();
    for (let j = 0; j < idx.length; j++) { const o = 3 * j; for (let s = 0; s < ns; s++) {
      acc.fill(0); satPull(C, k, p[o], p[o + 1], p[o + 2], acc); for (let q = 0; q < 3; q++) v[o + q] += 0.5 * dt * acc[q];
      for (let q = 0; q < 3; q++) p[o + q] += dt * v[o + q];
      acc.fill(0); satPull(C, k, p[o], p[o + 1], p[o + 2], acc); for (let q = 0; q < 3; q++) v[o + q] += 0.5 * dt * acc[q]; } }
  }
  let worst = 0, med = []; for (let j = 0; j < idx.length; j++) { const o = 3 * j, E = 0.5 * (v[o] ** 2 + v[o + 1] ** 2 + v[o + 2] ** 2) + phi(p[o], p[o + 1], p[o + 2]); const e = Math.abs(E / E0[j] - 1); worst = Math.max(worst, e); med.push(e); }
  med.sort((x, y) => x - y);
  const tcross = I.hmax / 0.025 * UNIT_S / 3.156e7;
  paused = false;
  return { name, warp, frozen: I.frozen, substeps: ns, flown_yr: +((flightTime - t0) * UNIT_S / 3.156e7).toFixed(0), core_dyn_time_yr: Math.round(tcross),
           energy_err_median: med[med.length >> 1].toExponential(1), energy_err_worst: worst.toExponential(1), pool_before_mean_r_pc_vrms_n: s0, pool_after: stats() };
}"""
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(); pg = await b.new_page(); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        await pg.goto('http://localhost:8765/index.html'); await pg.wait_for_timeout(500)
        await pg.keyboard.press('6'); await pg.click('#launchBtn'); await pg.wait_for_timeout(1200)
        await pg.evaluate("setView('pilot')")
        for args in [['NGC 5139', 60, '100 kyr/s', 1500], ['NGC 104', 40, '100 kyr/s', 1500], ['Fornax', 800, '10 Myr/s', 1500], ['LMC', 3000, '10 Myr/s', 1500]]:
            print(json.dumps(await pg.evaluate(JS, args)))
        print('errors', errs); await b.close()
asyncio.run(main())
