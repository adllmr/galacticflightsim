"""v163: time the background threads' maps in the page (main thread, the same functions): the coarse sky map 288 x 144 and the
sharp near-dust map 432 x 216 (the best of 3), at the Sun and 1.5 and 3 kpc from it in the plane. Usage: v163_bench.py [port]"""
import asyncio, sys
from playwright.async_api import async_playwright
PORT = sys.argv[1] if len(sys.argv) > 1 else '8765'
JS = """((off) => { const p = [ship.x + off, ship.y, ship.z], r = {};
  dustFrameSet(dustFrameAt(flightTime));
  const rM = skyRMax(), mass = massInSphere(rM, a);
  let m, d, t0; r.sky = 1e9; r.near = 1e9;
  for (let rep = 0; rep < 3; rep++) {
  t0 = performance.now(); m = skyMap(p[0], p[1], p[2], rM, a, 288, 144, 0, STAR_D0 * STAR_D0, mass, [], null); r.sky = Math.min(r.sky, +((performance.now() - t0) / 1000).toFixed(3));
  t0 = performance.now(); d = dustNearMap(p[0], p[1], p[2], 432, 216, a, 144, 72); r.near = Math.min(r.near, +((performance.now() - t0) / 1000).toFixed(3)); }
  let s = 0; for (let i = 0; i < d.tau.length; i += 7) s += d.tau[i + 6]; r.nearSum = Math.round(s / (d.tau.length / 7));
  let q = 0; for (let i = 0; i < m.tau.length; i++) q += m.tau[i]; r.skyTau = +(q / m.tau.length).toFixed(4);
  return r; })"""
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(); pg = await b.new_page(viewport={'width': 800, 'height': 500})
        await pg.goto(f'http://localhost:{PORT}/index.html'); await pg.wait_for_timeout(1500)
        await pg.evaluate("openMenu(); selectLP('sun'); launch()"); await pg.wait_for_function("!menuOpen() && path.count > 0", timeout=90000)
        await pg.wait_for_function("dustReady", timeout=60000); await pg.evaluate("paused = true"); await pg.wait_for_timeout(3000)
        for off in [0, 50, 100]:
            print(off * 30, 'pc:', await pg.evaluate(JS + f"({off})"), flush=True)
        await b.close()
asyncio.run(main())
