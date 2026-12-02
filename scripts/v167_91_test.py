"""v167.91 (the user): the 12 Gaia DR4 black-hole binaries without a measured radial velocity take the one expected from the Galaxy's rotation
(not 0): each system's Galactic velocity then disc-like (v_R, v_z and v_phi less the circular speed within 120 km/s: a thick disc's spread at most of the circular speed), and the
factfile says the radial velocity is an estimate."""
import asyncio, sys
from playwright.async_api import async_playwright
LAUNCHED = "!menuOpen() && !pathInFlight && path.count > 0"
res = []
def check(name, ok, info=''): res.append(bool(ok)); print(('PASS ' if ok else 'FAIL ') + name, info, flush=True)
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(); pg = await b.new_page(); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)[:200]))
        await pg.goto('http://localhost:8765/index.html'); await pg.wait_for_timeout(2000)
        await pg.evaluate("openMenu(); selectLP('earth'); launch()"); await pg.wait_for_function(LAUNCHED, timeout=120000)
        r = await pg.evaluate("""(() => { const L = starObjs(), out = {};
          for (let j = 0; j < L.length; j++) { const o = L[j]; if (!o.rvE) continue; const k = SAT_CFG.sun + 1 + j, s = factState(k), R = Math.hypot(s[0], s[1]);
            const vR = (s[0] * s[3] + s[1] * s[4]) / R, vphi = (s[0] * s[4] - s[1] * s[3]) / R; grav(s[0], s[1], a, s[2]); const vc = Math.sqrt(Math.max(0, -(gX * s[0] + gY * s[1])));
            const f = factOf({ kind: 'star', k, j }); const txt = JSON.stringify(f);
            out[o.name] = [Math.round(vR * KMS), Math.round(Math.abs(vphi) * KMS - vc * KMS), Math.round(s[5] * KMS), o.rvE.v, /not measured: the velocity expected/.test(txt)]; }
          return out; })()""")
        bad = {k: v for k, v in r.items() if not (abs(v[0]) <= 120 and abs(v[1]) <= 120 and abs(v[2]) <= 120)}
        check('12 systems with an expected radial velocity, their Galactic velocities disc-like', len(r) == 12 and not bad, r)
        check('their factfiles say the radial velocity is not measured', all(v[4] for v in r.values()), {k: v[4] for k, v in r.items()})
        check('no page errors', not errs, errs[:3])
        await b.close()
    print(f'{sum(res)}/{len(res)} passed'); return all(res)
sys.exit(0 if asyncio.run(main()) else 1)
