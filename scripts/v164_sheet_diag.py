import asyncio, sys, math, json
from playwright.async_api import async_playwright
LAUNCHED = "!menuOpen() && !pathInFlight && path.count > 0"
async def main():
    port = sys.argv[1]; z = float(sys.argv[2]); col = int(sys.argv[3])
    async with async_playwright() as p:
        b = await p.chromium.launch(); pg = await b.new_page(viewport={'width': 800, 'height': 500})
        await pg.goto(f'http://localhost:{port}/index.html'); await pg.wait_for_timeout(500)
        await pg.evaluate("try { localStorage.setItem('gfs-glglow', '1') } catch (_) {}"); await pg.reload(); await pg.wait_for_timeout(1500)
        await pg.evaluate("openMenu(); selectLP('sun'); launch()"); await pg.wait_for_function(LAUNCHED, timeout=90000); await pg.wait_for_function("dustReady", timeout=60000)
        await pg.evaluate("setView('pilot'); GLD.qFix = 4; paused = true")
        await pg.evaluate("""([z]) => { const st = sunState(); ship.x = st.x; ship.y = st.y; ship.z = z / KPC; ship.vx = ship.vy = ship.vz = 0; shipJumps++;
              setSas('off'); Object.assign(ship, { fx: 0, fy: 0, fz: -1, ux: 1, uy: 0, uz: 0, rx: 0, ry: -1, rz: 0, wy: 0, wp: 0, wr: 0 }); pilotZoom = 1; }""", [z])
        await pg.wait_for_function("SHEET.lv.every((L, k) => L.img && (k === SHEET_NL - 1 ? Math.hypot(L.cx, L.cy) < 1 : Math.max(Math.abs(L.cx - ship.x), Math.abs(L.cy - ship.y)) < 1)) && !skyGlow.stale && !SHEET.inFlight", timeout=110000, polling=500)
        r = await pg.evaluate("""([col]) => { const f = pilotFocal(), out = [], N = SHEET_N, NL = SHEET_NL;   /* (v166.2: each level's own array, L.at) */
          for (let y = 250; y < 500; y += 5) { const sx = col - 400, sy = y - 250, dx = ship.fx * f + ship.rx * sx - ship.ux * sy, dy = ship.fy * f + ship.ry * sx - ship.uy * sy, dz = ship.fz * f + ship.rz * sx - ship.uz * sy;
            const t = -ship.z / dz, X = ship.x + t * dx, Y = ship.y + t * dy, row = [y, +((X - ship.x) * KPC).toFixed(2)];
            for (let k = 0; k < NL; k++) { const L = SHEET.lv[k], u = (X - L.cx) / (2 * L.half) + 0.5, v = (Y - L.cy) / (2 * L.half) + 0.5, e = 2 * Math.max(Math.abs(u - 0.5), Math.abs(v - 0.5));
              if (e >= 0.95) { row.push('-'); continue; } const i = Math.min(N - 1, Math.floor(u * N)), j = Math.min(N - 1, Math.floor(v * N)), o = 4 * (j * N + i), A = L.at;
              row.push((A[o] * L.sMax).toFixed(4) + '/' + A[o + 1].toFixed(2) + '/' + sheetFade(e).toFixed(2)); }
            const s = sheetSample(dx, dy, dz, sheetWt(), lumBelow(Infinity) / skyGlow.mass, sheetFg(), 1 / f); row.push(s[0].toExponential(3)); out.push(row); } return out; }""", [col])
        for row in r: print(row)
        await b.close()
asyncio.run(main())
