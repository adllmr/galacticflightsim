"""Manoeuvre planner across the menu (v112): hidden over the menu, back (with its plan) on resuming,
reset to its defaults (closed, no node, in 1 day (v153; was 1 yr), no change, orbital axes, 10 km/s steps) on a new launch."""
import asyncio, json
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=['--use-gl=swiftshader']); pg = await b.new_page(viewport={'width': 1440, 'height': 800}); errs=[]
        pg.on('pageerror', lambda e: errs.append(str(e)))
        await pg.goto('http://localhost:8765/index.html'); await pg.wait_for_timeout(800)
        await pg.keyboard.press('6'); await pg.click('#launchBtn'); await pg.wait_for_timeout(1200)
        S = "({open: !nodeEl.panel.hidden, vis: getComputedStyle(nodeEl.panel).display !== 'none', node: !!node, t: nodeEl.time.value, u: nodeEl.unit.value, v: nodeEl.v.map(e=>e.value), basis: nodeBasis, step: nodeStepKms})"
        await pg.click('#nodeBtn'); await pg.click('[data-b=cyl]'); await pg.click('[data-st="100"]'); await pg.select_option('#nodeUnit','Myr'); await pg.fill('#nodeTime','5'); await pg.fill('#nodeV0','-200'); await pg.evaluate('document.activeElement.blur()'); await pg.wait_for_timeout(300)
        r = {}; r['planned'] = await pg.evaluate(S)
        await pg.keyboard.press('m'); await pg.wait_for_timeout(300)
        r['menu'] = (await pg.evaluate(S))
        await pg.click('#resumeBtn'); await pg.wait_for_timeout(300)
        r['resumed'] = (await pg.evaluate(S))
        await pg.click('#nodeBtn'); await pg.wait_for_timeout(200)
        await pg.keyboard.press('m'); await pg.wait_for_timeout(300); await pg.click('#launchBtn'); await pg.wait_for_timeout(500)
        r['relaunched'] = (await pg.evaluate(S))
        await pg.click('#nodeBtn'); await pg.wait_for_timeout(200)
        r['reopened'] = await pg.evaluate(S)
        D = {'node': False, 't': '1', 'u': 'days', 'v': ['0', '0', '0'], 'basis': 'orb', 'step': 10}
        res = []
        def check(name, ok, info=''): res.append(ok); print(('PASS ' if ok else 'FAIL ') + name, info, flush=True)
        check('planned: open with the plan', r['planned']['vis'] and r['planned']['node'])
        check('menu: planner hidden', not r['menu']['vis'], r['menu'])
        check('resume: planner back with its plan', r['resumed']['vis'] and r['resumed']['node'] and r['resumed']['v'][0] == '-200' and r['resumed']['basis'] == 'cyl', r['resumed'])
        check('relaunch: closed, defaults', not r['relaunched']['vis'] and all(r['relaunched'][k] == v for k, v in D.items()), r['relaunched'])
        check('reopened after relaunch: defaults', r['reopened']['vis'] and all(r['reopened'][k] == v for k, v in D.items()), r['reopened'])
        check('no page errors', not errs, errs)
        print(f"{sum(res)}/{len(res)} passed")
asyncio.run(main())
