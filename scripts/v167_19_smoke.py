"""v167.19 scratch: the nebulae as bodies; their starts' orbits."""
import asyncio, sys, json
from playwright.async_api import async_playwright
LAUNCHED = "!menuOpen() && !pathInFlight && path.count > 0"
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=['--use-gl=swiftshader', '--enable-unsafe-swiftshader']); pg = await b.new_page(viewport={'width': 640, 'height': 400})
        errs = []; pg.on('pageerror', lambda e: errs.append(str(e)[:300]))
        await pg.goto('http://localhost:8765/index.html'); await pg.wait_for_timeout(1500)
        await pg.evaluate("openMenu(); selectLP('sun'); launch()"); await pg.wait_for_function(LAUNCHED, timeout=90000)
        print('errs', errs)
        r = await pg.evaluate("""NEB_MENU.map(k => { const st = nebStartState(k), o = st.orbit, nb = st.nb; return [k, nb.kb, SAT_DATA[nb.kb].name, +(o.r*KPC*1000).toFixed(2), +(o.v*KMS).toFixed(2), +(o.M*MW_MU).toFixed(0), +o.P.toFixed(3), +(o.rJ*KPC*1000).toFixed(1), +(o.soi*KPC*1000).toFixed(2), Math.round(2*Math.PI*o.r/o.v*MYR)]; })""")
        for x in r: print(x)
        r = await pg.evaluate("""findDB().filter(e => e.cat === 'neb').map(e => [e.name, e.k, e.type])""")
        print(r)
        for key in ['orion', 'eagle', 'horsehead']:
            await pg.evaluate(f"openMenu(); selectLP('neb:{key}'); launch()"); await pg.wait_for_function(LAUNCHED, timeout=90000); await pg.wait_for_timeout(1500)
            r = await pg.evaluate("[targetBody, FR.k, soiBody, SAT_DATA[targetBody] && SAT_DATA[targetBody].name]")
            print(key, r)
            f = await pg.evaluate("JSON.stringify(factOf({kind:'body', k: targetBody, name: 'x', type: 't'}).secs)")
            print(f[:900])
        print('errs', errs)
        await b.close()
asyncio.run(main())
