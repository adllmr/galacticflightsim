"""Frame changes: the projected orbit is kept between bar and Sgr A* (no recomputing, the same apsides and
closest approach, the drawn orbit still starting at the ship), the map stays where it is (the point at the
screen's centre doesn't move), and the SAS target hold."""
import asyncio, json
from playwright.async_api import async_playwright
PLACE = open(__file__.replace('frame_keep_test.py', 'frames_test.py')).read().split('PLACE = r"""')[1].split('"""')[0]
CENTRE = """(() => { const ux = (W / 2 - cx) / scale, uy = (H / 2 - cy) / scale, c = Math.cos(theta), s = Math.sin(theta); return [ux * c + uy * s, -ux * s + uy * c].map(v => +(v * KPC).toFixed(4)); })()"""   # bar-frame kpc
START = """(() => { if (!path.count) return null; const i = path.head, th = path.th[i] + (frameCheckbox.checked ? 0 : pathThOff()), a0 = frameCheckbox.checked ? 0 : th;
  const P = frameCheckbox.checked ? toScreen(path.x[i], path.y[i], 0) : toScreen(path.x[i], path.y[i], th), Q = toScreen(ship.x, ship.y, theta); return +Math.hypot(P[0] - Q[0], P[1] - Q[1]).toFixed(2); })()"""
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(); pg = await b.new_page(viewport={'width': 900, 'height': 650}); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        await pg.goto('http://localhost:8765/index.html'); await pg.wait_for_timeout(400)
        await pg.keyboard.press('6'); await pg.click('#launchBtn'); await pg.wait_for_timeout(800)
        await pg.evaluate("setView('map'); setTarget(SAT_DATA.findIndex(o => o.name === 'NGC 5139')); setWarp(WARP_NAMES.indexOf('1 Myr/s'))")
        await pg.wait_for_timeout(2500)
        await pg.evaluate("userZoom = 3; scale = fitScale * 3; mapPan = [40, -25]; placeView()"); await pg.wait_for_timeout(200)
        for step in range(4):
            before = await pg.evaluate("({ req: pathReqId, ro: $('readout').textContent.replace(/.*peri/, 'peri'), centre: " + CENTRE + ", frame: frameName() })")
            await pg.click('#frameBtn'); await pg.wait_for_timeout(60)
            after = await pg.evaluate("({ req: pathReqId, ro: $('readout').textContent.replace(/.*peri/, 'peri'), centre: " + CENTRE + ", frame: frameName(), start_px: " + START + " })")
            print(json.dumps({ 'from': before['frame'], 'to': after['frame'], 'recomputed': after['req'] != before['req'], 'centre_moved_kpc': [round(a - b, 4) for a, b in zip(after['centre'], before['centre'])], 'orbit_start_px_from_ship': after['start_px'] }))
            print('   readout before:', before['ro']); print('   readout after: ', after['ro'])
            await pg.wait_for_timeout(1500)
            print('   after 1.5 s at 1 Myr/s, orbit start px from ship:', await pg.evaluate(START))
        # into an object's frame by its sphere of influence: the view doesn't jump
        await pg.evaluate("setWarp(WARP_NAMES.indexOf('1 s/s'))")
        await pg.evaluate(PLACE, ['NGC 5139', 3000, 0]); await pg.wait_for_timeout(500)
        c0 = await pg.evaluate(CENTRE)
        await pg.evaluate(PLACE, ['NGC 5139', 30, 10]); await pg.wait_for_timeout(500)
        print('SOI switch to', await pg.evaluate("frameName()"), '- screen centre moved (bar kpc) by', [round(a - b, 3) for a, b in zip(await pg.evaluate(CENTRE), c0)], '(the ship itself moved 3 kpc)')
        # SAS: point at the target
        await pg.evaluate(PLACE, ['NGC 5139', 400, 30]); await pg.evaluate("setView('pilot'); setSas('target')"); await pg.wait_for_timeout(5000)
        print('SAS target: off by deg', await pg.evaluate("(() => { const o = satAtRot(satNow, targetBody, flightTime, satOut); const d = [o[0] - ship.x, o[1] - ship.y, o[2] - ship.z], n = Math.hypot(...d); return +(Math.acos(Math.min(1, (d[0] * ship.fx + d[1] * ship.fy + d[2] * ship.fz) / n)) * 180 / Math.PI).toFixed(2); })()"),
              '| button disabled without target:', await pg.evaluate("setTarget(targetBody), [$('sasTarget').disabled, sasMode]"))
        print('errors', errs[:5]); await b.close()
asyncio.run(main())
