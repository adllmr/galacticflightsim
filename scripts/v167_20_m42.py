"""v167.20: M42 from Earth zoomed (default 2.5x) at Auto's coarsest nebula resolution (NEB.qFix 4): the glow as on screen, cropped round
the nebula, 3x enlarged. Usage: v167_20_m42.py <port> <out.png> [zoom]"""
import asyncio, sys, base64
from playwright.async_api import async_playwright
AIM = """([zoom, off]) => { const nb = nebBuild().find(n => n.d.key === 'orion'), F = nebFrame(nb, {}), st = earthState();
  const D = Math.hypot(F.c[0] - st.x, F.c[1] - st.y, F.c[2] - st.z), f0 = [F.c[0] - st.x, F.c[1] - st.y, F.c[2] - st.z].map(v => v / D);
  const nd = F.N[0] * f0[0] + F.N[1] * f0[1] + F.N[2] * f0[2], u0 = F.N.map((x, i) => x - nd * f0[i]), un = Math.hypot(...u0), u = u0.map(x => x / un), r = [u[1] * f0[2] - u[2] * f0[1], u[2] * f0[0] - u[0] * f0[2], u[0] * f0[1] - u[1] * f0[0]];
  const a = off, f = f0.map((x, i) => Math.cos(a) * x + Math.sin(a) * r[i]), rr = r.map((x, i) => Math.cos(a) * x - Math.sin(a) * f0[i]);
  ship.x = st.x; ship.y = st.y; ship.z = st.z; ship.vx = ship.vy = ship.vz = 0; setSas('off');
  Object.assign(ship, { fx: f[0], fy: f[1], fz: f[2], ux: u[0], uy: u[1], uz: u[2], rx: rr[0], ry: rr[1], rz: rr[2], wy: 0, wp: 0, wr: 0 }); pilotZoom = zoom; }"""
PNG = """(() => { const I = glowImage(), c = document.createElement('canvas'); c.width = I.w; c.height = I.h; const g = c.getContext('2d'), im = g.createImageData(I.w, I.h);
  for (let i = 0; i < I.data.length; i += 4) { const a = I.data[i + 3] / 255; im.data[i] = I.data[i] * a; im.data[i + 1] = I.data[i + 1] * a; im.data[i + 2] = I.data[i + 2] * a; im.data[i + 3] = 255; }
  g.putImageData(im, 0, 0); return c.toDataURL('image/png').slice(22); })()"""
async def png(pg, path): open(path, 'wb').write(base64.b64decode(await pg.evaluate(PNG)))
LAUNCHED = "!menuOpen() && !pathInFlight && path.count > 0"
async def main():
    port, out = sys.argv[1], sys.argv[2]; zoom = float(sys.argv[3]) if len(sys.argv) > 3 else 2.5
    async with async_playwright() as p:
        b = await p.chromium.launch(args=['--use-gl=swiftshader', '--enable-unsafe-swiftshader']); pg = await b.new_page(viewport={'width': 1280, 'height': 720})
        await pg.goto(f'http://localhost:{port}/index.html'); await pg.wait_for_timeout(1000)
        await pg.evaluate("try { localStorage.setItem('gfs-glglow', '1') } catch (_) {}"); await pg.reload(); await pg.wait_for_timeout(1500)
        await pg.evaluate("openMenu(); selectLP('sunorb'); launch()"); await pg.wait_for_function(LAUNCHED, timeout=90000); await pg.wait_for_function("dustReady", timeout=60000)
        await pg.evaluate("setView('pilot'); GLD.qFix = 4; NEB.qFix = 4; paused = true; NEB.ipAt = 1e15")
        await pg.evaluate(AIM, [zoom, 0]); await pg.wait_for_timeout(3000); await pg.wait_for_function("!skyGlow.stale", timeout=400000, polling=500); await pg.wait_for_timeout(8000)
        print(await pg.evaluate("[NEB.w, NEB.h, GLOW_COLS, Object.values(nebBuild().find(n => n.d.key === 'orion').imp || {}).map(J => J && J.S)]"))
        await png(pg, out); await b.close()
asyncio.run(main())
