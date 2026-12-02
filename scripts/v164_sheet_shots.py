"""v164: the sheet seen from above (screenshots for the eye). Usage: v164_sheet_shots.py <port> <prefix> [views...]; a view is where:z:tilt
(where: sun|gc, z in kpc, tilt: degrees from straight down). Writes /tmp/<prefix>_<view>.png (800 x 500, WebGL glow) and prints the levels' times."""
import asyncio, sys, math, os
from playwright.async_api import async_playwright
LAUNCHED = "!menuOpen() && !pathInFlight && path.count > 0"
async def main():
    port, pre = sys.argv[1], sys.argv[2]; views = sys.argv[3:] or ['sun:2:0', 'sun:2:50', 'sun:5:40', 'gc:5:0', 'gc:20:0']
    async with async_playwright() as p:
        b = await p.chromium.launch(); pg = await b.new_page(viewport={'width': 800, 'height': 500})
        await pg.goto(f'http://localhost:{port}/index.html'); await pg.wait_for_timeout(500)
        await pg.evaluate("try { localStorage.setItem('gfs-glglow', '1') } catch (_) {}"); await pg.reload(); await pg.wait_for_timeout(1500)
        await pg.evaluate("openMenu(); selectLP('sun'); launch()"); await pg.wait_for_function(LAUNCHED, timeout=90000); await pg.wait_for_function("dustReady", timeout=60000)
        await pg.evaluate("setView('pilot'); GLD.qFix = 4; paused = true")
        for v in views:
            where, z, tilt = v.split(':'); z = float(z); tl = math.radians(float(tilt))
            await pg.evaluate("""([where, z, c, s]) => { const st = sunState(); ship.x = where === 'sun' ? st.x : 0.01; ship.y = where === 'sun' ? st.y : 0; ship.z = z / KPC; ship.vx = ship.vy = ship.vz = 0; shipJumps++;
              setSas('off'); Object.assign(ship, { fx: s, fy: 0, fz: -c, ux: c, uy: 0, uz: s, rx: 0, ry: -1, rz: 0, wy: 0, wp: 0, wr: 0 }); pilotZoom = 1; }""", [where, z, math.cos(tl), math.sin(tl)])
            await pg.wait_for_function("SHEET.lv.every((L, k) => L.img && (k === SHEET_NL - 1 ? Math.hypot(L.cx, L.cy) < 1 : Math.max(Math.abs(L.cx - ship.x), Math.abs(L.cy - ship.y)) < 1)) && !skyGlow.stale && !SHEET.inFlight", timeout=110000, polling=500)
            await pg.wait_for_timeout(3000)
            g = await pg.evaluate("(() => { const g = glowImage(); return [g.w, g.h, Array.from(g.data)]; })()")
            from PIL import Image
            import numpy as np
            a = np.array(g[2], dtype=np.float32).reshape(g[1], g[0], 4); rgb = a[..., :3] * a[..., 3:4] / 255.0
            rgb = np.clip((rgb if os.environ.get('RAW') else rgb / max(1.0, np.percentile(rgb, 99.5)) * 255.0), 0, 255).astype(np.uint8)   # (v166: RAW=1, as composited over black, not stretched)
            Image.fromarray(rgb).resize((800, 500)).save(f'/tmp/{pre}_{v.replace(":", "_")}.png')
            print(v, await pg.evaluate("SHEET.ms"), flush=True)
        await b.close()
asyncio.run(main())
