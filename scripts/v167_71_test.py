"""v167.71: each frame drawn at its own moment (dispBegin/dispEnd): at 120 Hz (requestAnimationFrame driven at 8.3 ms, with jitter) in a low
orbit round Mercury the ship moves round the planet on the map at an even rate every frame (before, the clock's fixed 1/60 s ticks left about
every other frame without motion, the rest with one or two ticks' worth); the state is put back after drawing (the physics unchanged)."""
import asyncio, sys, math, statistics
from playwright.async_api import async_playwright
RAF = """(() => { const iv = 1000 / 120; let q = [], t0 = performance.now(), n = 0;
  window.requestAnimationFrame = (cb) => { q.push(cb); return ++n; }; window.cancelAnimationFrame = () => {};
  (function pump() { const now = performance.now(), cbs = q; q = []; for (const cb of cbs) { try { cb(now); } catch (e) { setTimeout(() => { throw e; }); } }
    setTimeout(pump, Math.max(0, iv + (Math.random() - 0.5) * 3 - (performance.now() - now))); })(); })();"""
LAUNCHED = "!menuOpen() && !pathInFlight && path.count > 0"
res = []
def check(name, ok, info=''): res.append(bool(ok)); print(('PASS ' if ok else 'FAIL ') + name, info, flush=True)
SAMPLE = """new Promise(res => { const out = []; const d0 = draw; draw = function (...a) { const v = d0.apply(this, a); const q = shipRel([0,0,0]); out.push([q[0], q[1], q[2], a[0], flightTime, DSP.on]); if (out.length >= 90) { draw = d0; res(out); } return v; }; })"""
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(); pg = await b.new_page(viewport={'width': 800, 'height': 500}); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)[:200]))
        await pg.add_init_script(RAF)
        await pg.goto('http://localhost:8765/index.html'); await pg.wait_for_timeout(2500)
        await pg.evaluate("openMenu(); selectLP('pl:0'); launch()"); await pg.wait_for_function(LAUNCHED, timeout=120000); await pg.wait_for_timeout(1500)
        for w, nm in [(2, '1 min/s'), (3, '1 h/s')]:
            await pg.evaluate(f"setView('map'); resumeClock(); setWarp({w})"); await pg.wait_for_timeout(2500)
            r = await pg.evaluate(SAMPLE); rates = []
            for i in range(1, len(r)):
                a, c = r[i-1][:3], r[i][:3]; ang = math.acos(max(-1, min(1, sum(x * y for x, y in zip(a, c)) / (math.hypot(*a) * math.hypot(*c)))))
                rates.append(ang / (r[i][3] - r[i-1][3]))
            m = statistics.mean(rates); still = sum(1 for x in rates if x < 0.2 * m)
            check(f'120 Hz, low Mercury orbit, map, {nm}: the ship turns round the planet evenly every frame (none still; spread under 5%)', still == 0 and statistics.pstdev(rates) < 0.05 * m and any(x[5] for x in r), (still, round(statistics.pstdev(rates) / m, 4)))
        # the state put back after drawing: outside a frame the ship is the trajectory's shown state at the clock's time
        r = await pg.evaluate("[DSP.on, traj.shown[0] === ship.x, Math.abs(traj.shownP.t - flightTime) * UNIT_S]")
        check('after each frame the state is put back (the ship shown at the clock, the trajectory untouched)', not r[0] and r[1] and r[2] < 1, r)
        check('no page errors', not errs, errs[:3])
        await b.close()
    print(f'{sum(res)}/{len(res)} passed'); return all(res)
sys.exit(0 if asyncio.run(main()) else 1)
