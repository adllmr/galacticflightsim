"""v167.76: a planet's Lagrange point's frame turns with the planet: from Sun-Earth L2 the projected orbit's year, the direction to the ship
swept by under 200 deg (in the non-turning frame ~450: the drift wound round by the frame's yearly turn); the Earth stays put."""
import asyncio, sys
from playwright.async_api import async_playwright
res = []
def check(name, ok, info=''): res.append(bool(ok)); print(('PASS ' if ok else 'FAIL ') + name, info, flush=True)
SWEEP = """(() => { const run = () => { let sw = 0, prev = null; for (let j = 0; j < pathN(); j++) { const o = [0,0,0]; pathRel((path.head + j) % path.n, o); const a = Math.atan2(o[1], o[0]);
  if (prev !== null) { let d = a - prev; while (d > Math.PI) d -= 2 * Math.PI; while (d < -Math.PI) d += 2 * Math.PI; sw += d; } prev = a; } return Math.abs(sw * 180 / Math.PI); };
  const on = run(); FR.pll = false; const off = run(); FR.pll = true; return [Math.round(on), Math.round(off), FR.pll]; })()"""
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(); pg = await b.new_page(viewport={'width': 1200, 'height': 800}); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)[:300]))
        await pg.goto('http://localhost:8765/index.html'); await pg.wait_for_timeout(1500)
        await pg.evaluate("openMenu(); selectLP('pll:2:2'); launch()"); await pg.wait_for_function("!menuOpen() && !pathInFlight && path.count > 0", timeout=120000)
        await pg.evaluate("setView('map'); setFrame(targetBody >= 0 ? targetBody : frameBody)"); await pg.wait_for_timeout(4000)
        await pg.wait_for_function("!pathInFlight && !pathDirty && path.count > 0", timeout=120000)
        r = await pg.evaluate(SWEEP)
        check("Sun-Earth L2's frame turns with the Earth: the drift's year swept under 200 deg (not turning: over 300)", r[2] and r[0] < 200 and r[1] > 300, r)
        check('no page errors', not errs, errs[:3])
        await b.close()
    print(f'{sum(res)}/{len(res)} passed'); return all(res)
sys.exit(0 if asyncio.run(main()) else 1)
