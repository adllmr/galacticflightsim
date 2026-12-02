"""v167.69: a correction waiting to be worked out at its time has its line in the manoeuvre panel (when, and that it's worked out then) and
a toast after the burn before it, and Execute/Abort stays usable; km among the journey planner's units (a planet's orbit defaults to km);
a planet's orbit radius under its surface or beyond its sphere of influence warned about."""
import asyncio, re, sys, time
from playwright.async_api import async_playwright
LAUNCHED = "!menuOpen() && !pathInFlight && path.count > 0"
res = []
def check(name, ok, info=''): res.append(bool(ok)); print(('PASS ' if ok else 'FAIL ') + name, info, flush=True)
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(); pg = await b.new_page(viewport={'width': 1100, 'height': 700}); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)[:200]))
        await pg.goto('http://localhost:8765/index.html'); await pg.wait_for_timeout(2500)
        await pg.evaluate("openMenu(); selectLP('pld:2'); launch()"); await pg.wait_for_function(LAUNCHED, timeout=120000); await pg.wait_for_timeout(1500)
        await pg.evaluate("window._BI = plList().findIndex(p => p.name === 'Barnard b'); setView('pilot'); setTarget(plBody(_BI), true); J.defK = -1; jOpen(true)"); await pg.wait_for_timeout(500)
        await pg.click('[data-jg="orbit"]'); await pg.wait_for_timeout(300)
        r = await pg.evaluate("[[...jEl.offU.options].map(o => o.value), jEl.offU.value, +jEl.off.value, jEl.offWarn.hidden]")
        check('units: km, AU, pc, kpc; an orbit round Barnard b defaults to km, no warning', r[0] == ['km', 'AU', 'pc', 'kpc'] and r[1] == 'km' and r[2] > 0 and r[3], r)
        W = "(v, u) => { jEl.off.value = v; jEl.offU.value = u; jEl.off.dispatchEvent(new Event('input')); return [jEl.offWarn.hidden, jEl.offWarn.textContent]; }"
        a = await pg.evaluate(f"({W})(1000, 'km')"); c = await pg.evaluate(f"({W})(0.5, 'AU')"); d = await pg.evaluate(f"({W})(20000, 'km')")
        check('orbit radius under the surface warned; beyond the sphere of influence warned; a sensible one not', not a[0] and 'surface' in a[1] and not c[0] and 'sphere of influence' in c[1] and d[0], [a, c, d])
        f = await pg.evaluate(f"(() => {{ document.querySelector('[data-jg=\"flyby\"]').click(); return ({W})(1000, 'km'); }})()")
        check('a flyby passing under the surface warned too', not f[0] and 'surface' in f[1], f)
        await pg.evaluate(f"document.querySelector('[data-jg=\"orbit\"]').click(); ({W})(20000, 'km')")
        await pg.click('#jPlan')
        await pg.wait_for_function("!J.busy && J.routes.length && J.routes.every(r => r.fine)", timeout=400000, polling=500)
        await pg.evaluate("(() => { J.sel = J.routes.findIndex(r => r.name.startsWith('Balanced')); jEl.corr.checked = true; jAccept(); })()"); await pg.wait_for_timeout(3000)
        await pg.evaluate("window._T = []; const _nt = nodeToast; nodeToast = (m, ...a) => { _T.push(m); return _nt(m, ...a); }; jOpen(false); nodeOpen(false); nodeExecute(true)")
        await pg.wait_for_function("node && node.corr && node.deferAt !== undefined && !(nodeDvKms() > 0)", timeout=300000, polling=200)
        await pg.evaluate("nodeOpen(true)"); await pg.wait_for_timeout(800)
        r = await pg.evaluate("[nodeEl.sum.textContent, nodeEl.exec.disabled, nodeEl.exec.textContent, _T.filter(t => /next, a correction in/.test(t))]")
        check('waiting for a correction: the panel says when (and that it is worked out then); Abort usable; the toast after the burn says so', 'a correction' in r[0] and re.search(r'in [0-9]', r[0]) and not r[1] and r[2] == 'Abort' and r[3], r)
        check('no page errors', not errs, errs[:3])
        await b.close()
    print(f'{sum(res)}/{len(res)} passed'); return all(res)
sys.exit(0 if asyncio.run(main()) else 1)
