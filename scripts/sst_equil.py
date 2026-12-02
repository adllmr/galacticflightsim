"""Equilibrium of the stars' initial conditions: 2,000 stars drawn from each object's full stellar
distribution (positions and velocities as the pool draws them), followed in the object's gravity for
~8 dynamical times at its scale radius; Lagrangian radii (10/50/90%) and rms speed before and after."""
import asyncio, json, sys
from playwright.async_api import async_playwright
JS = r"""(name) => {
  sstInit(); const k = SAT_DATA.findIndex(o => o.name === name), C = SAT_CFG, S = SST, N = 2000;
  sst.info.set(k, sstNewInfo(k));
  const p = new Float64Array(3 * N), v = new Float64Array(3 * N), tmp = [0, 0, 0];
  for (let j = 0; j < N; j++) { sstProfilePos(k, tmp); p.set(tmp, 3 * j); sstVelocity(k, tmp[0], tmp[1], tmp[2], v, 3 * j); }
  const a = S.aS[k], m = S.kind[k] === 0 ? C.m[k] * plumFrac(a, C.a[k]) : Math.min(C.m[k] * a * a / ((a + C.a[k]) ** 2), C.mb[k]);
  const tdyn = Math.sqrt(a * a * a / m), T = 8 * tdyn, dt = 0.01 * tdyn, acc = new Float64Array(3);
  const lag = () => { const r = []; let K = 0, z2 = 0; for (let j = 0; j < N; j++) { const o = 3 * j; r.push(Math.hypot(p[o], p[o + 1], p[o + 2])); K += v[o] ** 2 + v[o + 1] ** 2 + v[o + 2] ** 2;
      if (S.kind[k] === 2) { const A = sstDiscAxes(k); z2 += (p[o] * A.n[0] + p[o + 1] * A.n[1] + p[o + 2] * A.n[2]) ** 2; } }
    r.sort((x, y) => x - y); const f = (q) => +(r[Math.floor(q * N)] / PC).toFixed(1);
    return { r10: f(0.1), r50: f(0.5), r90: f(0.9), vrms: +(Math.sqrt(K / N) * KMS).toFixed(1), ...(S.kind[k] === 2 ? { zrms_pc: +(Math.sqrt(z2 / N) / PC).toFixed(0) } : {}) }; };
  const before = lag();
  for (let t = 0; t < T; t += dt) for (let j = 0; j < N; j++) { const o = 3 * j;
    acc.fill(0); satPull(C, k, p[o], p[o + 1], p[o + 2], acc); for (let q = 0; q < 3; q++) v[o + q] += 0.5 * dt * acc[q];
    for (let q = 0; q < 3; q++) p[o + q] += dt * v[o + q];
    acc.fill(0); satPull(C, k, p[o], p[o + 1], p[o + 2], acc); for (let q = 0; q < 3; q++) v[o + q] += 0.5 * dt * acc[q]; }
  sst.info.delete(k);
  return { name, kind: ['Plummer DF', 'Jeans tracer', 'disc'][S.kind[k]], t_Myr: +(T * MYR).toFixed(1), before, after: lag() };
}"""
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(); pg = await b.new_page(); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        await pg.goto('http://localhost:8765/index.html'); await pg.wait_for_timeout(500)
        await pg.keyboard.press('6'); await pg.click('#launchBtn'); await pg.wait_for_timeout(1000)
        for nm in (sys.argv[1:] or ['NGC 5139', 'NGC 104', 'Fornax', 'Draco', 'Sculptor', 'SMC', 'LMC']):
            print(json.dumps(await pg.evaluate(JS, nm)))
        print('errors', errs); await b.close()
asyncio.run(main())
