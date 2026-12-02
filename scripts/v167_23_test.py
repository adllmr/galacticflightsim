"""v167.23: the disc seen from over ~60 kpc out (the thick sheet's path from where it enters the layer); no textures leaked by the far
nebulae's impostors (the likeliest cause of the lost local dust); the journey's cruise at a standard warp level, raised by hand; the
manoeuvre planner's burns row wraps (five burns: 'remove' inside the panel)."""
import asyncio, sys
from playwright.async_api import async_playwright
LAUNCHED = "!menuOpen() && !pathInFlight && path.count > 0"
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=['--use-gl=swiftshader', '--enable-unsafe-swiftshader']); pg = await b.new_page(viewport={'width': 1000, 'height': 640})
        errs = []; pg.on('pageerror', lambda e: errs.append(str(e)[:300]))
        res = []
        def check(name, ok, info=''): res.append(bool(ok)); print(('PASS ' if ok else 'FAIL ') + name, info, flush=True)
        await pg.add_init_script("""(() => { const P = WebGL2RenderingContext.prototype, c = P.createTexture, d = P.deleteTexture; window._tex = 0;
          P.createTexture = function () { window._tex++; return c.apply(this, arguments); }; P.deleteTexture = function (t) { if (t) window._tex--; return d.apply(this, arguments); }; })()""")
        await pg.goto('http://localhost:8765/index.html'); await pg.wait_for_timeout(1000)
        await pg.evaluate("try { localStorage.setItem('gfs-glglow', '1') } catch (_) {}"); await pg.reload(); await pg.wait_for_timeout(1500)
        await pg.evaluate("openMenu(); selectLP('sunorb'); launch()"); await pg.wait_for_function(LAUNCHED, timeout=90000); await pg.wait_for_function("dustReady", timeout=60000)
        # 1. the thick sheet from 75 kpc (55.7 out, 49.8 up): light along the line to the centre
        await pg.evaluate("""(() => { const R = 55.68 / KPC, ph = 102.5 * Math.PI / 180; ship.x = R * Math.cos(ph); ship.y = R * Math.sin(ph); ship.z = 49.75 / KPC; ship.vx = Omega * ship.y; ship.vy = -Omega * ship.x; ship.vz = 0; shipJumps++; })()""")
        await pg.wait_for_function("SHEET.have && SHEET.zb && SHEET.lv.every(L => L.img)", timeout=120000, polling=500)
        r = await pg.evaluate("(() => { const n = Math.hypot(ship.x, ship.y, ship.z), v = sheetSample(-ship.x / n, -ship.y / n, -ship.z / n, 1, 1, sheetFg(), 0); return [+sheetWt().toFixed(2), v ? +v[0].toExponential(2) : null, v ? +v[3].toFixed(2) : null]; })()")
        check('v167.23: the disc drawn from 75 kpc (its path no longer cut 60 kpc from the ship)', r[0] == 1 and r[1] and r[1] > 0.01 and r[2] > 0.5, r)
        # 2. M42 from Earth zoomed in and out, the ship moving a little: the live textures steady
        await pg.evaluate("openMenu(); selectLP('sunorb'); launch()"); await pg.wait_for_function(LAUNCHED, timeout=90000)
        await pg.evaluate("setView('pilot'); GLD.qFix = 4; NEB.qFix = 4; paused = true; NEB.ipAt = 1e15")
        AIM = """((zoom, off) => { const nb = nebBuild().find(n => n.d.key === 'orion'), F = nebFrame(nb, {}), st = earthState(); const D = Math.hypot(F.c[0] - st.x, F.c[1] - st.y, F.c[2] - st.z), f = [0, 1, 2].map(i => (F.c[i] - [st.x, st.y, st.z][i]) / D);
          const nd = F.N[0] * f[0] + F.N[1] * f[1] + F.N[2] * f[2], u0 = F.N.map((x, i) => x - nd * f[i]), un = Math.hypot(...u0), u = u0.map(x => x / un), r = [u[1] * f[2] - u[2] * f[1], u[2] * f[0] - u[0] * f[2], u[0] * f[1] - u[1] * f[0]];
          ship.x = st.x + off * PC * u[0]; ship.y = st.y + off * PC * u[1]; ship.z = st.z + off * PC * u[2]; ship.vx = ship.vy = ship.vz = 0; shipJumps++; setSas('off'); Object.assign(ship, { fx: f[0], fy: f[1], fz: f[2], ux: u[0], uy: u[1], uz: u[2], rx: r[0], ry: r[1], rz: r[2], wy: 0, wp: 0, wr: 0 }); pilotZoom = zoom; })"""
        out = []
        for i in range(16):
            await pg.evaluate(AIM + f"({[1, 2, 3, 4.5, 6, 2.5][i % 6]}, {0.002 * i})"); await pg.wait_for_timeout(600 if i % 2 else 1200)
            if i % 4 == 3: out.append(await pg.evaluate("_tex"))
        check('v167.23: no textures leaked while a far nebula\'s impostor changes size', max(out) - min(out) <= 1, out)
        await pg.evaluate("paused = false; setWarp(WARP_ONE)")
        # 3. the cruise at a standard level, raised by hand
        r = await pg.evaluate("""(() => { const o = [cruiseRate, cruiseUp]; cruiseRate = 3064 * YR; cruiseUp = 0; const L0 = cruiseLevel(WARP_LEVELS.length - 1); cruiseUp = 1; const L1 = cruiseLevel(WARP_LEVELS.length - 1);
          const dt = warpDt(L0) * UNIT_S * 60; cruiseRate = o[0]; cruiseUp = o[1]; return [WARP_NAMES[L0], WARP_NAMES[L1], +(dt / WARP_LEVELS[L0]).toFixed(6)]; })()""")
        check('v167.23: the cruise at the nearest standard level (3,064 yr/s: 1 kyr/s), one up by hand (10 kyr/s), its rate the level\'s own', r == ['1 kyr/s', '10 kyr/s', 1.0], r)
        # 4. the manoeuvre planner with five burns: 'remove' inside the panel
        await pg.evaluate("nodeOpen(true)"); await pg.wait_for_timeout(300)
        for i in range(8):
            if await pg.evaluate("nodeAll().length") >= 5: break
            await pg.evaluate("document.querySelector('#nodePanel [data-nadd]').click()"); await pg.wait_for_timeout(250)
        bb = await pg.evaluate("(() => { const r = document.querySelector('#nodePanel').getBoundingClientRect(); return [r.x, r.y, r.width, r.height]; })()")
        await pg.screenshot(path='/tmp/v167_23_panel.png', clip={'x': bb[0], 'y': bb[1], 'width': bb[2], 'height': min(bb[3], 300)}, timeout=60000)
        r = await pg.evaluate("""(() => { const P = document.querySelector('#nodePanel').getBoundingClientRect(), d = document.querySelector('#nodePanel [data-ndel]'), a = document.querySelector('#nodePanel [data-nadd]'); if (!d) return null;
          const q = d.getBoundingClientRect(), qa = a.getBoundingClientRect(); const b1 = document.querySelector('#nodePanel [data-n="0"]').getBoundingClientRect();
          return [nodeAll().length, Math.round(P.right), Math.round(q.right), Math.round(qa.right), Math.round(q.left) >= Math.round(P.left), Math.abs(q.top - b1.top) < 2 && Math.abs(qa.top - b1.top) < 2, d.textContent]; })()""")
        check('v167.23-24: five burns in the manoeuvre planner: \'+ burn\' and the remove button (a minus sign) inside the panel, on one row', r and r[0] == 5 and r[2] <= r[1] and r[3] <= r[1] and r[4] and r[5] and r[6] == '\u2212', r)
        check('no page errors', not errs, errs[:3])
        await b.close()
        print(f'{sum(res)}/{len(res)} passed'); sys.exit(0 if all(res) else 1)
asyncio.run(main())
