"""The map (v133): zoomed about the cursor (the menu's and in flight: the point under it stays put); an object's name on hover in
flight; the start menu, a start round a star: the star's own galactic orbit (orange: its system's centre of mass, near circular for
Cygnus X-1, where the ship's own, 1,400 km/s round the black hole, was wildly eccentric), the ship's orbit round it a circle."""
import asyncio, sys
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=['--use-gl=swiftshader']); pg = await b.new_page(viewport={'width': 1440, 'height': 860}); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        res = []
        def check(name, ok, info=''): res.append(bool(ok)); print(('PASS ' if ok else 'FAIL ') + name, info, flush=True)
        await pg.goto('http://localhost:8765/index.html'); await pg.wait_for_timeout(2000)
        x0, y0 = 1200, 300
        await pg.mouse.move(x0, y0); u0 = await pg.evaluate(f"[({x0} - cx) / scale, ({y0} - cy) / scale, userZoom]")
        for i in range(5): await pg.mouse.wheel(0, -300); await pg.wait_for_timeout(100)
        u1 = await pg.evaluate(f"[({x0} - cx) / scale, ({y0} - cy) / scale, userZoom]")
        check('menu: zoomed in about the cursor', u1[2] > 4 * u0[2] and abs(u1[0] - u0[0]) < 1e-6 * abs(u0[0]) + 1e-9 and abs(u1[1] - u0[1]) < 1e-6 * abs(u0[1]) + 1e-9, [u0, u1])
        await pg.evaluate("menuZoomOut()")
        j = await pg.evaluate("starObjs().findIndex(o => o.name === 'Cygnus X-1 (black hole)')")
        await pg.evaluate(f"selectLP('star:{j}')"); await pg.wait_for_timeout(3000)
        await pg.wait_for_function("path.tt && path.obj === path.tt.k", timeout=20000)
        r = await pg.evaluate("""(() => { let lo = Infinity, hi = 0; for (let i = 0; i < path.tt.t.length; i++) { const R = Math.hypot(path.tt.T[3 * i], path.tt.T[3 * i + 1]) * KPC; lo = Math.min(lo, R); hi = Math.max(hi, R); }
          return [path.obj, SAT_CFG.sun + 1 + sysTopOf(starStartIdx(startLP)), lo, hi]; })()""")
        check("menu: Cygnus X-1's own orbit (its centre of mass), near circular (R within 6-9 kpc)", r[0] == r[1] and r[2] > 6 and r[3] < 9, r)
        # (v135) a cluster's start: its own track (orange), not the ship's galactic orbit
        await pg.evaluate("selectLP('sat:' + SAT_DATA.findIndex(o => o.name === 'NGC 5139'))")
        await pg.wait_for_function("path.tt && path.tt.k === SAT_DATA.findIndex(o => o.name === 'NGC 5139') && path.obj === path.tt.k", timeout=20000)
        g = await pg.evaluate("[path.tt.span * MYR, path.tt.t.length]")
        check("menu: ω Cen's start shows ω Cen's own orbit, 3 of its periods (~540 Myr)", 400 < g[0] < 700, g)
        # (v135) the Sun's marker: in orbit round the Sun; zoomed in, a star from the map
        await pg.evaluate("menuZoomOut()"); await pg.wait_for_timeout(300)
        sun = await pg.evaluate("(() => { const p = sunPos(); return toScreen(p.x, p.y, theta); })()")
        await pg.mouse.click(sun[0], sun[1]); await pg.wait_for_timeout(300)
        sp = await pg.evaluate("startLP")
        await pg.mouse.move(sun[0], sun[1])
        for i in range(10): await pg.mouse.wheel(0, -300); await pg.wait_for_timeout(80)
        await pg.wait_for_timeout(600)
        h = await pg.evaluate("(() => { const C = SAT_CFG; const hs = mapHits.filter(q => q.k > C.sun && q.k < C.n && q.x > 500 && q.x < 1400 && q.y > 50 && q.y < 800 && markerPoints().every(m => { const [mx, my] = toScreen(m.x, m.y, theta); return Math.hypot(q.x - mx, q.y - my) > 40; }) && !satObj(q.k).comp); return hs.length ? [hs[0].x, hs[0].y, satObj(hs[0].k).name, hs.length] : null; })()")
        picked = None
        if h: await pg.mouse.click(h[0], h[1]); await pg.wait_for_timeout(400); picked = await pg.evaluate("[startLP, starStartIdx(startLP) >= 0 ? starObjs()[starStartIdx(startLP)].name : '', startSub]")
        check("menu: the Sun's marker starts round the Sun; zoomed in, the stars are on the map and a click picks one", sp == 'earth' and h and picked and picked[1] == h[2] and picked[2] == 'sr', [sp, h, picked])
        await pg.evaluate("selectLP('star:' + starObjs().findIndex(o => o.name === 'Cygnus X-1'))")
        await pg.click('#launchBtn'); await pg.wait_for_timeout(1500)
        await pg.evaluate("setView('map'); setFrame(-1); focusFrame && 0; userZoom = 1; mapPan = [0, 0]; scale = fitScale"); await pg.wait_for_timeout(800)
        h = await pg.evaluate("(() => { const k = SAT_DATA.findIndex(o => o.name === 'NGC 5139'); const h = mapHits.find(q => q.k === k); return h ? [h.x, h.y] : null; })()")
        tip = None
        if h: await pg.mouse.move(h[0] + 1, h[1] + 1); await pg.wait_for_timeout(300); tip = await pg.evaluate("[mapTip.hidden, mapTip.textContent]")
        check('flight: a name on hover (ω Cen)', tip and not tip[0] and 'NGC 5139' in tip[1] and 'globular' in tip[1], [h, tip])
        x0, y0 = 900, 500
        await pg.mouse.move(x0, y0); u0 = await pg.evaluate(f"[({x0} - cx) / scale, ({y0} - cy) / scale, userZoom]")
        for i in range(5): await pg.mouse.wheel(0, -300); await pg.wait_for_timeout(100)
        u1 = await pg.evaluate(f"[({x0} - cx) / scale, ({y0} - cy) / scale, userZoom]")
        check('flight: zoomed in about the cursor', u1[2] > 4 * u0[2] and abs(u1[0] - u0[0]) < 0.02 * max(1e-9, abs(u0[0])) and abs(u1[1] - u0[1]) < 0.02 * max(1e-9, abs(u0[1])), [u0, u1])
        # (v139) the start menu shows the Milky Way's contours whatever the flight's frame (here Cygnus X-1's black hole's)
        await pg.evaluate("setFrame(SAT_CFG.sun + 1 + starObjs().findIndex(o => o.name === 'Cygnus X-1'))"); await pg.wait_for_timeout(300)
        await pg.keyboard.press('m'); await pg.wait_for_timeout(300)
        n = await pg.evaluate("async () => { const f = strokeContours; let n = 0; strokeContours = function (...a) { n++; return f.apply(this, a); }; contourLayer.key = ''; await new Promise(r => setTimeout(r, 600)); strokeContours = f; return [n, FR.k >= 0, contourCheckbox.checked]; }")
        check('start menu over a flight in a body\'s frame: the contours drawn (v152: the menu itself in Sgr A*\'s frame)', n[0] > 0 and not n[1] and n[2], n)
        check('no page errors', not errs, errs[:3])
        print(f"{sum(res)}/{len(res)} passed"); sys.exit(0 if all(res) else 1)
if __name__ == "__main__": asyncio.run(main())
