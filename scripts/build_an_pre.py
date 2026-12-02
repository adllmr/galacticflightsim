"""Compute the orbit analysis window's frequencies for the default settings at t = 0 (AN_PRE in index.html), in the page served on
localhost:8765, and write them into docs/index.html. Run from the project folder after changing the potential or the objects."""
import asyncio, json
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=['--use-gl=swiftshader']); pg = await b.new_page(viewport={'width': 900, 'height': 700})
        await pg.goto('http://localhost:8765/index.html'); await pg.wait_for_timeout(2000)
        r = await pg.evaluate("""(() => { const t0 = performance.now(), list = [], C = SAT_CFG, Om = Omega;
          for (const k of [C.sun, ...Array.from({ length: C.nSat }, (_, k) => k)]) { const a = anAnalyse(factState(k).slice(0, 6), Om, {});
            list.push([k, +a.OR.toPrecision(7), +a.Ophi.toPrecision(7), isFinite(a.Oz) ? +a.Oz.toPrecision(7) : null, +Om.toPrecision(7), 0]); }
          return { key: anCfgKey(), n: C.nSat, t: flightTime, ms: Math.round(performance.now() - t0), list }; })()""")
        print(r['key'], r['n'], r['t'], r['ms'])
        import re; p = 'docs/index.html'; s = open(p).read(); s2 = re.sub(r'const AN_PRE = \{.*?\};', 'const AN_PRE = ' + json.dumps({'key': r['key'], 'n': r['n'], 'list': r['list']}, separators=(',', ':')).replace('\\', '\\\\') + ';', s, count=1, flags=re.S); open(p, 'w').write(s2)
        await b.close()
asyncio.run(main())
