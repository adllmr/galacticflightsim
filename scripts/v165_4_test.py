"""v165.4: the date and time (UTC) on the clock panel (the Gregorian calendar against the browser's own Date; leap hours as Delta T grows);
an orbit round both stars of a binary patched (alpha Centauri AB: five times their widest separation; the planner from it in seconds, not
~1.5 min); a journey's cruise rate (the automatic warp held to it)."""
import asyncio, sys, time
from playwright.async_api import async_playwright
LAUNCHED = "!menuOpen() && !pathInFlight && path.count > 0"
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(); pg = await b.new_page(viewport={'width': 1200, 'height': 800}); errs = []
        await pg.add_init_script('Object.defineProperty(navigator, "hardwareConcurrency", { get: () => 6 })')
        pg.on('pageerror', lambda e: errs.append(str(e)))
        res = []
        def check(name, ok, info=''): res.append(bool(ok)); print(('PASS ' if ok else 'FAIL ') + name, info, flush=True)
        await pg.goto('http://localhost:8765/index.html'); await pg.wait_for_timeout(1500)
        await pg.evaluate("openMenu(); selectLP('sunorb'); launch()"); await pg.wait_for_function(LAUNCHED, timeout=90000); await pg.wait_for_timeout(400)
        r = await pg.evaluate("""(() => { const D = new Date(launchMs + 1000 * flightTime * MYR * 1e6 * 3.15576e7), U = utcAt(flightTime);
          return { shown: [$('utcTime').textContent, $('utcDay').textContent, $('utcYear').textContent], y: U.y, m: U.m, d: U.d, wd: U.wd, Dy: D.getUTCFullYear(), Dm: D.getUTCMonth() + 1, Dd: D.getUTCDate(), Dwd: D.getUTCDay() }; })()""")
        check('the clock panel: time UTC, weekday day month, year; today\'s date', r['shown'][0].endswith(' UTC') and (r['y'], r['m'], r['d'], r['wd']) == (r['Dy'], r['Dm'], r['Dd'], r['Dwd']), r)
        r = await pg.evaluate("""(() => { const bad = []; const yr = (y) => y / (MYR * 1e6);
          for (let i = 0; i < 400; i++) { const y = 0.37 + i * 2.13; const U = utcAt(yr(y)), D = new Date(launchMs + y * 3.15576e10);
            if (U.leapHours === 0 && (U.y !== D.getUTCFullYear() || U.m !== D.getUTCMonth() + 1 || U.d !== D.getUTCDate() || U.wd !== D.getUTCDay() || U.h !== D.getUTCHours() || U.mi !== D.getUTCMinutes())) bad.push(y); }
          return { bad: bad.slice(0, 5), L850: utcAt(yr(850)).leapHours, L900: utcAt(yr(900)).leapHours, L1e4: utcAt(yr(1e4)).leapHours }; })()""")
        check('the calendar over 850 years (leap years every 4, not 1900-style centuries, 2400 a leap year) as the browser\'s own Date', not r['bad'], r)
        check('leap hours: none in the first ~870 years, the first by 900, ~90 in 10,000 years (Delta T growing as 32 s per century squared)', r['L850'] == 0 and r['L900'] == 1 and 80 < r['L1e4'] < 100, r)
        # the cruise rate: the automatic warp held to it
        r = await pg.evaluate("(() => { const keep = cruiseRate, ku = cruiseUp; cruiseRate = 5e5 * YR; cruiseUp = 0; const L = cruiseLevel(WARP_LEVELS.length - 1), a = WARP_LEVELS[L] / YR, b = warpDt(WARP_LEVELS.indexOf(1e5 * YR)) * 60 * UNIT_S / YR, s = fmtRate(cruiseRate); cruiseRate = keep; cruiseUp = ku; return [a, b, s]; })()")
        check('a journey\'s cruise (v167.23: standard levels): 500 kyr/s cruises at the nearest standard level, 1 Myr/s; levels as they are', abs(r[0] - 1e6) < 1 and abs(r[1] - 1e5) < 1 and r[2] == '500 kyr/s', r)
        # alpha Centauri AB: the start patched; the planner quick
        j = await pg.evaluate("starObjs().findIndex(o => o.bary && /Centauri/.test(o.name) && o.nst === 2)")
        await pg.evaluate(f"openMenu(); selectLP('star:{j}'); launch()"); await pg.wait_for_function(LAUNCHED, timeout=90000)
        r = await pg.evaluate("""(() => { const s = trajState(), keep = [SATE, PATCH]; SATE = satClone(satNow, true); PATCH = true; let H = 0, why = 0;
          try { H = patchStep({ ...s }, null); why = patchWhy; } finally { [SATE, PATCH] = keep; } return { H, why, r: Math.hypot(...jHostRelNow(SAT_CFG.sun + 1 + %d).x) * KPC * 1000 * 206265 }; })()""" % j)
        check('round both stars of alpha Centauri AB: the start orbit (5 times their widest separation, ~180 AU) patched as one mass', r['H'] > 0 and 150 < r['r'] < 200, r)
        await pg.evaluate("setView('map'); setTarget(SAT_DATA.findIndex(o => o.name === 'NGC 6121'), true); jOpen(true)"); await pg.wait_for_timeout(300)
        await pg.click('[data-jg="rdv"]'); t0 = time.time(); await pg.click('#jPlan')
        await pg.wait_for_function("!J.busy && J.pruned && J.routes.length", timeout=300000, polling=250); dt = time.time() - t0
        check('the journey planner from alpha Centauri AB to NGC 6121: done in under 40 s (v165.3: ~93 s, the three-body orbit integrated to each departure)', dt < 40, round(dt, 1))
        check('no page errors', not errs, errs[:3])
        print(f'{sum(res)} of {len(res)} checks passed'); await b.close()
        sys.exit(0 if all(res) else 1)
asyncio.run(main())
