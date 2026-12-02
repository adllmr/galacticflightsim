"""v167.59: Sun-Earth L4 held (no rails on an orbit shared with a planet; the planets' indirect term); the Lagrange point's marker and the
planets steady (filtered rounding); Find's Lagrange points grouped by system and in their planet's list."""
import asyncio, sys
from playwright.async_api import async_playwright
LAUNCHED = "!menuOpen() && !pathInFlight && path.count > 0"
res = []
def check(name, ok, info=''): res.append(bool(ok)); print(('PASS ' if ok else 'FAIL ') + name, info, flush=True)
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(); pg = await b.new_page(viewport={'width': 1100, 'height': 700}); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)[:200]))
        await pg.goto('http://localhost:8765/index.html'); await pg.wait_for_timeout(2500)
        await pg.evaluate("openMenu(); selectLP('pll:2:4'); launch()"); await pg.wait_for_function(LAUNCHED, timeout=120000); await pg.wait_for_timeout(1500)
        # the marker sitting on L4: its direction steady
        await pg.evaluate("setView('pilot'); resumeClock(); setWarp(WARP_ONE)"); await pg.wait_for_timeout(1500)
        j = await pg.evaluate("""new Promise(res => { const S = []; let n = 0; function tick() { const h = pilotHits.find(h => h.k === targetBody); if (h) S.push([h.x, h.y]); if (++n < 40) requestAnimationFrame(tick); else {
          let m = 0; for (let i = 1; i < S.length; i++) m = Math.max(m, Math.hypot(S[i][0] - S[i-1][0], S[i][1] - S[i-1][1])); res([S.length, m]); } } requestAnimationFrame(tick); })""")
        # (v167.83, the user: the point's marker hidden while the ship sits within 100 m of it)
        check("sitting on Sun-Earth L4: its marker hidden (within 100 m of it)", j[0] == 0, j)
        await pg.evaluate("setView('map'); setWarp(6)")
        D = []
        for k in range(6):
            await pg.wait_for_timeout(5000)
            D.append(await pg.evaluate("""(() => { const P = [0,0,0], s = trajState(); pllPosRot(2, 4, s.t, P); return [+tToYr(s.t).toFixed(1), Math.round(Math.hypot(s.x - P[0], s.y - P[1], s.z - P[2]) * AU_KM / AU_U() / 1000)]; })()"""))
        check('Sun-Earth L4 held for ~30 years at 1 yr/s (librating within 6 million km; v167.58 ran off at ~30,000 km a year on rails)', D[-1][0] > 20 and max(x[1] for x in D) < 6000, D)
        await pg.evaluate("setWarp(WARP_ONE); openFind()"); await pg.wait_for_timeout(500)
        names = lambda: pg.evaluate("[...findList.querySelectorAll('.fpick')].map(b => b.textContent.split('\\n')[0])")
        await pg.click('[data-fcat="lp"]'); await pg.wait_for_timeout(300); a = await names()
        await pg.click('[data-grp="lg2"]'); await pg.wait_for_timeout(300); g = await names()
        await pg.click('[data-fback]'); await pg.click('[data-fcat="pl"]'); await pg.wait_for_timeout(200); await pg.click('[data-grp="pl2"]'); await pg.wait_for_timeout(300); e = await names()
        check("Find, Lagrange: a group per system (the Sun's eight planets', the Earth-Moon's, the bar's), each opening its five", len(a) == 10 and all('Lagrange points' in x for x in a) and len(g) == 5 and all(x.startswith('Sun–Earth L') for x in g), [a[:3], g])
        check("Find, Planets, the Earth: the Earth, then the Sun-Earth and Earth-Moon points", len(e) == 11 and e[0].startswith('Earth'), e[:3])
        check('no page errors', not errs, errs[:3])
        await b.close()
    print(f'{sum(res)}/{len(res)} passed'); return all(res)
sys.exit(0 if asyncio.run(main()) else 1)
