"""v148: Restart flight (in the launch menu, replacing the top bar's reset), the SAS default (centre when starting in orbit round
anything; the Solar neighbourhood start keeps its Galactic-centre orientation, SAS off); the (L_z, E) panel (a burn's direction to second
order, bound to a star: shown at its system's point); the insets as wide as the readout, the planner to their right; Find (a window
in the middle, a system's own list with its centre of mass first, the factfile with its Galactic orbit and thumbnail, Target for a
member star itself); the launch card's factfile; a tap on a resolved star of a pair targets that star."""
import asyncio, sys
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=['--use-gl=swiftshader']); pg = await b.new_page(viewport={'width': 1440, 'height': 860}); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        res = []
        def check(name, ok, info=''): res.append(bool(ok)); print(('PASS ' if ok else 'FAIL ') + name, info, flush=True)
        await pg.goto('http://localhost:8765/index.html'); await pg.wait_for_timeout(1500)
        check('no reset button in the top bar', await pg.evaluate("!document.getElementById('resetBtn')"))
        check('restart hidden before a flight', await pg.evaluate("restartBtn.hidden && resumeBtn.hidden"))
        await pg.click('#launchBtn'); await pg.wait_for_timeout(800)
        check('neighbourhood start: SAS not centred', await pg.evaluate("sasMode") != 'centre', await pg.evaluate("sasMode"))
        x0 = await pg.evaluate("[ship.x, ship.y]")
        await pg.wait_for_timeout(1500)
        await pg.evaluate("openMenu()"); await pg.wait_for_timeout(400)
        check('restart shown beside resume mid-flight', await pg.evaluate("!restartBtn.hidden && !resumeBtn.hidden && restartBtn.previousElementSibling === resumeBtn"))
        # another start chosen in the menu but restart pressed: the flight's own start
        await pg.evaluate("startLP = 'sunorb'"); await pg.click('#restartBtn'); await pg.wait_for_timeout(800)
        x1 = await pg.evaluate("[ship.x, ship.y, menuOpen(), startLP]")
        check('restart flight: back at the flight\'s start, menu closed', abs(x1[0] - x0[0]) < 1e-3 and abs(x1[1] - x0[1]) < 1e-3 and not x1[2], [x0, x1])
        for lp in ['sunorb', 'sgra', 'star:0', 'sat:0']:
            await pg.evaluate(f"startLP = '{lp}'; launch()"); await pg.wait_for_timeout(600)
            m = await pg.evaluate("sasMode"); check(f'{lp} start: SAS centre', m == 'centre', m)
        # --- the (L_z, E) panel: directions (neighbourhood start)
        await pg.evaluate("startLP = 'sun'; launch()"); await pg.wait_for_timeout(800)
        await pg.wait_for_function("!pathInFlight && !pathDirty && path.count > 0", timeout=60000)
        r = await pg.evaluate("(() => { setNose([0, 0, 1]); const a = elzShip(); const ux = ship.vx - Omega * ship.y, uy = ship.vy + Omega * ship.x, n = Math.hypot(ux, uy); setNose([-ux / n, -uy / n, 0]); const d = elzShip(); return [a.dL, a.dE, d.dL, d.dE]; })()")
        check('E-Lz: a burn north: L_z unchanged, E up (the second-order term); retrograde: both down', abs(r[0]) < 1e-6 * abs(r[1]) + 1e-9 and r[1] > 0 and r[2] < 0 and r[3] < 0, r)
        # --- layout: insets as wide as the readout; the planner to their right
        await pg.keyboard.press('k'); await pg.wait_for_timeout(500)
        r = await pg.evaluate("(() => { const ro = $('readout').getBoundingClientRect(), n = nodeEl.panel.getBoundingClientRect(); return [sideBox.w, ELZ.box.w, ro.width, n.left, ELZ.box.x + ELZ.box.w]; })()")
        check('insets up to the readout\'s width (the height allowing: 190+ px here); the planner to their right', 190 <= r[0] <= r[2] + 1 and r[1] == r[0] and r[3] >= r[4], r)
        await pg.keyboard.press('k'); await pg.wait_for_timeout(200)
        # --- Find: Sirius as one row, its own list, the factfile, a member targeted itself
        await pg.keyboard.press('Control+f'); await pg.wait_for_timeout(300)
        r = await pg.evaluate("(() => { const b = findSheet.getBoundingClientRect(), c = $('findCats'); return [b.left + b.width / 2, b.top + b.height / 2, b.width, c.scrollHeight <= 40]; })()")
        check('Find: a window in the middle, the categories on one line', abs(r[0] - 720) < 2 and abs(r[1] - 430) < 2 and r[2] >= 700 and r[3], r)
        await pg.fill('#findInput', 'sirius b'); await pg.wait_for_timeout(300)
        r = await pg.evaluate("[...findList.querySelectorAll('.fpick')].map(b => b.textContent)")
        check('a member found through its system (one row, "with")', len(r) == 1 and 'Sirius' in r[0] and 'with Sirius B' in r[0], r)
        await pg.click('.fpick[data-sys]'); await pg.wait_for_timeout(300)
        r = await pg.evaluate("[[...findList.querySelectorAll('.fpick')].map(b => b.firstChild.textContent), FIND.sel && FIND.sel.name, targetBody]")
        check("the system's list: centre of mass (chosen), then its stars; browsing leaves the target", r[0] == ['Sirius (centre of mass)', 'Sirius A', 'Sirius B'] and r[1] == 'Sirius (centre of mass)' and r[2] == -1, r)
        await pg.wait_for_function("GORB.cache.size > 0 && !GORB.pend.size", timeout=30000); await pg.evaluate("renderFact()")
        r = await pg.evaluate("[findFact.textContent, !!findFact.querySelector('canvas.ff-thumb')]")
        check('factfile: properties, the pair\'s orbit, the Galactic orbit and thumbnail', all(x in r[0] for x in ['Total mass', '50.1 years', 'Next pericentre', 'Radial period']) and r[1], r[0][:200])
        await pg.evaluate("[...findList.querySelectorAll('.fpick')].find(b => b.firstChild.textContent === 'Sirius B').click()"); await pg.wait_for_timeout(200)
        await pg.click('[data-fact=target]'); await pg.wait_for_timeout(200)
        r = await pg.evaluate("[satObj(targetBody).name, findFact.querySelector('[data-fact=target]').textContent]")
        check('Target: Sirius B itself', r[0] == 'Sirius B' and 'Targeted' in r[1], r)
        await pg.fill('#findInput', 'NGC 104'); await pg.wait_for_timeout(200); await pg.keyboard.press('Enter'); await pg.wait_for_timeout(200)
        await pg.wait_for_function("GORB.cache.has(SAT_DATA.findIndex(o => o.name === 'NGC 104') + '|' + satVer)", timeout=60000); await pg.evaluate("renderFact()")   # (v150: the cache itself; the request may wait for a projected orbit)
        r = await pg.evaluate("(() => { const k = SAT_DATA.findIndex(o => o.name === 'NGC 104'), G = GORB.cache.get(k + '|' + satVer); return [G.peri[1] * KPC, G.apo[1] * KPC, G.zmax * KPC, G.Pr * MYR, findFact.textContent.includes('Tidal radius')]; })()")
        check('NGC 104: its orbit in the game (v149: the engine’s, from now): next pericentre 5-6.5, apocentre 7-8.5, z_max 3-4 kpc, radial period 80-150 Myr', 5 < r[0] < 6.5 and 7 < r[1] < 8.5 and 3 < r[2] < 4 and 80 < r[3] < 150 and r[4], r)
        await pg.evaluate('closeFind()'); await pg.wait_for_timeout(200)
        # --- a tap on the map: Sirius A when resolved (zoomed in), the pair when not
        r = await pg.evaluate("""(() => { const C = SAT_CFG, a = C.sun + 1 + starObjs().findIndex(o => o.name === 'Sirius A'); targetBody = -1; setView('map');
          starPosRot(a, flightTime, tapTmpA); const out = [];
          for (const sc of [1e12, 1e6]) { scale = sc; const [x, y] = toScreen(tapTmpA[0], tapTmpA[1], theta); const k = tapResolved({ k: a, x, y, d: 0 }); out.push(satObj(k).name); }
          return out; })()""")
        check('tap: Sirius A resolved (zoomed in), the system when not', r == ['Sirius A', 'Sirius'], r)
        # --- the launch card: the start's factfile (a cluster) with the starting orbit
        await pg.evaluate("openMenu()"); await pg.wait_for_timeout(300)
        k = await pg.evaluate("SAT_DATA.findIndex(o => o.name === 'NGC 104')")
        await pg.evaluate(f"selectLP('sat:{k}'); refreshMenu()"); await pg.wait_for_timeout(300)
        r = await pg.evaluate("[scText.textContent, !!scText.querySelector('canvas')]")
        check('launch card: the factfile (no thumbnail) and the starting orbit', 'Scale radius' in r[0] and 'Your starting orbit' in r[0] and 'Next pericentre' in r[0] and not r[1], r[0][:160])
        check('no page errors', not errs, errs)
        await b.close(); print(f'{sum(res)}/{len(res)} passed'); sys.exit(0 if all(res) else 1)
asyncio.run(main())
