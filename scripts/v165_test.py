"""v165 part 1: the planned orbit's colours. Parts: click (the planned orbit stays green on the map and the minimap while the projected
orbit for an edited burn is being made), elz (the (L_z, E) inset as the map: the planned orbit green, the present one cyan, the target's
orange, the burn's marker and the closest approach)."""
import asyncio, sys
from playwright.async_api import async_playwright
LAUNCHED = "!menuOpen() && !pathInFlight && path.count > 0"
READY = "!pathInFlight && !pathDirty && path.node && path.old && path.node.id === node.id"
# pixels of a colour in a box (CSS px) of the main canvas
COUNT = """([x0, y0, x1, y1, col]) => { const g = ctx, d = dpr;
  const im = g.getImageData(Math.round(x0 * d), Math.round(y0 * d), Math.round((x1 - x0) * d), Math.round((y1 - y0) * d)).data; let n = 0;
  for (let i = 0; i < im.length; i += 4) { const r = im[i], gg = im[i + 1], b = im[i + 2];
    if (col === 'green' ? (gg > 100 && gg > r + 25 && gg > b + 40) : col === 'orange' ? (r > 150 && r > gg + 50 && gg > b + 30) : (gg > 120 && b > 120 && r < gg - 70)) n++; }
  return n; }"""
async def main():
    want = lambda p: len(sys.argv) < 2 or p in sys.argv[1:]
    async with async_playwright() as p:
        b = await p.chromium.launch(); pg = await b.new_page(viewport={'width': 1200, 'height': 800}); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        res = []
        def check(name, ok, info=''): res.append(bool(ok)); print(('PASS ' if ok else 'FAIL ') + name, info, flush=True)
        await pg.goto('http://localhost:8765/index.html'); await pg.wait_for_timeout(1500)
        await pg.evaluate("openMenu(); selectLP('sun'); launch()"); await pg.wait_for_function(LAUNCHED, timeout=90000)
        await pg.evaluate("setView('map'); setTarget(SAT_DATA.findIndex(o => o.name === 'NGC 6121'), true); nodeOpen(true)"); await pg.wait_for_timeout(300)
        # a burn 1 day on, 40 km/s prograde
        await pg.evaluate("nodeEl.time.value = '1'; const n = nodeEnsure(); n.dv[0] = 40; nodeChanged()")
        await pg.wait_for_function(READY, timeout=120000, polling=100); await pg.wait_for_timeout(800)
        if want('click'):
            # click "+" prograde and look at the very next frames, before the new orbit arrives
            r = await pg.evaluate("""() => new Promise(res => { document.querySelector('#nodePanel [data-s="0"][data-d="1"]').click();
              const out = []; let f = 0; const tick = () => { out.push({ k: pathNodeK(), kd: pathNodeKDraw(), busy: pathDirty || pathInFlight }); if (++f < 3) requestAnimationFrame(tick); else res(out); };
              requestAnimationFrame(tick); })""")
            busy = [q for q in r if q['busy'] and q['k'] < 0]
            check('while the edited burn\'s orbit is made: no match by id, but the burn\'s point kept for drawing', busy and all(q['kd'] >= 0 for q in busy), r)
            ng = await pg.evaluate("""() => new Promise(res => { document.querySelector('#nodePanel [data-s="0"][data-d="1"]').click();
              requestAnimationFrame(() => requestAnimationFrame(() => res(pathDirty || pathInFlight))); })""")
            n1 = await pg.evaluate(COUNT, [0, 0, 1200, 800, 'green'])
            check('the map still shows the planned orbit green in the frames after a click (before, all cyan for ~1 s)', ng and n1 > 200, [ng, n1])
            await pg.wait_for_function(READY, timeout=120000, polling=100); await pg.wait_for_timeout(800)
            n2 = await pg.evaluate(COUNT, [0, 0, 1200, 800, 'green'])
            check('and after the new orbit arrives', n2 > 200, n2)
            # a first burn (no burn in the orbit shown yet): green from the edited burn's time
            await pg.evaluate("nodeClearAll(); dirtyPath()"); await pg.wait_for_function("!pathInFlight && !pathDirty && !path.node", timeout=120000)
            r = await pg.evaluate("""() => new Promise(res => { nodeEl.time.value = '1'; document.querySelector('#nodePanel [data-s="0"][data-d="1"]').click();
              requestAnimationFrame(() => res({ kd: pathNodeKDraw(), busy: pathDirty || pathInFlight, t: node.t, tk: pathNodeKDraw() >= 0 ? path.t0 + path.t[(path.head + pathNodeKDraw()) % path.n] : null })); })""")
            check('a first burn: green from its time while its orbit is made', not r['busy'] or (r['kd'] >= 0 and r['tk'] >= r['t']), r)
            await pg.wait_for_function(READY, timeout=120000, polling=100)
        if want('elz'):
            await pg.evaluate("const n = node; n.dv[0] = 60; nodeChanged()"); await pg.wait_for_function(READY, timeout=120000, polling=100)
            await pg.evaluate("nodeOpen(false)"); await pg.wait_for_timeout(1500)
            st = await pg.evaluate("({ pK: !!ELZ.pK, tE: ELZ.tE ? ELZ.tE.length : 0, oE: ELZ.oE ? ELZ.oE.length : 0, ca: !!closestApproach(), box: [ELZ.box.x, ELZ.box.y, ELZ.box.x + ELZ.box.w, ELZ.box.y + ELZ.box.h] })")
            check('the inset has the target\'s orbit along the projected orbit\'s time', st['tE'] > 50 and st['oE'] > 10, st)
            B = st['box']; ng = await pg.evaluate(COUNT, B + ['green']); no = await pg.evaluate(COUNT, B + ['orange']); nc = await pg.evaluate(COUNT, B + ['cyan'])
            check('the (L_z, E) inset: the planned orbit green, the target\'s orbit orange, the present orbit cyan', ng > 5 and no > 20 and nc > 5, [ng, no, nc])
            # the target's E and L_z at the start of its track against its point now (elzObjects)
            d = await pg.evaluate("""(() => { const o = ELZ.objs.find(o => o.k === targetBody); return o ? [o.L, o.E, ELZ.tL[0], ELZ.tE[0]] : null; })()""")
            check('the target\'s track starts at its point now (L_z within 2%, E within 1%)', d and abs(d[2] - d[0]) < 0.02 * abs(d[0]) + 50 and abs(d[3] - d[1]) < 0.01 * abs(d[1]), d)
            await pg.screenshot(path='/tmp/v165_elz.png', clip={'x': B[0] - 5, 'y': B[1] - 5, 'width': B[2] - B[0] + 10, 'height': B[3] - B[1] + 10})
        check('no page errors', not errs, errs[:3])
        await b.close()
        print('ALL PASS' if all(res) else 'SOME FAILED', flush=True)
asyncio.run(main())
