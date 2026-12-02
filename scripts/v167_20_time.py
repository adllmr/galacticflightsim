"""v167.20: the Eagle's march timed headless (SwiftShader: relative only) from inside (3.6 pc in front of the Pillars) and from 20 pc east.
Usage: v167_20_time.py <port>"""
import asyncio, sys, time
from playwright.async_api import async_playwright
LAUNCHED = "!menuOpen() && !pathInFlight && path.count > 0"
POS = """((v, at) => { const nb = NEB.list.find(n => n.d.key === 'eagle'), F = nebFrame(nb, {}), c = F.c, P = (v) => [0, 1, 2].map(i => c[i] + PC * (v[0] * F.E[i] + v[1] * F.N[i] + v[2] * F.W[i]));
  const s = P(v), t = P(at); ship.x = s[0]; ship.y = s[1]; ship.z = s[2]; const n = Math.hypot(...t.map((x, i) => x - s[i])), f = t.map((x, i) => (x - s[i]) / n);
  const d = F.N[0] * f[0] + F.N[1] * f[1] + F.N[2] * f[2], u0 = F.N.map((x, i) => x - d * f[i]), un = Math.hypot(...u0), u = u0.map(x => x / un), r = [u[1] * f[2] - u[2] * f[1], u[2] * f[0] - u[0] * f[2], u[0] * f[1] - u[1] * f[0]];
  Object.assign(ship, { fx: f[0], fy: f[1], fz: f[2], ux: u[0], uy: u[1], uz: u[2], rx: r[0], ry: r[1], rz: r[2] }); pilotZoom = 1; })"""
T = """(() => { const gl = GLG.gl, t = []; for (let i = 0; i < 4; i++) { NEB.key = ''; const t0 = performance.now(); draw(performance.now()); gl.finish(); nebOutPixels(); t.push(Math.round(performance.now() - t0)); } return t; })()"""
async def main():
    port = sys.argv[1]
    async with async_playwright() as p:
        b = await p.chromium.launch(args=['--use-gl=swiftshader', '--enable-unsafe-swiftshader']); pg = await b.new_page(viewport={'width': 640, 'height': 400})
        await pg.goto(f'http://localhost:{port}/index.html'); await pg.wait_for_timeout(1000)
        await pg.evaluate("try { localStorage.setItem('gfs-glglow', '1') } catch (_) {}"); await pg.reload(); await pg.wait_for_timeout(1500)
        await pg.evaluate("openMenu(); selectLP('sun'); launch()"); await pg.wait_for_function(LAUNCHED, timeout=90000); await pg.wait_for_function("dustReady", timeout=60000)
        await pg.evaluate("setView('pilot'); GLD.qFix = 4; GLD.want = false; NEB.qFix = 4; paused = true; NEB.ipAt = 1e15; NEB.ss = false; NEB.noBake = true")
        for name, v, at in [('inside', [2.4, -1.5, 3.6], [2.4, -1.7, 0]), ('east20', [20, 0, 0], [0, 0, 0])]:
            await pg.evaluate(POS + f"({v}, {at})"); await pg.wait_for_timeout(3000)
            print(port, name, await pg.evaluate(T), flush=True)
        await b.close()
asyncio.run(main())
