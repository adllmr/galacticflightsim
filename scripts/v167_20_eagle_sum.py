"""v167.20: the Eagle's own light from Earth (the nebulae's target, before the tone: summed RGB, and the mean transmission), zoom 15.
Usage: v167_20_eagle_sum.py <port>"""
import asyncio, sys
from playwright.async_api import async_playwright
LAUNCHED = "!menuOpen() && !pathInFlight && path.count > 0"
AIM = """((zoom) => { const nb = nebBuild().find(n => n.d.key === 'eagle'), F = nebFrame(nb, {}), st = earthState(), D = Math.hypot(F.c[0] - st.x, F.c[1] - st.y, F.c[2] - st.z), f = [0, 1, 2].map(i => (F.c[i] - [st.x, st.y, st.z][i]) / D);
  const nd = F.N[0] * f[0] + F.N[1] * f[1] + F.N[2] * f[2], u0 = F.N.map((x, i) => x - nd * f[i]), un = Math.hypot(...u0), u = u0.map(x => x / un), r = [u[1] * f[2] - u[2] * f[1], u[2] * f[0] - u[0] * f[2], u[0] * f[1] - u[1] * f[0]];
  ship.x = st.x; ship.y = st.y; ship.z = st.z; ship.vx = ship.vy = ship.vz = 0; setSas('off'); Object.assign(ship, { fx: f[0], fy: f[1], fz: f[2], ux: u[0], uy: u[1], uz: u[2], rx: r[0], ry: r[1], rz: r[2], wy: 0, wp: 0, wr: 0 }); pilotZoom = zoom; })"""
SUM = """(() => { const P = nebOutPixels(); if (!P) return null; let s = 0, t = 0; for (let i = 0; i < P.a.length; i += 4) { s += P.a[i] + P.a[i + 1] + P.a[i + 2]; t += P.a[i + 3]; } return [s / (P.w * P.h), t / (P.w * P.h), P.w]; })()"""
async def main():
    port = sys.argv[1]
    async with async_playwright() as p:
        b = await p.chromium.launch(args=['--use-gl=swiftshader', '--enable-unsafe-swiftshader']); pg = await b.new_page(viewport={'width': 640, 'height': 400})
        await pg.goto(f'http://localhost:{port}/index.html'); await pg.wait_for_timeout(1000)
        await pg.evaluate("try { localStorage.setItem('gfs-glglow', '1') } catch (_) {}"); await pg.reload(); await pg.wait_for_timeout(1500)
        await pg.evaluate("openMenu(); selectLP('sunorb'); launch()"); await pg.wait_for_function(LAUNCHED, timeout=180000); await pg.wait_for_function("dustReady", timeout=60000)
        await pg.evaluate("setView('pilot'); GLD.qFix = 4; NEB.qFix = 2; paused = true; NEB.ipAt = 1e15; NEB.ss = false")
        await pg.evaluate(AIM + "(15)"); await pg.wait_for_timeout(3000); await pg.wait_for_function("!skyGlow.stale", timeout=400000, polling=500); await pg.wait_for_timeout(15000)
        print(port, await pg.evaluate(SUM), flush=True); await b.close()
asyncio.run(main())
