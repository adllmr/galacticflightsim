"""v167.70: in a planetary system the maps (main, small, side view) draw the planets, their orbits, the star, the Lagrange points and the
ship from exact places relative to the frame's centre (frExact, shipRel): in a low orbit round Mercury the planet no longer judders
against the ship (the absolute places' rounding, ~15-30 km)."""
import asyncio, sys
from playwright.async_api import async_playwright
LAUNCHED = "!menuOpen() && !pathInFlight && path.count > 0"
res = []
def check(name, ok, info=''): res.append(bool(ok)); print(('PASS ' if ok else 'FAIL ') + name, info, flush=True)
SAMPLE = """new Promise(res => { const E = [], A = []; let n = 0; const K = AU_KM / AU_U(); function f() {
  const q = shipRel([0, 0, 0]), e = frExact(TGT, [0, 0, 0]); const P = [0, 0, 0]; PLACE;
  const ct = Math.cos(theta), st = Math.sin(theta), ax = P[0] - ship.x, ay = P[1] - ship.y;
  if (e) E.push([(e[0] - q[0]) * K, (e[1] - q[1]) * K]); A.push([(ct * ax - st * ay) * K, (st * ax + ct * ay) * K]);
  if (++n < 60) requestAnimationFrame(f); else res([E, A]); } requestAnimationFrame(f); })"""
def jerk(L): return max((abs(L[i+1][j] - 2*L[i][j] + L[i-1][j]) for i in range(1, len(L)-1) for j in (0, 1)), default=None)
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(); pg = await b.new_page(viewport={'width': 1100, 'height': 700}); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)[:200]))
        await pg.goto('http://localhost:8765/index.html'); await pg.wait_for_timeout(2500)
        for lp, tgt, place, nm in [('pl:0', 'plBody(0)', 'plPosRot(plList()[0], flightTime, P)', 'low orbit round Mercury: Mercury'),
                                   ('pll:2:2', 'SAT_CFG.sun', 'starPosRot(SAT_CFG.sun, flightTime, P)', 'at Sun-Earth L2: the Sun')]:
            await pg.evaluate(f"openMenu(); selectLP('{lp}'); launch()"); await pg.wait_for_function(LAUNCHED, timeout=120000); await pg.wait_for_timeout(1500)
            await pg.evaluate("setView('pilot'); resumeClock(); setWarp(WARP_ONE)"); await pg.wait_for_timeout(1000)
            E, A = await pg.evaluate(SAMPLE.replace('TGT', tgt).replace('PLACE', place))
            check(f'{nm} from the ship on the maps: smooth (exact; the absolute places jumped by km)', len(E) == 60 and jerk(E) < 2, (round(jerk(E), 3), round(jerk(A), 1)))
        # the maps drawn in Mercury's frame and in the Sun's (the small map, the side view, the main map): no errors
        for v in ['map', 'pilot']: await pg.evaluate(f"setView('{v}')"); await pg.wait_for_timeout(1500)
        check('no page errors', not errs, errs[:3])
        await b.close()
    print(f'{sum(res)}/{len(res)} passed'); return all(res)
sys.exit(0 if asyncio.run(main()) else 1)
