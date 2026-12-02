import asyncio, json
from playwright.async_api import async_playwright
SETUP = r"""
(W) => {
  const phi0 = phiMW(0, 0, a, 0, false), P = phiMW(ship.x, ship.y, a, 0, true);
  const v = Math.sqrt(2 * (phi0 + 1.5 - P));
  ship.vx = v + Omega * ship.y; ship.vy = -Omega * ship.x; ship.vz = 0;
  pathDirty = true; setWarp(WARP_LEVELS.indexOf(W));
  window._simT0 = simTime; return v;
}"""
# predicted position at an absolute sim time T from the current path
PRED = r"""
(T) => { const rel = T - simTime + path.elapsed; let best = null;
  for (let k = 0; k < path.count; k++) { const i = (path.head + k) % path.n; if (path.t[i] >= rel) { best = [path.x[i], path.y[i], path.t[i] - rel]; break; } }
  return best; }"""
async def run(page, W):
    b = page
    await b.goto(f'http://localhost:8765/{page_name}'); await b.wait_for_timeout(400)
async def main():
    async with async_playwright() as p:
        br = await p.chromium.launch()
        for name in ['old.html', 'index.html']:
          for W in [100, 2500]:
            pg = await br.new_page()
            await pg.goto(f'http://localhost:8765/{name}'); await pg.wait_for_timeout(400)
            await pg.keyboard.press('3'); await pg.click('#launchBtn'); await pg.wait_for_timeout(800)
            ok = await pg.evaluate("typeof setWarp")
            await pg.evaluate(SETUP, W); await pg.wait_for_timeout(1500)
            T = await pg.evaluate("simTime + 150 / MYR")   # 150 Myr ahead
            preds = []
            for i in range(60):
                st = await pg.evaluate("[Math.hypot(ship.x, ship.y) * 1000 / 30, simTime]")
                pr = await pg.evaluate(PRED, T)
                preds.append((round(st[0], 4), pr))
                if st[0] > 3000: break
                await pg.evaluate("pathDirty = true")    # as a warp change would
                await pg.wait_for_timeout(700)
            pts = [q for _, q in preds if q]
            xs = [q[0] for q in pts]; ys = [q[1] for q in pts]
            spread = max(((x - xs[0])**2 + (y - ys[0])**2) ** 0.5 for x, y in zip(xs, ys)) * 1000 / 30 if pts else None
            print(name, W, 'r(pc) from', preds[0][0], 'to', preds[-1][0], 'samples', len(pts), 'max shift of predicted position at +150 Myr (pc):', round(spread, 1) if spread is not None else None)
            await pg.close()
        await br.close()
asyncio.run(main())
