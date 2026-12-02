"""The planner's "at next peri / closest" buttons and Reset (v124). They place the burn on the orbit without it: (1) from the Sun's
neighbourhood, "peri" puts the burn where the readout puts the pericentre (refined, not the nearest point); (2) the bug: with a burn
towards Aldebaran just edited (its new projected orbit not yet made), "peri" took the orbit with the burn and put the burn at the
point nearest its flyby (38 kyr): now the orbit without it, which has no pericentre (a toast; the burn stays), and "closest" its
closest approach (now: it is moving away); (3) Reset: no burn, in 1 day (v153; was 1 yr), 0 km/s, the axes kept."""
import asyncio, sys
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(); pg = await b.new_page(viewport={'width': 1440, 'height': 860}); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        res = []
        def check(name, ok, info=''): res.append(bool(ok)); print(('PASS ' if ok else 'FAIL ') + name, info, flush=True)
        await pg.goto('http://localhost:8765/index.html'); await pg.wait_for_timeout(1500)
        await pg.evaluate("selectLP('sun')"); await pg.click('#launchBtn')
        await pg.wait_for_function("path.count > 1000 && !pathInFlight", timeout=20000)
        tp = await pg.evaluate("nextApsides().peri.t * MYR")
        await pg.click('#nodeBtn'); await pg.wait_for_timeout(300); await pg.click('[data-q="peri"]'); await pg.wait_for_timeout(300)
        tn = await pg.evaluate("(node.t - flightTime) * MYR")
        check('galactic orbit: "peri" puts the burn at the readout\'s pericentre (Myr)', abs(tn / tp - 1) < 0.003, [round(tp, 3), round(tn, 3)])
        await pg.click('#nodeClearBtn'); await pg.wait_for_timeout(300)
        # Aldebaran
        k = await pg.evaluate("SAT_CFG.sun + 1 + starObjs().findIndex(o => o.name === 'Aldebaran')")
        await pg.evaluate(f"setTarget({k}); setFrame({k})"); await pg.wait_for_timeout(500)
        await pg.wait_for_function("!pathInFlight && !pathDirty", timeout=30000)
        await pg.click('[data-b="sph"]'); await pg.wait_for_timeout(200)
        await pg.fill('#nodeV0', '-555'); await pg.fill('#nodeV1', '6'); await pg.fill('#nodeV2', '16'); await pg.evaluate("document.activeElement.blur()")
        await pg.wait_for_timeout(300); await pg.wait_for_function("path.node && !pathInFlight && !pathDirty", timeout=30000)
        await pg.fill('#nodeV2', '17'); await pg.evaluate("document.activeElement.blur()")     # (edited: its new projected orbit not made yet)
        stale = await pg.evaluate("pathNodeK() < 0 && !!path.node")
        await pg.click('[data-q="peri"]'); await pg.wait_for_timeout(100)
        r = await pg.evaluate("[(node.t - flightTime) * MYR * 1e6, !$('nodeToast').hidden, $('nodeToast').textContent]")
        # (stale: its new projected orbit not yet made; since v129 one with a burn is quick, and may already be there: either way)
        check('just after an edit, "peri": the orbit without the burn (none: a toast), the burn left at 1 day', abs(r[0] - 1 / 365.25) < 1e-4 and r[1], [stale, r])
        await pg.click('[data-q="close"]'); await pg.wait_for_timeout(100)
        tc = await pg.evaluate("(node.t - flightTime) * MYR * 1e3")
        # (without the burn the ship is moving away from Aldebaran: its closest approach is now; v125 gave ~1.75 kyr, the first point
        # ahead, until the ship itself was counted in v126)
        check('"closest": the closest approach without the burn, now (not the flyby\'s 38-40 kyr)', abs(tc) < 1e-3, round(tc, 6))
        # Reset
        await pg.click('#nodeClearBtn'); await pg.wait_for_timeout(300)
        r = await pg.evaluate("[node, $('nodeClearBtn').textContent, $('nodeTime').value, $('nodeUnit').value, nodeEl.v.map(v => v.value), nodeBasis]")
        check('Reset: no burn, in 1 day, 0 km/s, the axes kept', r[0] is None and r[1] == 'Reset' and r[2] == '1' and r[3] == 'days' and r[4] == ['0', '0', '0'] and r[5] == 'sph', r)
        check('no page errors', not errs, errs[:3])
        print(f"{sum(res)}/{len(res)} passed"); await b.close()
        sys.exit(0 if all(res) else 1)
asyncio.run(main())
