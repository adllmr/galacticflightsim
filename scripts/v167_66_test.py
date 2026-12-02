"""v167.66: within a star's planetary system the ship's state is held relative to the star (s.sp), so its place relative to the star's
planets and their Lagrange points is exact: at Sun-Earth L2 the distance no longer flickers by the absolute places' rounding (0.5-33 km);
a start in orbit round the Sun is held so; leaving the Earth's sphere the state is carried over exactly."""
import asyncio, sys, time
from playwright.async_api import async_playwright
LAUNCHED = "!menuOpen() && !pathInFlight && path.count > 0"
res = []
def check(name, ok, info=''): res.append(bool(ok)); print(('PASS ' if ok else 'FAIL ') + name, info, flush=True)
async def launch(pg, lp):
    await pg.evaluate(f"openMenu(); selectLP('{lp}'); launch()"); await pg.wait_for_function(LAUNCHED, timeout=120000); await pg.wait_for_timeout(1500)
D = """(() => { const e = spRel(targetBody, [0, 0, 0]); bodyAtRotNow(targetBody, satOut); const K = AU_KM / AU_U();
  return [e ? Math.hypot(...e) * K : -1, Math.hypot(satOut[0] - ship.x, satOut[1] - ship.y, satOut[2] - ship.z) * K, traj.shownP ? traj.shownP.spK : null]; })()"""
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(); pg = await b.new_page(viewport={'width': 1000, 'height': 640}); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)[:200]))
        await pg.goto('http://localhost:8765/index.html'); await pg.wait_for_timeout(2500)
        await launch(pg, 'pll:2:2'); sun = await pg.evaluate("SAT_CFG.sun")
        a = []
        for i in range(12): await pg.wait_for_timeout(250); a.append(await pg.evaluate(D))
        check('at Sun-Earth L2: held relative to the Sun; exactly on L2 (under 1 m) at 1 s/s', all(x[2] == sun for x in a) and max(x[0] for x in a) < 1e-3, [round(x[0], 4) for x in a[:4]])
        await pg.evaluate("setWarp(3)"); b3 = []
        for i in range(20): await pg.wait_for_timeout(250); b3.append(await pg.evaluate(D))
        d = [x[0] for x in b3]; jumps = max(abs(d[i + 1] - d[i]) for i in range(len(d) - 1))
        check('warping off L2: the distance grows smoothly (steps under 1 km; the absolute places\' rounding was 15-30 km)', jumps < 1 and d[-1] >= d[0], [round(x, 3) for x in d[::4]])
        check('...and agrees with the absolute places within their rounding (60 km)', max(abs(x[0] - x[1]) for x in b3) < 60, round(max(abs(x[0] - x[1]) for x in b3), 1))
        await pg.evaluate("setWarp(WARP_ONE)")
        # (v167.67, the user: at Earth-Moon L1 still a 33 km flicker: the ship there is in the Earth's or the Moon's frame)
        await launch(pg, 'pll:8:1'); await pg.evaluate("setWarp(3)"); m = []
        for i in range(16): await pg.wait_for_timeout(250); m.append(await pg.evaluate(D + ".concat([traj.shownP.lpK])"))
        d = [x[0] for x in m]
        check('at Earth-Moon L1 (in a planet\'s frame): exact (no jump over 1 km; the absolute places\' up to ~30 km)', all(x[3] is not None and x[3] >= 0 for x in m) and min(d) >= 0 and max(abs(d[i + 1] - d[i]) for i in range(len(d) - 1)) < 1, ([round(x, 3) for x in d[::4]], round(max(abs(x[0] - x[1]) for x in m), 1)))
        await pg.evaluate("setWarp(WARP_ONE)")
        await launch(pg, 'sunorb'); await pg.evaluate("setWarp(5)"); await pg.wait_for_timeout(2500); await pg.evaluate("setWarp(WARP_ONE)"); await pg.wait_for_timeout(500)
        check('a start in orbit round the Sun (on rails): the ship shown held relative to it', await pg.evaluate("traj.shownP.spK === SAT_CFG.sun && spRel(SAT_CFG.sun, [0, 0, 0]) !== null"), await pg.evaluate("[traj.s && traj.s.spK, traj.shownP && traj.shownP.spK]"))
        # leaving the Earth's sphere from a fast escape: the state carried over exactly (lp + the Earth's offset)
        await launch(pg, 'pld:2')
        r = await pg.evaluate("""(() => { const s = { ...traj.s }; const L = s.lp.slice(); const f = 1.6; L[3] *= f; L[4] *= f; L[5] *= f; s.lp = L; plSync(s, SATE);   // (an escape: GEO at 1.6 times its speed)
          let out = 0; for (let i = 0; i < 4000 && out < 3; i++) { integrate(s, 1, 2e-9); out = s.lpK >= 0 ? 0 : out + 1; } /* (v167.76: out for 3 steps: an escape past the Moon leaves its sphere into the Sun's frame for one step, then the Earth's) */ const i0 = 2, ok = s.lpK < 0 && s.spK === SAT_CFG.sun;
          plOff(i0, s.t, PL_O); const dE = Math.hypot(s.sp[0] - PL_O[0], s.sp[1] - PL_O[1], s.sp[2] - PL_O[2]) / PL_PHYS.L[i0].soi; return [ok, +dE.toFixed(3), s.lpK, s.spK]; })()""")
        check('escaping the Earth: out of its sphere, then held relative to the Sun (just outside the sphere)', r[0] and 1 < r[1] < 1.3, r)
        check('no page errors', not errs, errs[:3])
        await b.close()
    print(f'{sum(res)}/{len(res)} passed'); return all(res)
sys.exit(0 if asyncio.run(main()) else 1)
