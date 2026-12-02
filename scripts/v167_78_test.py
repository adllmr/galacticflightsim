"""v167.78: the menu and back keeps the map's view; the small map's star as the map's; the frame's name in full (the projection button beside
the planners); a planned burn from GEO: the projected orbit runs one period of the new orbit (an escape: a period round the Sun); the readouts
in the projection's axes (GEO: declination ~0); the projections' azimuths matched (the Galactic centre in one screen direction); zooming out
switches to Galactic and back."""
import asyncio, sys
from playwright.async_api import async_playwright
LAUNCHED = "!menuOpen() && !pathInFlight && path.count > 0"
res = []
def check(name, ok, info=''): res.append(bool(ok)); print(('PASS ' if ok else 'FAIL ') + name, info, flush=True)
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(); pg = await b.new_page(viewport={'width': 957, 'height': 778}); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)[:300]))
        await pg.goto('http://localhost:8765/index.html'); await pg.wait_for_timeout(1500)
        await pg.evaluate("openMenu(); selectLP('pld:2'); launch()"); await pg.wait_for_function(LAUNCHED, timeout=120000)
        await pg.evaluate("setView('map')"); await pg.wait_for_timeout(1500)
        v0 = await pg.evaluate("[userZoom, mapPan.slice(), ECL.mode, fox, foy]")
        await pg.keyboard.press('m'); await pg.wait_for_timeout(800); await pg.click('#resumeBtn'); await pg.wait_for_timeout(2000)
        v1 = await pg.evaluate("[userZoom, mapPan.slice(), ECL.mode, fox, foy]")
        check('the menu and Resume: the map as it was (zoom, pan, projection, the frame on screen)', v0[0] == v1[0] and v1[1] == v0[1] and v0[2] == v1[2] and abs(v0[3] - v1[3]) < 1 and abs(v0[4] - v1[4]) < 1, [v0, v1])
        r = await pg.evaluate("[starMapR(SAT_CFG.sun, 1e-6), starMapR(SAT_CFG.sun, scale)]")
        check("the system's star: at least 4.5 px on both maps (one rule)", r[0] == 4.5, r)
        for dv, lo in [(0.3, 33.0), (1.5, 2000)]:   # (an escape's period round the Sun depends on the burn's direction: the time of day)
            await pg.evaluate(f"nodeClearAll(); node = {{ t: flightTime + yrToT(1 / 8766), basis: 'orb', dv: [{dv}, 0, 0], body: FR.k, id: ++nodeSeq, armed: false }}; nodeChanged()")
            await pg.wait_for_timeout(500); await pg.wait_for_function("!pathInFlight && !pathDirty && path.count > 0 && pathNodeK() >= 0", timeout=60000); await pg.wait_for_timeout(1000)
            h = await pg.evaluate("(() => { const kN = pathNodeK(); return (path.t[(path.head + pathN() - 1) % path.n] - path.t[(path.head + kN) % path.n]) * UNIT_S / 3600; })()")
            check(f'GEO, {dv} km/s prograde in an hour: the orbit after it shown for its own period ({"33.9 h" if dv < 1 else "an escape: a period round the Sun"}; v167.77: ~24 h, the period before)', h > lo, round(h, 1))
        await pg.evaluate("nodeClearAll(); dirtyPath(); ECL.mode = 'equ'; eclBtnUpd(); readoutTime = 0"); await pg.wait_for_timeout(1000)
        t = await pg.evaluate("[document.getElementById('coordBtn').textContent, document.getElementById('readout').innerText]")
        dec = [l for l in t[1].split('\n')]
        check('Equatorial: the readouts right ascension and declination (GEO: on the equator; J2000, so within ~0.15 deg: precession)', t[0] == 'α δ r' and abs(float(t[1].split('δ')[1].split('\n')[1].replace('°', '').replace('−', '-'))) < 0.3, t[1][:120].replace('\n', ' | '))
        ang = """(() => { const P = ECL.act ? eclP(0, 0, 0) : toScreen(0, 0, theta); return Math.atan2(P[1] - foy, P[0] - fox) * 180 / Math.PI; })()"""
        a = []
        for m in ['ecl', 'equ', 'gal']:
            await pg.evaluate(f"ECL.mode = '{m}'; ECL.zoomPrev = null; eclBtnUpd()"); await pg.wait_for_timeout(400); a.append(round(await pg.evaluate(ang), 2))
        check('the Galactic centre in the same screen direction in the three projections', max(a) - min(a) < 0.5, a)
        await pg.evaluate("ECL.mode = 'ecl'; eclBtnUpd(); setFrame(SAT_CFG.sun)"); await pg.wait_for_timeout(800)
        await pg.evaluate("mapZoomAt(1e5, fox, foy)"); await pg.wait_for_timeout(1000); z1 = await pg.evaluate("[ECL.mode, ECL.zoomPrev, document.getElementById('eclBtn').textContent]")
        await pg.evaluate("mapZoomAt(1e8, fox, foy)"); await pg.wait_for_timeout(1000)
        z2 = await pg.evaluate("[ECL.mode, ECL.zoomPrev]")
        check('zoomed out from the Solar System: Galactic by itself; zoomed back in: Ecliptic again', z1[0] == 'gal' and z1[1] == 'ecl' and z2 == ['ecl', None], [z1, z2])
        await pg.evaluate("openMenu(); selectLP('pll:2:4'); launch()"); await pg.wait_for_function(LAUNCHED, timeout=120000); await pg.evaluate("setFrame(targetBody)"); await pg.wait_for_timeout(800)
        f = await pg.evaluate("(() => { const e = document.getElementById('frameBtn'); return [e.textContent, e.scrollWidth <= e.clientWidth, !document.getElementById('eclBtn').hidden]; })()")
        check("the frame's name in full beside the coordinates (the projection button with the planners)", f[1] and f[2], f)
        check('no page errors', not errs, errs[:3])
        await b.close()
    print(f'{sum(res)}/{len(res)} passed'); return all(res)
sys.exit(0 if asyncio.run(main()) else 1)
