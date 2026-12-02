"""v167.26: the guard against long graphics-card frames (after the user's crash, v167.25): off with a software renderer (headless);
forced on, three frames over 600 ms while the WebGL glow draws pause the nebulae's and the live dust's marches for 30 s, with a toast;
a third time for the session (until the next launch); not while the start menu is open. And the test page as published (the start
menu without the flight's panels: the user's report, 25 Nov)."""
import asyncio, sys, subprocess, os, shutil
from playwright.async_api import async_playwright
LAUNCHED = "!menuOpen() && !pathInFlight && path.count > 0"
res = []
def check(name, ok, info=''):
    res.append(ok); print(('PASS ' if ok else 'FAIL ') + name, info, flush=True)
SLOW = "window._slow = 0; (() => { const R = glgRender; glgRender = function () { if (_slow) { const t = performance.now(); while (performance.now() - t < _slow) {} } return R.apply(this, arguments); }; })()"
ST = "[GPUG.hits, gpuPaused(), GPUG.until === Infinity, glgDustWanted(), GLD.marches || 0, $('nodeToast').hidden ? '' : $('nodeToast').textContent, GLG.usedDrawn]"
async def main():
    port = sys.argv[1] if len(sys.argv) > 1 else '8765'
    async with async_playwright() as p:
        b = await p.chromium.launch(args=['--use-gl=swiftshader', '--enable-unsafe-swiftshader']); pg = await b.new_page(viewport={'width': 640, 'height': 400})
        errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
        await pg.goto(f'http://localhost:{port}/index.html'); await pg.wait_for_timeout(1000)
        await pg.evaluate("try { localStorage.setItem('gfs-glglow', '1') } catch (_) {}"); await pg.reload(); await pg.wait_for_timeout(1500)
        await pg.evaluate("openMenu(); selectLP('sun'); launch()"); await pg.wait_for_function(LAUNCHED, timeout=90000); await pg.wait_for_function("dustReady", timeout=60000)
        await pg.evaluate("setView('pilot'); GLD.qFix = 4; NEB.qFix = 4"); await pg.wait_for_timeout(6000)
        r = await pg.evaluate("[gpuGuardOn(), GLG.soft, GPUG.hits]")
        check('v167.26: the guard off with a software renderer (SwiftShader), no pauses from its slow frames', r[0] is False and r[1] and r[2] == 0, r)
        await pg.evaluate(SLOW); await pg.evaluate("GPUG.on = true; GPUG.quiet = 0; _slow = 700"); await pg.wait_for_timeout(6000)
        r1 = await pg.evaluate(ST)
        await pg.evaluate("window._m0 = GLD.marches || 0; window._nr = 0; const N = nebRender; nebRender = function () { const x = N.apply(this, arguments); if (NEB.act) _nr++; return x; }")
        await pg.evaluate("_slow = 0; ship.x += 1e-3; shipJumps++"); await pg.wait_for_timeout(5000)
        r2 = await pg.evaluate("[gpuPaused(), (GLD.marches || 0) - _m0, _nr]")
        check('v167.26: forced on, frames over 600 ms with the WebGL glow: paused (the nebulae and the live dust), with a toast', r1[0] == 1 and r1[1] and not r1[2] and not r1[3] and 'overloaded' in r1[5], r1)
        check('v167.26: while paused the live dust is not marched and the nebulae not drawn', r2[0] and r2[1] == 0 and r2[2] == 0, r2)
        await pg.evaluate("GPUG.until = performance.now()"); await pg.wait_for_timeout(5000)
        r3 = await pg.evaluate("[gpuPaused(), (GLD.marches || 0) - _m0, _nr, glgDustWanted()]")
        check('v167.26: after the pause, both back', not r3[0] and r3[1] > 0 and r3[2] > 0 and r3[3], r3)
        for i in range(2):
            await pg.evaluate("GPUG.until = 0; GPUG.quiet = 0; _slow = 700"); await pg.wait_for_timeout(5000)
        r4 = await pg.evaluate(ST); await pg.evaluate("_slow = 0")
        check('v167.26: a third time: off for the session', r4[0] == 3 and r4[2] and 'until the next launch' in r4[5], r4)
        await pg.evaluate("openMenu(); _slow = 700"); await pg.wait_for_timeout(4000); h = await pg.evaluate("GPUG.hits"); await pg.evaluate("_slow = 0")
        await pg.evaluate("selectLP('sun'); launch()"); await pg.wait_for_function(LAUNCHED, timeout=90000); await pg.wait_for_timeout(1500)
        r5 = await pg.evaluate("[GPUG.hits, gpuPaused()]")
        check('v167.26: the start menu (its reset of the flight) ends the session pause; slow frames there not counted; none after a new launch', h == 0 and r5 == [0, False], [h, r5])
        await pg.evaluate("GPUG.on = null")
        # the test page as published: a whole document, the start menu without the flight's panels
        tp = '/tmp/v167_26_tp'; os.makedirs(tp, exist_ok=True)
        subprocess.run([sys.executable, os.path.join(os.path.dirname(__file__), 'make_test_page.py'), os.path.join(os.path.dirname(__file__), '..', 'docs', 'index.html'), tp + '/index.html'], check=True)
        srv = subprocess.Popen([sys.executable, '-m', 'http.server', '8769'], cwd=tp, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        try:
            await asyncio.sleep(1); q = await b.new_page(viewport={'width': 1280, 'height': 800}); e2 = []; q.on('pageerror', lambda e: e2.append(str(e)))
            await q.goto('http://localhost:8769/index.html'); await q.wait_for_timeout(3000)
            r6 = await q.evaluate("[document.body.className, getComputedStyle(document.querySelector('.topbar')).visibility, getComputedStyle(document.querySelector('.hud')).visibility, !!document.doctype, 'serviceWorker' in navigator && !!navigator.serviceWorker.controller]")
            check('v167.26: the test page: a whole document, the start menu without the flight\'s panels (menu-open), no page errors, no service worker', r6[0] == 'menu-open' and r6[1] == 'hidden' and r6[2] == 'hidden' and r6[3] and not r6[4] and not e2, [r6, e2[:2]])
        finally: srv.terminate()
        check('no page errors', not errs, errs[:3])
        await b.close()
    print(f'{sum(res)}/{len(res)} passed'); sys.exit(0 if all(res) else 1)
asyncio.run(main())
