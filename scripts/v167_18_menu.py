import asyncio, sys
from playwright.async_api import async_playwright
LAUNCHED = "!menuOpen() && !pathInFlight && path.count > 0"
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=['--use-gl=swiftshader', '--enable-unsafe-swiftshader']); pg = await b.new_page(viewport={'width': 1280, 'height': 800})
        errs = []; pg.on('pageerror', lambda e: errs.append(str(e)[:300]))
        await pg.goto('http://localhost:8765/index.html'); await pg.wait_for_timeout(2500)
        await pg.evaluate("openMenu(); selectLP('sun'); launch()"); await pg.wait_for_function(LAUNCHED, timeout=90000)
        await pg.evaluate("openMenu(); startSub = null; buildStartList()")
        print(await pg.evaluate("[...lpList.querySelectorAll('[data-cat]')].map(b => b.dataset.cat + ': ' + b.textContent.replace(/\\s+/g, ' ').trim())"))
        await pg.evaluate("openStartSub('neb')")
        print(await pg.evaluate("[...lpList.querySelectorAll('.lp')].map(b => b.textContent.replace(/\\s+/g, ' ').trim())"))
        for key in ['orion', 'eagle', 'horsehead']:
            await pg.evaluate(f"selectLP('neb:{key}')")
            r = await pg.evaluate("""(() => ({ btn: launchBtn.textContent, cat: scCat.textContent, nm: scName.textContent, hint: lpHint.textContent.slice(0, 400), card: scText.textContent.slice(0, 200), rows: startOrbitRows(startLP) }))()""")
            print(key, r)
            await pg.evaluate("launch()"); await pg.wait_for_function(LAUNCHED, timeout=90000)
            r = await pg.evaluate("""(() => { const nb = NEB.list.find(n => n.d.key === startLP.slice(4)), F = nebFrame(nb, {}), d = [F.c[0] - ship.x, F.c[1] - ship.y, F.c[2] - ship.z], D = Math.hypot(...d);
              const ang = Math.acos((d[0] * ship.fx + d[1] * ship.fy + d[2] * ship.fz) / D) * 180 / Math.PI, w = (d[0] * F.W[0] + d[1] * F.W[1] + d[2] * F.W[2]) / D;
              return { D: +(D / PC).toFixed(2), noseOff: +ang.toFixed(3), alongW: +w.toFixed(4), frame: FR.k, host: nb.k, sas: sasMode, fov: +(2 * Math.atan(W / 2 / pilotFocal()) * 180 / Math.PI).toFixed(1) }; })()""")
            print('  launched', r)
            await pg.evaluate("openMenu()")
        await pg.evaluate("startSub = null; buildStartList(); openStartSub('neb'); selectLP('neb:eagle')")
        await pg.wait_for_timeout(1500); await pg.screenshot(path='/tmp/claude-0/menu_neb.png')
        await pg.evaluate("closeMenu(); setView('map'); userZoom = 400; scale = fitScale * userZoom; mapPan = [0, 0]; setFrame(-1)"); await pg.wait_for_timeout(1500)
        await pg.evaluate("openFind(); FIND.cat = 'neb'; findRender()"); await pg.wait_for_timeout(500)
        print(await pg.evaluate("findList.textContent.slice(0, 300)"))
        print('errors', errs)
        await b.close()
asyncio.run(main())
