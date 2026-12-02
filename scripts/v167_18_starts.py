"""v167.18: each nebula from its launch-menu start (the glow as on screen) and from Earth zoomed to the same scale. Writes /tmp/claude-0/st_<key>_{start,earth}.png"""
import asyncio, sys, os, base64
from playwright.async_api import async_playwright
LAUNCHED = "!menuOpen() && !pathInFlight && path.count > 0"
PNG = """(() => { const I = glowImage(), c = document.createElement('canvas'); c.width = I.w; c.height = I.h; const g = c.getContext('2d'), im = g.createImageData(I.w, I.h);
  for (let i = 0; i < I.data.length; i += 4) { const a = I.data[i + 3] / 255; im.data[i] = I.data[i] * a; im.data[i + 1] = I.data[i + 1] * a; im.data[i + 2] = I.data[i + 2] * a; im.data[i + 3] = 255; }
  g.putImageData(im, 0, 0); return c.toDataURL('image/png').slice(22); })()"""
async def png(pg, path): open(path, 'wb').write(base64.b64decode(await pg.evaluate(PNG)))
async def settle(pg):
    await pg.wait_for_timeout(2500); await pg.wait_for_function("!skyGlow.stale", timeout=400000, polling=500)
    r0 = await pg.evaluate("(NEB.key = '', NEB.renders || 0)")
    await pg.wait_for_function(f"(NEB.renders || 0) > {r0} || NEB.nDrawn === 0", timeout=300000, polling=500); await pg.wait_for_timeout(4000)
    await pg.wait_for_function("!NEB.pending", timeout=600000, polling=500); await pg.wait_for_timeout(1500)
async def main():
    keys = sys.argv[1:] or ['orion', 'eagle', 'horsehead']; port = os.environ.get('PORT', '8765'); pre = os.environ.get('PRE', 'st')
    async with async_playwright() as p:
        b = await p.chromium.launch(); pg = await b.new_page(viewport={'width': 800, 'height': 500})
        pg.on('pageerror', lambda e: print('pageerror:', str(e)[:300]))
        await pg.goto(f'http://localhost:{port}/index.html'); await pg.wait_for_timeout(1000)
        await pg.evaluate("try { localStorage.setItem('gfs-glglow', '1') } catch (_) {}"); await pg.reload(); await pg.wait_for_timeout(1500)
        for key in keys:
            await pg.evaluate(f"openMenu(); selectLP('neb:{key}'); launch()"); await pg.wait_for_function(LAUNCHED, timeout=90000); await pg.wait_for_function("dustReady", timeout=60000)
            await pg.evaluate("setView('pilot'); GLD.qFix = 4; NEB.qFix = +(%s); NEB.ipAt = 1e15; NEB.bakeVox = 1e8; paused = true; " % os.environ.get('NQ', '2') + os.environ.get('JS', ''))
            await settle(pg); await png(pg, f'/tmp/claude-0/{pre}_{key}_start.png')
            # from Earth, at the zoom that gives the same scale (the nebula's distance over the start's)
            z = await pg.evaluate(f"""(() => {{ const nb = NEB.list.find(n => n.d.key === '{key}'), F = nebFrame(nb, {{}}), st = earthState(); const D = Math.hypot(F.c[0] - st.x, F.c[1] - st.y, F.c[2] - st.z) / PC;
              const z = D / NEB_START_PC['{key}'], f = [F.c[0] - st.x, F.c[1] - st.y, F.c[2] - st.z].map(v => v / (D * PC)), nd = F.N[0] * f[0] + F.N[1] * f[1] + F.N[2] * f[2], u0 = F.N.map((x, i) => x - nd * f[i]), un = Math.hypot(...u0), u = u0.map(x => x / un), r = [u[1] * f[2] - u[2] * f[1], u[2] * f[0] - u[0] * f[2], u[0] * f[1] - u[1] * f[0]];
              ship.x = st.x; ship.y = st.y; ship.z = st.z; ship.vx = ship.vy = ship.vz = 0; shipJumps++; setSas('off'); Object.assign(ship, {{ fx: f[0], fy: f[1], fz: f[2], ux: u[0], uy: u[1], uz: u[2], rx: r[0], ry: r[1], rz: r[2], wy: 0, wp: 0, wr: 0 }}); pilotZoom = z; return z; }})()""")
            await settle(pg); await png(pg, f'/tmp/claude-0/{pre}_{key}_earth.png'); print(key, 'zoom from Earth', round(z, 1), await pg.evaluate("[NEB.nDrawn, NEB.w, NEB.h]"), flush=True)
            await pg.evaluate("openMenu()")
        await b.close()
asyncio.run(main())
