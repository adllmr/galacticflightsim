"""v167.18: M42 from Earth at zoom 1 (and 3), the view turned by fractions of a pixel: the nebula's summed glow and its peak each frame.
Usage: v167_18_flicker.py <port>"""
import asyncio, sys
from playwright.async_api import async_playwright
LAUNCHED = "!menuOpen() && !pathInFlight && path.count > 0"
AIM = """([zoom, off]) => { const nb = nebBuild().find(n => n.d.key === 'orion'), F = nebFrame(nb, {}), st = earthState();
  const D = Math.hypot(F.c[0] - st.x, F.c[1] - st.y, F.c[2] - st.z), f0 = [F.c[0] - st.x, F.c[1] - st.y, F.c[2] - st.z].map(v => v / D);
  const nd = F.N[0] * f0[0] + F.N[1] * f0[1] + F.N[2] * f0[2], u0 = F.N.map((x, i) => x - nd * f0[i]), un = Math.hypot(...u0), u = u0.map(x => x / un), r = [u[1] * f0[2] - u[2] * f0[1], u[2] * f0[0] - u[0] * f0[2], u[0] * f0[1] - u[1] * f0[0]];
  const a = off, f = f0.map((x, i) => Math.cos(a) * x + Math.sin(a) * r[i]), rr = r.map((x, i) => Math.cos(a) * x - Math.sin(a) * f0[i]);
  ship.x = st.x; ship.y = st.y; ship.z = st.z; ship.vx = ship.vy = ship.vz = 0; setSas('off');
  Object.assign(ship, { fx: f[0], fy: f[1], fz: f[2], ux: u[0], uy: u[1], uz: u[2], rx: rr[0], ry: rr[1], rz: rr[2], wy: 0, wp: 0, wr: 0 }); pilotZoom = zoom; }"""
MEAS = """(() => { const I = glowImage(), w = I.w, h = I.h, d = I.data; let best = 0, bx = 0, by = 0;
  for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) { const o = 4 * (y * w + x), v = d[o] * d[o + 3] / 255; if (v > best) { best = v; bx = x; by = y; } }
  let s = 0; for (let y = by - 12; y <= by + 12; y++) for (let x = bx - 12; x <= bx + 12; x++) { if (x < 0 || y < 0 || x >= w || y >= h) continue; const o = 4 * (y * w + x); s += (d[o] + d[o + 1] + d[o + 2]) * d[o + 3] / 255; }
  let n = 0; for (let y = by - 12; y <= by + 12; y++) for (let x = bx - 12; x <= bx + 12; x++) { if (x < 0 || y < 0 || x >= w || y >= h) continue; const o = 4 * (y * w + x); if (d[o] * d[o + 3] / 255 > 0.5 * best) n++; }
  return [+best.toFixed(0), +s.toFixed(0), n, bx, by, NEB.w]; })()"""
async def main():
    port = sys.argv[1]
    async with async_playwright() as p:
        b = await p.chromium.launch(); pg = await b.new_page(viewport={'width': 800, 'height': 500})
        await pg.goto(f'http://localhost:{port}/index.html'); await pg.wait_for_timeout(1000)
        await pg.evaluate("try { localStorage.setItem('gfs-glglow', '1') } catch (_) {}"); await pg.reload(); await pg.wait_for_timeout(1500)
        await pg.evaluate("openMenu(); selectLP('sunorb'); launch()"); await pg.wait_for_function(LAUNCHED, timeout=90000); await pg.wait_for_function("dustReady", timeout=60000)
        await pg.evaluate("setView('pilot'); GLD.qFix = 4; NEB.qFix = 2; paused = true; NEB.ipAt = 1e15")
        for zoom in [1, 3]:
            await pg.evaluate(AIM, [zoom, 0]); await pg.wait_for_timeout(3000); await pg.wait_for_function("!skyGlow.stale", timeout=400000, polling=500); await pg.wait_for_timeout(4000)
            f = await pg.evaluate("pilotFocal()"); rows = []
            for i in range(10):
                await pg.evaluate(AIM, [zoom, i * 0.23 / f]); await pg.wait_for_timeout(1200)
                rows.append(await pg.evaluate(MEAS))
            pk = [r[0] for r in rows]; sm = [r[1] for r in rows]
            print(f'port {port} zoom {zoom}: peak {min(pk)}-{max(pk)}, sum {min(sm)}-{max(sm)} (var {100*(max(sm)-min(sm))/max(1,sum(sm)/len(sm)):.0f}%), px over half peak {[r[2] for r in rows]}, target w {rows[0][5]}', flush=True)
        await b.close()
asyncio.run(main())
