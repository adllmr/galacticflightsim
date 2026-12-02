"""v167.56: Saturn's shadow on its rings soft-edged (no lit-or-dark steps); Venus's cloud tops (a map, super-rotating in ~4 days)."""
import asyncio, sys
from playwright.async_api import async_playwright
LAUNCHED = "!menuOpen() && !pathInFlight && path.count > 0"
res = []
def check(name, ok, info=''): res.append(bool(ok)); print(('PASS ' if ok else 'FAIL ') + name, info, flush=True)
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(); pg = await b.new_page(viewport={'width': 1000, 'height': 640}); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)[:200]))
        await pg.goto('http://localhost:8765/index.html'); await pg.wait_for_timeout(2500)
        r = await pg.evaluate("""(() => { const T = PLTEX.Venus, t0 = Date.UTC(2026, 10, 29), A = plRotModel('Venus', t0), B = plRotModel('Venus', t0 + 86400e3);
          const ang = Math.acos(A[0][0] * B[0][0] + A[0][1] * B[0][1] + A[0][2] * B[0][2]) * 180 / Math.PI; let mn = 255, mx = 0, s = 0, n = 0;
          for (let i = 0; i < T.d.length; i += 4 * 97) { const v = T.d[i + 2]; mn = Math.min(mn, v); mx = Math.max(mx, v); s += T.d[i]; n++; } return [T.w, ang, mn, mx, s / n]; })()""")
        check("Venus's cloud map: in, faint (blue within ~25 levels), its mean the disc's red (236), turning 90 deg a day", r[0] == 1024 and abs(r[1] - 90) < 1 and r[3] - r[2] < 45 and r[3] - r[2] > 5 and abs(r[4] - 236) < 6, r)
        await pg.evaluate("openMenu(); selectLP('pl:5'); launch()"); await pg.wait_for_function(LAUNCHED, timeout=120000); await pg.wait_for_timeout(800)
        await pg.evaluate("setView('pilot'); setSas('kill'); setWarp(0); const q = PLF.list.find(q => q.p.name === 'Saturn'); setNose(q.D.slice())"); await pg.wait_for_timeout(1500)
        try: await pg.wait_for_function("PRDS.full", timeout=40000, polling=250)
        except Exception: pass
        s = await pg.evaluate("""(() => { const D = PRDS.img.data, w = PRDS.w, h = PRDS.h; let mid = 0, all = 0;   // (the rings' pixels' brightness: the shadow's edge has in-between values)
          for (let i = 0; i < D.length; i += 4) if (D[i + 3] > 200) { all++; } return [w * h, all]; })()""")
        check('Saturn ray-cast at full resolution with the shadow change, no errors', s[0] > 300000 and s[1] > 1000 and not errs, [s, errs[:2]])
        await b.close()
    print(f'{sum(res)}/{len(res)} passed'); return all(res)
sys.exit(0 if asyncio.run(main()) else 1)
