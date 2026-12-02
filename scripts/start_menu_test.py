"""Start menu: Sun and Sgr A* at the top, then sub-lists (Lagrange points, globular clusters, dwarf galaxies).
Choosing an object starts a circular orbit round it inside its sphere of influence; fly it and check."""
import asyncio, json, sys
from playwright.async_api import async_playwright
OUT = sys.argv[1] if len(sys.argv) > 1 else '.'
FLY = r"""async ([myr]) => {   // fly myr Myr (worst case) and report r min/max relative to the object
  setWarp(WARP_NAMES.indexOf('1 Myr/s')); await new Promise(r => setTimeout(r, 300)); paused = true; await new Promise(r => setTimeout(r, 50));
  const k = satStartIdx(startLP), o = new Float64Array(6); let rmin = 1e9, rmax = 0, n = 0; const t0 = flightTime;
  const T = 2 * Math.PI * ORB.r / ORB.v, tEnd = t0 + Math.min(myr / MYR, 3 * T);
  while (flightTime < tEnd && n < 40000) { tick(); n++;
    if (n % 5 === 0) { satAtRot(satNow, k, flightTime, o); const r = Math.hypot(ship.x - o[0], ship.y - o[1], ship.z - o[2]); rmin = Math.min(rmin, r); rmax = Math.max(rmax, r); } }
  paused = false;
  return { orbits: +((flightTime - t0) / T).toFixed(2), ticks: n, r0_pc: +(ORB.r / PC).toFixed(2), rmin: +(rmin / ORB.r).toFixed(3), rmax: +(rmax / ORB.r).toFixed(3), frame: $('frameBtn').textContent, warp: WARP_NAMES[warpEff] };
}"""
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(); errs = []
        pg = await b.new_page(viewport={'width': 900, 'height': 650})
        pg.on('pageerror', lambda e: errs.append(str(e))); pg.on('console', lambda m: errs.append(m.text) if m.type == 'error' else None)
        await pg.goto('http://localhost:8765/index.html'); await pg.wait_for_timeout(800)
        res = {}
        res['top'] = await pg.evaluate("[...lpList.querySelectorAll('.lp')].map(b => b.querySelector('.lp-name').textContent + ' | ' + b.querySelector('.lp-desc').textContent)")
        await pg.screenshot(path=f'{OUT}/start_menu.png')
        await pg.click('[data-cat=lp]'); await pg.wait_for_timeout(300)
        res['lp_list'] = await pg.evaluate("[...lpList.querySelectorAll('.lp')].map(b => b.dataset.lp)")
        await pg.screenshot(path=f'{OUT}/start_lp.png')
        await pg.click('[data-lp=L4]'); await pg.wait_for_timeout(200)
        await pg.click('[data-back]'); await pg.wait_for_timeout(200)
        res['after_lp'] = await pg.evaluate("[startLP, lpList.querySelector('[data-cat=lp] .lp-desc').textContent, $('launchBtn').textContent]")
        await pg.click('[data-cat=gc]'); await pg.wait_for_timeout(300)
        res['gc_count'] = await pg.evaluate("lpList.querySelectorAll('.lp.item').length")
        res['gc_first'] = await pg.evaluate("[...lpList.querySelectorAll('.lp.item .nm')].slice(0, 4).map(e => e.textContent)")
        await pg.screenshot(path=f'{OUT}/start_gc.png')
        await pg.fill('.lp-list input[type=search]', '5139'); await pg.wait_for_timeout(200)
        res['search'] = await pg.evaluate("[...lpList.querySelectorAll('.lp.item .nm')].map(e => e.textContent)")
        await pg.click('.lp.item'); await pg.wait_for_timeout(500)
        res['hint'] = await pg.evaluate("$('lpHint') ? $('lpHint').textContent : document.querySelector('.lp-hint')?.textContent")
        res['launch'] = await pg.evaluate("$('launchBtn').textContent")
        await pg.screenshot(path=f'{OUT}/start_omega_menu.png')
        await pg.keyboard.press('Backspace'); await pg.wait_for_timeout(200)
        res['back_closes_sub'] = await pg.evaluate("[startSub, menuOpen()]")
        await pg.click('[data-cat=dw]'); await pg.wait_for_timeout(300)
        res['dw_count'] = await pg.evaluate("lpList.querySelectorAll('.lp.item').length")
        await pg.click('[data-sort=az]'); await pg.wait_for_timeout(200)
        res['dw_az'] = await pg.evaluate("[...lpList.querySelectorAll('.lp.item .nm')].slice(0, 5).map(e => e.textContent)")
        await pg.screenshot(path=f'{OUT}/start_dw.png')
        # every object: orbit inside SOI
        for k, v in res.items(): print(k, json.dumps(v), flush=True)
        res = {}
        res['all'] = await pg.evaluate("""() => { const bad = []; let worst = 0;
          for (let k = 0; k < SAT_CFG.nSat; k++) { const s = satStartState(k); const f = s.orbit.r / s.orbit.soi; worst = Math.max(worst, f);
            if (!(f < 0.5) || !isFinite(s.orbit.v) || !(s.orbit.v > 0)) bad.push([SAT_DATA[k].name, f, s.orbit.v]); }
          return { worst_r_over_soi: +worst.toFixed(3), bad }; }""")
        print('all', json.dumps(res['all']), flush=True)
        for name in ['NGC 5139', 'Fornax', 'LMC', 'SMC', 'Sagittarius', 'NGC 104', 'Draco', 'Crater II', 'Antlia II', 'Palomar 5', 'Ursa Major III']:
            k = await pg.evaluate(f"SAT_DATA.findIndex(o => o.name === '{name}')")
            if k < 0: res[name] = 'missing'; continue
            await pg.evaluate(f"selectLP('sat:{k}')"); await pg.wait_for_timeout(200)
            await pg.click('#launchBtn'); await pg.wait_for_timeout(700)
            await pg.evaluate("window.ORB = satStartState(satStartIdx(startLP)).orbit")
            r = await pg.evaluate(FLY, [3000]); await pg.wait_for_timeout(700)
            r['frame_after'] = await pg.evaluate("$('frameBtn').textContent")
            res[name] = r; print(name, json.dumps(r), flush=True)
            if name == 'NGC 5139':
                await pg.evaluate("setView('map')"); await pg.wait_for_timeout(600); await pg.screenshot(path=f'{OUT}/start_omega_map.png')
            await pg.evaluate("openMenu ? openMenu() : $('menuBtn').click()"); await pg.wait_for_timeout(300)
        # legacy keys
        await pg.keyboard.press('6'); res['key6'] = await pg.evaluate("startLP")
        await pg.keyboard.press('3'); res['key3'] = await pg.evaluate("startLP")
        await pg.set_viewport_size({'width': 390, 'height': 800}); await pg.click('[data-cat=dw]'); await pg.wait_for_timeout(300)
        await pg.screenshot(path=f'{OUT}/start_dw_phone.png')
        await pg.set_viewport_size({'width': 800, 'height': 380}); await pg.wait_for_timeout(300)
        await pg.screenshot(path=f'{OUT}/start_dw_land.png')
        for k, v in res.items(): print(k, json.dumps(v))
        print('errors', errs[:5]); await b.close()
asyncio.run(main())
