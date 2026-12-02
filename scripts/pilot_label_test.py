"""Pilot's view: no zooming out past the default (wheel), and dwarf labels beside their rings (Sculptor
from 2 kpc, ring ~60 px: the label used to sit inside it), targeted or not."""
import asyncio, json, sys
from playwright.async_api import async_playwright
OUT = sys.argv[1] if len(sys.argv) > 1 else '.'
PLACE = open(__file__.replace('pilot_label_test.py', 'frames_test.py')).read().split('PLACE = r"""')[1].split('"""')[0]
AIM = """(name) => { const o = satAtRot(satNow, SAT_DATA.findIndex(q => q.name === name), flightTime, new Float64Array(6));
  let F = [o[0] - ship.x, o[1] - ship.y, o[2] - ship.z]; const n = Math.hypot(...F); F = F.map(v => v / n);
  let U = [0, 0, 1]; const d = F[2]; U = U.map((v, i) => v - d * F[i]); const un = Math.hypot(...U); U = U.map(v => v / un);
  const R = [U[1] * F[2] - U[2] * F[1], U[2] * F[0] - U[0] * F[2], U[0] * F[1] - U[1] * F[0]];
  ship.fx = F[0]; ship.fy = F[1]; ship.fz = F[2]; ship.ux = U[0]; ship.uy = U[1]; ship.uz = U[2]; ship.rx = R[0]; ship.ry = R[1]; ship.rz = R[2]; ship.wy = ship.wp = ship.wr = 0; }"""
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(); pg = await b.new_page(viewport={'width': 900, 'height': 650}, device_scale_factor=2); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        await pg.goto('http://localhost:8765/index.html'); await pg.wait_for_timeout(400)
        await pg.keyboard.press('6'); await pg.click('#launchBtn'); await pg.wait_for_timeout(800)
        await pg.mouse.move(450, 300)
        for _ in range(10): await pg.mouse.wheel(0, 300); await pg.wait_for_timeout(20)
        print('pilot zoom after zooming out (wheel):', await pg.evaluate("pilotZoom"))
        for _ in range(10): await pg.mouse.wheel(0, -300); await pg.wait_for_timeout(20)
        print('after zooming in:', round(await pg.evaluate("pilotZoom"), 2)); await pg.evaluate("pilotZoom = 1")
        await pg.evaluate(PLACE, ['Sculptor', 2000, 0]); await pg.evaluate(AIM, 'Sculptor'); await pg.wait_for_timeout(600)
        for tg in [False, True]:
            if tg: await pg.evaluate("setTarget(SAT_DATA.findIndex(o => o.name === 'Sculptor'))"); await pg.wait_for_timeout(400)
            h = await pg.evaluate("(() => { const h = pilotHits.find(q => q.k === SAT_DATA.findIndex(o => o.name === 'Sculptor')); return [h.x, h.y, h.r]; })()")
            print('ring radius px', round(h[2], 1), 'targeted' if tg else 'not targeted')
            await pg.screenshot(path=f'{OUT}/label_sculptor_{"tgt" if tg else "plain"}.png', clip={'x': h[0] - 90, 'y': h[1] - 80, 'width': 380, 'height': 160})
        # an off-screen target (its edge arrow) must not move the other labels onto their markers
        await pg.evaluate("setTarget(SAT_DATA.findIndex(o => o.name === 'LMC'))"); await pg.wait_for_timeout(400)
        print('LMC on screen:', await pg.evaluate("pilotHits.some(q => q.k === targetBody)"))
        h = await pg.evaluate("(() => { const h = pilotHits.find(q => q.k === SAT_DATA.findIndex(o => o.name === 'Sculptor')); return [h.x, h.y]; })()")
        await pg.screenshot(path=f'{OUT}/label_sculptor_offscreen_target.png', clip={'x': h[0] - 90, 'y': h[1] - 80, 'width': 380, 'height': 160})
        print('errors', errs); await b.close()
asyncio.run(main())
