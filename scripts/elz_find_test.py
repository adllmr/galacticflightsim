"""The (L_z, E) panel and Find (v147). The panel: an inset under the side view; tapped, the large panel (fitted to the inner Galaxy's
clusters up to Sagittarius's energy and the ship), with the circular orbits' curve (the clusters and the ship on or above it: a
circular start sits on it), the ship's triangle pointing as a burn along its nose would move it (prograde: up and right), the projected
orbit; (v150: tapped, the orbit analysis window.) Find: the button and L (or Ctrl+F), the categories, a search, a pick
targets (a binary's star: its system), frame and centre buttons. And the side view's background as the top-down inset's (no glow)."""
import asyncio, sys
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=['--use-gl=swiftshader']); pg = await b.new_page(viewport={'width': 1440, 'height': 860}); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        res = []
        def check(name, ok, info=''): res.append(bool(ok)); print(('PASS ' if ok else 'FAIL ') + name, info, flush=True)
        await pg.goto('http://localhost:8765/index.html'); await pg.wait_for_timeout(1500)
        await pg.click('#launchBtn'); await pg.wait_for_timeout(800)
        await pg.wait_for_function("!pathInFlight && !pathDirty && path.count > 0", timeout=60000); await pg.wait_for_timeout(400)
        # the inset
        B = await pg.evaluate("({ ...ELZ.box, side: { ...sideBox } })")
        check('the (L_z, E) inset under the side view, as wide', B['w'] == B['side']['w'] and B['y'] >= B['side']['y'] + B['side']['h'], B)
        # physics: the ship on the circular curve (a circular start), nose prograde -> triangle up-right
        r = await pg.evaluate("""(() => { const sh = elzShip(), c = elzCurve(); let Ec = null; for (let i = 1; i < c.length; i++) if (c[i][0] >= sh.L) { const f = (sh.L - c[i - 1][0]) / (c[i][0] - c[i - 1][0]); Ec = c[i - 1][1] + f * (c[i][1] - c[i - 1][1]); break; }
          const ux = ship.vx - Omega * ship.y, uy = ship.vy + Omega * ship.x, n = Math.hypot(ux, uy); setNose([ux / n, uy / n, 0]); const s2 = elzShip(); return [sh.L, sh.E, Ec, s2.dL, s2.dE]; })()""")
        check('the ship (neighbourhood start, near-circular) within 1.5% of the circular curve; a prograde burn raises both L_z and E', r[2] is not None and abs(r[1] - r[2]) < 0.015 * abs(r[2]) and r[3] > 0 and r[4] > 0, r)
        # the clusters: above the curve (allowing the bar's departures: 97%)
        r = await pg.evaluate("""(() => { const c = elzCurve(), Ec = (L) => { L = Math.abs(L); for (let i = 1; i < c.length; i++) if (c[i][0] >= L) { const f = (L - c[i - 1][0]) / (c[i][0] - c[i - 1][0]); return c[i - 1][1] + f * (c[i][1] - c[i - 1][1]); } return c[c.length - 1][1]; };
          const o = elzObjects(performance.now() + 1e6); let ok = 0; for (const q of o) if (q.E >= Ec(q.L) - 0.02 * Math.abs(Ec(q.L))) ok++; return [ok, o.length]; })()""")
        check('the clusters and dwarfs on or above the circular curve (97%; the bar and their height lift some a little off it)', r[0] >= 0.97 * r[1], r)
        # (v150) tapped: the orbit analysis window (Y too); its close button
        await pg.mouse.click(B['x'] + B['w'] / 2, B['y'] + B['h'] / 2); await pg.wait_for_timeout(500)
        r = await pg.evaluate("[AN.open, $('anWin').classList.contains('open')]")
        check('tapped: the orbit analysis window opens', r[0] and r[1], r)
        await pg.click('#closeAn'); await pg.wait_for_timeout(200)
        check('its close button closes it', not await pg.evaluate("AN.open"))
        # the projected orbit drawn in it (velocities with the path)
        r = await pg.evaluate("[!!path.v, path.v && path.v.length === 2 * path.n, ELZ.pE && ELZ.pE.length]")
        check('the projected orbit carries velocities, and its (L_z, E) track is drawn', r[0] and r[1] and r[2] > 10, r)
        # Find
        await pg.keyboard.press('l'); await pg.wait_for_timeout(300)
        r = await pg.evaluate("[findOpen(), document.activeElement === findInput, findList.querySelectorAll('.frow').length, FIND_CATS.length]")
        check('L opens Find, the search box focused, the nearest objects listed', r[0] and r[1] and r[2] > 50, r)
        await pg.fill('#findInput', 'Sirius'); await pg.wait_for_timeout(200)
        names = await pg.evaluate("[...findList.querySelectorAll('.fpick')].map(b => b.firstChild.textContent)")
        check('a search: the Sirius system (v148: one row, its stars in its own list)', any(n.startswith('Sirius') for n in names), names)
        await pg.click('.fpick[data-sys]'); await pg.wait_for_timeout(200)
        await pg.evaluate("[...findList.querySelectorAll('.fpick')].find(b => b.firstChild.textContent === 'Sirius A').click()"); await pg.wait_for_timeout(200)
        await pg.click('[data-fact=target]'); await pg.wait_for_timeout(200)
        r = await pg.evaluate("[bodyName(targetBody), satObj(targetBody).name]")
        check("its factfile's Target: that star itself (v148)", r[1] == 'Sirius A', r)
        await pg.fill('#findInput', ''); await pg.click('[data-fcat="gc"]'); await pg.wait_for_timeout(200)
        r = await pg.evaluate("(() => { const rows = findList._rows; return [rows.length, rows.every(r => r.e.cat === 'gc'), rows.slice(0, 5).every((r, i, a) => !i || a[i - 1].d <= r.d)]; })()")
        check("the clusters' category, nearest first", r[0] > 100 and r[1] and r[2], r)
        await pg.evaluate("findList.querySelector('.fpick').click()"); await pg.wait_for_timeout(200)
        await pg.evaluate("findFact.querySelector('[data-fact=frame]').click()"); await pg.wait_for_timeout(300)
        r = await pg.evaluate("[frameBody, findList._rows[0].e.k, frameName()]")
        check('its frame button: the frame', r[0] == r[1], r)
        await pg.evaluate("findFact.querySelector('[data-fact=centre]').click()"); await pg.wait_for_timeout(300)
        r = await pg.evaluate("viewMode")
        check('its centre button: the map, centred on it', r == 'map', r)
        await pg.click('#closeFind'); await pg.wait_for_timeout(200)
        check('its close button closes Find', not await pg.evaluate("findOpen()"))
        check('no page errors', not errs, errs[:3])
        print(f"{sum(res)}/{len(res)} passed"); sys.exit(0 if all(res) else 1)
if __name__ == "__main__": asyncio.run(main())
