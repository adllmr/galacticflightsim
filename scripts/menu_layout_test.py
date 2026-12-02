"""Start menu on a PC (v113): a full-height sidebar on the left, the map centred in the rest, the chosen
start's card at the map's bottom right, a name on hover over the map and a start chosen by clicking it
(cluster, stream, Lagrange point), panned by dragging; no on-screen stick in flight; the throttle stays where it is left (v114)."""
import asyncio, json
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=['--use-gl=swiftshader']); pg = await b.new_page(viewport={'width': 1440, 'height': 860}); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        res = []
        def check(name, ok, info=''): res.append(bool(ok)); print(('PASS ' if ok else 'FAIL ') + name, info, flush=True)
        await pg.goto('http://localhost:8765/index.html'); await pg.wait_for_timeout(2500)
        r = await pg.evaluate("(() => { const q = menuEl.getBoundingClientRect(), c = startCard.getBoundingClientRect(); return { m: [q.left, q.top, q.width, q.height], cx, cy, card: [c.left, c.top, c.right, c.bottom], name: scName.textContent }; })()")
        check('sidebar: left, full height', r['m'][0] == 0 and r['m'][1] == 0 and 380 <= r['m'][2] <= 440 and r['m'][3] == 860, r['m'])
        check('map centred right of the sidebar', abs(r['cx'] - (r['m'][2] + 1440) / 2) < 3 and abs(r['cy'] - 438) < 30, [round(r['cx']), round(r['cy'])])
        check('card at the bottom right: the solar neighbourhood', r['card'][2] > 1400 and r['card'][3] > 830 and r['name'] == 'Solar neighbourhood', r)
        pt = await pg.evaluate("(() => { const h = mapHits.find(h => h.k < SAT_DATA.length && h.x > 500 && h.y < 600); return [h.x, h.y, SAT_DATA[h.k].name]; })()")
        await pg.mouse.move(pt[0], pt[1]); await pg.wait_for_timeout(200)
        tip = await pg.evaluate("[mapTip.hidden, mapTip.textContent, canvas.style.cursor]")
        check('hover: a cluster named', not tip[0] and tip[1].startswith(pt[2]) and tip[2] == 'pointer', tip)
        await pg.mouse.click(pt[0], pt[1]); await pg.wait_for_timeout(800)
        r = await pg.evaluate("[startLP, scName.textContent, launchBtn.textContent]")
        check('click: the cluster chosen', r[0].startswith('sat:') and r[1] == pt[2] and r[2] == 'Launch', r)   # (v167.77: the button just 'Launch')
        spt = await pg.evaluate("""(() => { for (let i = 0; i < ST.alive.length; i += 37) { if (!ST.alive[i]) continue;
          for (let x = 430; x < 1400; x += 6) for (let y = 10; y < 600; y += 6) { const h = menuHitAt(x, y); if (h && h.key.startsWith('st:')) return [x, y]; } } return null; })()""")
        if spt: await pg.mouse.click(spt[0], spt[1]); await pg.wait_for_timeout(800)
        r = await pg.evaluate("[startLP, scCat.textContent]")
        check('click: a stream chosen', spt and r[0].startswith('st:') and r[1] == 'Stellar stream', r)
        lpt = await pg.evaluate("(() => { const m = markerPoints().find(m => m.key === 'L4'); return toScreen(m.x, m.y, theta); })()")
        await pg.mouse.click(lpt[0], lpt[1]); await pg.wait_for_timeout(800)
        r = await pg.evaluate("[startLP, scCat.textContent]")
        check('click: L4 chosen', r[0] == 'L4' and r[1].startswith('Lagrange point'), r)
        # pan: drag the map; a click on an object afterwards chooses it and leaves the view where it is
        c0 = await pg.evaluate("[cx, cy]")
        await pg.mouse.move(800, 300); await pg.mouse.down(); await pg.mouse.move(700, 250, steps=8); await pg.mouse.up(); await pg.wait_for_timeout(300)
        c1 = await pg.evaluate("[cx, cy, startLP]")
        check('pan: the map follows a drag, the start unchanged', abs((c1[0] - c0[0]) + 100) < 3 and abs((c1[1] - c0[1]) + 50) < 3 and c1[2] == 'L4', [c0, c1])
        lpt = await pg.evaluate("(() => { const m = markerPoints().find(m => m.key === 'L5'); return toScreen(m.x, m.y, theta); })()")
        await pg.mouse.click(lpt[0], lpt[1]); await pg.wait_for_timeout(500)
        c2 = await pg.evaluate("[cx, cy, startLP]")
        check('pan: a click then chooses (L5), the view kept', c2[2] == 'L5' and abs(c2[0] - c1[0]) < 3 and abs(c2[1] - c1[1]) < 3, c2)
        await pg.click('#launchBtn'); await pg.wait_for_timeout(1200)
        r = await pg.evaluate("[getComputedStyle(startCard).display, mapTip.hidden, document.getElementById('stick').getBoundingClientRect().width, document.getElementById('throttle').getBoundingClientRect().width > 0]")
        check('flight: no card, no tip, no stick, throttle shown', r[0] == 'none' and r[1] and r[2] == 0 and r[3], r)
        # the throttle stays where it is left; double-click cuts; the wheel steps 1%
        q = await pg.evaluate("(() => { const q = thrEl.getBoundingClientRect(); return [q.left + q.width / 2, q.top, q.bottom]; })()")
        await pg.mouse.move(q[0], q[2] - 12); await pg.mouse.down(); await pg.mouse.move(q[0], (q[1] + q[2]) / 2, steps=5); await pg.mouse.up(); await pg.wait_for_timeout(200)
        t1 = await pg.evaluate("throttle")
        await pg.mouse.wheel(0, -100); await pg.wait_for_timeout(100); t2 = await pg.evaluate("throttle")
        await pg.mouse.dblclick(q[0], q[1] + 30); await pg.wait_for_timeout(100); t3 = await pg.evaluate("throttle")
        g = await pg.evaluate("""(() => { const c = e => { const q = e.getBoundingClientRect(); return [q.left, q.right]; };
          return { knob: c(thrKnob), trk: c(thrEl.querySelector('.trk')), box: c(thrEl), read: c(thrRead), labels: [...document.querySelectorAll('#throttleTicks b')].filter(b => !b.hidden).map(b => b.textContent) }; })()""")
        mid = lambda a: (a[0] + a[1]) / 2
        check('throttle: lever centred on the track, readout as wide as the box, labels 0%, 10% ... 100% (v167.35: in percent)',
              abs(mid(g['knob']) - mid(g['trk'])) < 0.6 and abs(g['read'][0] - g['box'][0]) < 0.6 and abs(g['read'][1] - g['box'][1]) < 0.6
              and g['labels'] == [f'{10 * i}%' for i in range(11)], g)
        check('throttle: stays at half, wheel +1%, double-click cuts', abs(t1 - 0.5) < 0.03 and abs(t2 - t1 - 0.01) < 0.0011 and t3 == 0, [t1, t2, t3])
        check('no page errors', not errs, errs[:3])
        print(f"{sum(res)}/{len(res)} passed")
asyncio.run(main())
