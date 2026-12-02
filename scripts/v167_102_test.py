"""v167.102 (the user): on the plunging orbit round Sgr A*, SAS Centre at high warp: the nose keeps up with the centre marker through the
pass (before: up to 7 deg behind at 3.2 yr/s (warp level 7), 0.75 deg at level 6)."""
import asyncio, sys
from playwright.async_api import async_playwright
res = []
def check(name, ok, info=''): res.append(bool(ok)); print(('PASS ' if ok else 'FAIL ') + name, info, flush=True)
async def main():
  async with async_playwright() as p:
    b = await p.chromium.launch(); pg = await b.new_page(viewport={'width':1100,'height':700}); errs=[]; pg.on('pageerror', lambda e: errs.append(str(e)[:200]))
    await pg.goto('http://localhost:8765/index.html'); await pg.wait_for_timeout(2000)
    await pg.evaluate("openMenu(); selectLP('sgraEcc'); launch()"); await pg.wait_for_function("!menuOpen() && !pathInFlight && path.count > 0", timeout=120000); await pg.wait_for_timeout(1500)
    await pg.evaluate("""setView('pilot'); setSas('centre'); window._L = []; const t0 = tick; tick = function() { t0(); const tg = sasTarget(); if (tg) { const v = Math.hypot(tg.dx, tg.dy, tg.dz), c = (ship.fx*tg.dx + ship.fy*tg.dy + ship.fz*tg.dz) / v;
      _L.push(Math.acos(Math.min(1, c)) * 180 / Math.PI); } }""")
    for w in (6, 7):
        await pg.evaluate(f"_L = []; setWarp({w})"); await pg.wait_for_timeout(25000)
        L = await pg.evaluate("_L"); worst = max(L) if L else 99
        check(f'warp level {w}: the nose within 0.2 deg of Sgr A* throughout (passes included)', len(L) > 100 and worst < 0.2, {'ticks': len(L), 'worst_deg': round(worst, 4)})
    check('no page errors', not errs, errs[:3]); await b.close()
  print(f'{sum(res)}/{len(res)} passed'); return all(res)
sys.exit(0 if asyncio.run(main()) else 1)
