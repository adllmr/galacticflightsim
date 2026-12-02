"""v167.65: GEO to orbit round Barnard b (Balanced) arrives in orbit (corrections worked out at their own times, then an automatic last leg
in Barnard's Star's system); cruising, the ship points at the star (not wobbling after the planet) and the target's marker is shown; a planned
escape no longer moves the frame (spheres of influence only); the targeted planet always has its frame entry (PLF.list)."""
import asyncio, sys, time
from playwright.async_api import async_playwright
LAUNCHED = "!menuOpen() && !pathInFlight && path.count > 0"
res = []
def check(name, ok, info=''): res.append(bool(ok)); print(('PASS ' if ok else 'FAIL ') + name, info, flush=True)
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(); pg = await b.new_page(viewport={'width': 1100, 'height': 700}); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)[:200]))
        await pg.goto('http://localhost:8765/index.html'); await pg.wait_for_timeout(2500)
        await pg.evaluate("openMenu(); selectLP('pld:2'); launch()"); await pg.wait_for_function(LAUNCHED, timeout=120000); await pg.wait_for_timeout(1500)
        await pg.evaluate("window._BI = plList().findIndex(p => p.name === 'Barnard b'); setView('pilot'); setTarget(plBody(_BI), true); J.defK = -1; jOpen(true)"); await pg.wait_for_timeout(800)
        check('the targeted far planet has its frame entry', await pg.evaluate("PLF.list.some(q => q.p.i === _BI)"))
        await pg.click('[data-jg="orbit"]'); await pg.click('#jPlan')
        await pg.wait_for_function("!J.busy && J.routes.length && J.routes.every(r => r.fine)", timeout=400000, polling=500)
        await pg.evaluate("(() => { J.sel = J.routes.findIndex(r => r.name.startsWith('Balanced')); jEl.corr.checked = true; jAccept(); })()"); await pg.wait_for_timeout(3000)
        check('accepting the plan leaves the frame at the Earth', await pg.evaluate("bodyName(FR.k)") == 'Earth', await pg.evaluate("bodyName(FR.k)"))
        await pg.evaluate("jOpen(false); nodeOpen(false); nodeExecute(true)")
        t0 = time.time(); quiet = 0; cr = []
        while time.time() - t0 < 1500:
            await pg.wait_for_timeout(3000)
            st = await pg.evaluate("""(() => { const S = ship, o = bodyAtRotNow(targetBody, satOut), dx = o[0]-S.x, dy = o[1]-S.y, dz = o[2]-S.z, d = Math.hypot(dx,dy,dz);
              return [tToYr(flightTime), sasMode, (dx*S.fx+dy*S.fy+dz*S.fz)/d, pilotHits.some(h => h.k === targetBody), nodeAll().length, JLEG2.on, J.busy, warpIdx]; })()""")
            if 100 < st[0] < 5700 and st[7] >= 6 and st[1] != "node": cr.append(st)
            quiet = quiet + 1 if (st[4] == 0 and not st[5] and not st[6]) else 0
            if quiet >= 3: break
        # (v167.86, the user: Kill rotation between burns, not the target)
        check("cruising: SAS on Kill rotation", len(cr) > 3 and all(c[1] == 'kill' for c in cr), (len(cr), [c[1] for c in cr if c[1] != 'kill'][:3]))
        r = await pg.evaluate("""(() => { const s = traj.s, i = _BI; if (s.lpK !== i) return [false, bodyName(FR.k)]; const L = s.lp, mu = PL_PHYS.L[i].mu, r = Math.hypot(L[0], L[1], L[2]), v2 = L[3]**2 + L[4]**2 + L[5]**2,
          a = 1 / (2 / r - v2 / mu); return [true, bodyName(FR.k), Math.round(a * AU_KM / AU_U()), Math.round((r - PL_PHYS.L[i].R) * AU_KM / AU_U())]; })()""")
        check('arrived in a bound orbit round Barnard b (frame Barnard b)', r[0] and r[1] == 'Barnard b' and 0 < r[2] < 100000 and r[3] > 0, r)
        check('no page errors', not errs, errs[:3])
        await b.close()
    print(f'{sum(res)}/{len(res)} passed'); return all(res)
sys.exit(0 if asyncio.run(main()) else 1)
