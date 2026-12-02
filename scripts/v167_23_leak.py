"""v167.23: the graphics card's textures made less those deleted (live), while the view zooms in and out on the Orion Nebula from Earth
(its impostor's size changing) and the ship moves. Usage: v167_23_leak.py <port>"""
import asyncio, sys
from playwright.async_api import async_playwright
LAUNCHED = "!menuOpen() && !pathInFlight && path.count > 0"
AIM = """((zoom, off) => { const nb = nebBuild().find(n => n.d.key === 'orion'), F = nebFrame(nb, {}), st = earthState(); const D = Math.hypot(F.c[0] - st.x, F.c[1] - st.y, F.c[2] - st.z), f = [0, 1, 2].map(i => (F.c[i] - [st.x, st.y, st.z][i]) / D);
  const nd = F.N[0] * f[0] + F.N[1] * f[1] + F.N[2] * f[2], u0 = F.N.map((x, i) => x - nd * f[i]), un = Math.hypot(...u0), u = u0.map(x => x / un), r = [u[1] * f[2] - u[2] * f[1], u[2] * f[0] - u[0] * f[2], u[0] * f[1] - u[1] * f[0]];
  ship.x = st.x + off * PC * u[0]; ship.y = st.y + off * PC * u[1]; ship.z = st.z + off * PC * u[2]; ship.vx = ship.vy = ship.vz = 0; shipJumps++; setSas('off'); Object.assign(ship, { fx: f[0], fy: f[1], fz: f[2], ux: u[0], uy: u[1], uz: u[2], rx: r[0], ry: r[1], rz: r[2], wy: 0, wp: 0, wr: 0 }); pilotZoom = zoom; })"""
async def main():
    port = sys.argv[1]
    async with async_playwright() as p:
        b = await p.chromium.launch(args=['--use-gl=swiftshader', '--enable-unsafe-swiftshader']); pg = await b.new_page(viewport={'width': 640, 'height': 400})
        await pg.add_init_script("""(() => { const P = WebGL2RenderingContext.prototype, c = P.createTexture, d = P.deleteTexture; window._tex = 0;
          P.createTexture = function () { window._tex++; return c.apply(this, arguments); }; P.deleteTexture = function (t) { if (t) window._tex--; return d.apply(this, arguments); }; })()""")
        await pg.goto(f'http://localhost:{port}/index.html'); await pg.wait_for_timeout(1000)
        await pg.evaluate("try { localStorage.setItem('gfs-glglow', '1') } catch (_) {}"); await pg.reload(); await pg.wait_for_timeout(1500)
        await pg.evaluate("openMenu(); selectLP('sunorb'); launch()"); await pg.wait_for_function(LAUNCHED, timeout=90000); await pg.wait_for_function("dustReady", timeout=60000)
        await pg.evaluate("setView('pilot'); GLD.qFix = 4; NEB.qFix = 4; paused = true; NEB.ipAt = 1e15")
        out = []
        for i in range(24):
            await pg.evaluate(AIM + f"({[1, 2, 3, 4.5, 6, 2.5][i % 6]}, {0.002 * i})"); await pg.wait_for_timeout(600 if i % 2 else 1200)
            if i % 4 == 3: out.append(await pg.evaluate("_tex"))
        print(port, 'live textures', out, flush=True)
        await b.close()
asyncio.run(main())
