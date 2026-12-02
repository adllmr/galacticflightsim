import asyncio, json
from playwright.async_api import async_playwright
JS = r"""
(Eg) => {
  const phi0 = phiMW(0, 0, a, 0, false), R = 30 * MW_RS;
  function start() { const x = 0, y = -R, P = phiMW(x, y, a, 0, true), v = Math.sqrt(2 * (phi0 + Eg - P));
    return { x, y, z: 0, vx: v + Omega * y, vy: -Omega * x, vz: 0, a, Om: Omega, OmD: 0, th: 0, gOK: false }; }
  const T = [50, 150, 300, 600].map(m => m / MYR), res = {};
  for (const fac of [1, 0.5, 0.25, 0.125]) {          // step = fac * dt * timeScale(current position)
    const s = start(); let t = 0, k = 0, rmin = 1e9, rmax = 0; const pos = [];
    while (k < T.length) { const h = fac * dt * timeScale(s.x, s.y, s.z); integrate(s, 1, h); t += h;
      const r = Math.hypot(s.x, s.y, s.z); if (t > 5) rmin = Math.min(rmin, r); rmax = Math.max(rmax, r);
      if (t >= T[k]) { pos.push([s.x * KPC, s.y * KPC]); k++; } }
    res[fac] = { pos, rmin_pc: +(rmin * KPC * 1000).toFixed(3), rmax_kpc: +(rmax * KPC).toFixed(2) };
  }
  const ref = res[0.125].pos;
  return Object.fromEntries(Object.entries(res).map(([f, r]) => [f, { rmin_pc: r.rmin_pc, rmax_kpc: r.rmax_kpc, err_kpc: r.pos.map((p, i) => +Math.hypot(p[0] - ref[i][0], p[1] - ref[i][1]).toFixed(3)) }]));
}"""
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(); pg = await b.new_page()
        await pg.goto('http://localhost:8765/index.html'); await pg.wait_for_timeout(400)
        await pg.keyboard.press('3'); await pg.click('#launchBtn'); await pg.wait_for_timeout(800)
        for Eg in [1.0, 2.5]:
            print(Eg, json.dumps(await pg.evaluate(JS, Eg)))
        await b.close()
asyncio.run(main())
