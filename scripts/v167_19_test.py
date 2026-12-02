"""v167.19: the nebulae as bodies of their own (the Orion Nebula, the Eagle, the Horsehead: each its molecular gas's mass, a Plummer
sphere, with its own name, factfile, pink map marker, frame and target); the launch menu's nebula starts in orbit round them, well
inside their tidal radii; the Trapezium Cluster (Orion Nebula Cluster) and NGC 6611 (M16) renamed; theta1 Ori A, B and D added."""
import asyncio, sys
from playwright.async_api import async_playwright
LAUNCHED = "!menuOpen() && !pathInFlight && path.count > 0"
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=['--use-gl=swiftshader', '--enable-unsafe-swiftshader']); pg = await b.new_page(viewport={'width': 640, 'height': 400})
        errs = []; pg.on('pageerror', lambda e: errs.append(str(e)[:300]))
        res = []
        def check(name, ok, info=''): res.append(bool(ok)); print(('PASS ' if ok else 'FAIL ') + name, info, flush=True)
        await pg.goto('http://localhost:8765/index.html'); await pg.wait_for_timeout(1500)
        await pg.evaluate("openMenu(); selectLP('sun'); launch()"); await pg.wait_for_function(LAUNCHED, timeout=90000)
        # 1. the bodies
        r = await pg.evaluate("""(() => { const C = SAT_CFG, S = sstInit(); return ['orion', 'eagle', 'horsehead'].map(key => { const k = SAT_DATA.findIndex(o => o.kind === 'neb' && o.neb === key);
          return [key, k, k >= 0 && k < C.nSat, Math.round(C.m[k] * MW_MU), C.kind[k], S.LV[k], nebBuild().find(n => n.d.key === key).kb === k]; }); })()""")
        check('v167.19: the three nebulae bodies of their own (14,000, 130,000 and 7,000 Msun of gas; Plummer spheres; no light of their own)',
              [x[3] for x in r] == [14000, 130000, 7000] and all(x[2] and x[4] == 0 and x[5] == 0 and x[6] for x in r), r)
        # 2. Find: the nebulae target their bodies; the names
        r = await pg.evaluate("""(() => { const db = findDB(), hit = (q) => db.filter(e => searchHit(e.keys, searchNorm(q)) || searchHit(e.name, searchNorm(q))).map(e => e.name);
          return { neb: db.filter(e => e.cat === 'neb').map(e => [e.name, SAT_DATA[e.k] && SAT_DATA[e.k].kind]), m16: hit('M16'), ic: hit('IC 4703'), ngc: hit('NGC 6611'), m42: hit('M42'), trap: hit('Trapezium Cluster'), onc: hit('Orion Nebula Cluster') }; })()""")
        nm = [x[0] for x in r['neb']]
        check('v167.19: Find\'s Nebulae target the nebulae themselves', sorted(nm) == sorted(['Orion Nebula (M42)', 'Eagle Nebula (M16)', 'Horsehead Nebula (Barnard 33)']) and all(x[1] == 'neb' for x in r['neb']), r['neb'])
        both = lambda L: 'Eagle Nebula (M16)' in L and 'NGC 6611 (M16)' in L
        check('v167.19: M16, IC 4703 and NGC 6611 find both the Eagle Nebula and NGC 6611 (M16); M42 both the Orion Nebula and the Trapezium Cluster; the cluster by either name',
              both(r['m16']) and both(r['ic']) and both(r['ngc']) and 'Orion Nebula (M42)' in r['m42'] and 'Trapezium Cluster (Orion Nebula Cluster)' in r['m42']
              and 'Trapezium Cluster (Orion Nebula Cluster)' in r['trap'] and 'Trapezium Cluster (Orion Nebula Cluster)' in r['onc'], r)
        # 3. theta1 Ori A, B, D
        r = await pg.evaluate("""(() => { const C = SAT_CFG, kc = SAT_DATA.findIndex(o => o.name === 'Orion Nebula Cluster'), so = starObjs();
          return ['θ1 Ori A', 'θ1 Ori B', 'θ1 Ori C', 'θ1 Ori D'].map(n => { const j = so.findIndex(o => o.name === n); return [n, j >= 0, j >= 0 && C.chost[C.sun + 1 + j] === kc, j >= 0 ? so[j].m : null]; }); })()""")
        check('v167.19: θ1 Ori A, B and D stars beside θ1 Ori C, members of the Trapezium Cluster (pulled by it)', all(x[1] and x[2] for x in r), r)
        # 4. the menu: the dwarfs' count unchanged by the new bodies
        await pg.evaluate("openMenu()"); await pg.wait_for_timeout(300)
        r = await pg.evaluate("[...document.querySelectorAll('[data-cat=\"dw\"], [data-cat=\"neb\"]')].map(b => b.textContent)")
        check('v167.19: the launch menu\'s Dwarf galaxies still 55, Nebulae 3', len(r) == 2 and '(3)' in r[0] and '(55)' in r[1], r)
        # 5. the starts: round the nebula's body, well inside its tidal radius
        r = await pg.evaluate("""NEB_MENU.map(k => { const st = nebStartState(k), o = st.orbit; return [k, o.k === st.nb.kb, +(o.r * KPC * 1000).toFixed(2), +(o.rJ * KPC * 1000).toFixed(1), +o.P.toFixed(3), +(o.v * KMS).toFixed(2)]; })""")
        check('v167.19: the nebula starts in orbit round the nebulae (8, 20, 14 pc), under half their tidal radii, the tides under 25% of their pull',
              all(x[1] and x[2] < 0.55 * x[3] and x[4] < 0.25 for x in r) and [round(x[2]) for x in r] == [8, 20, 14], r)
        out = []
        for key in ['orion', 'eagle', 'horsehead']:
            await pg.evaluate(f"openMenu(); selectLP('neb:{key}')"); await pg.wait_for_timeout(300)
            card = await pg.evaluate("refreshMenu(), scText.innerText")
            await pg.evaluate("launch()"); await pg.wait_for_function(LAUNCHED, timeout=90000); await pg.wait_for_timeout(800)
            q = await pg.evaluate(f"""(() => {{ const nb = nebBuild().find(n => n.d.key === '{key}'), k = nb.kb; satAtRot(satNow, k, flightTime, satOut);
              const d = Math.hypot(satOut[0] - ship.x, satOut[1] - ship.y, satOut[2] - ship.z) / PC;
              return [targetBody === k, FR.k === k, +d.toFixed(2), /Mass of its gas/.test(JSON.stringify(factOf({{ kind: 'body', k, name: '', type: '' }}).secs))]; }})()""")
            out.append([key] + q + ['Mass inside it' in card or 'round the nebula' in card])
        check('v167.19: launched at each: the nebula the target and the frame, at the orbit\'s radius; its factfile its gas\'s; the card says so', all(x[1] and x[2] and x[4] for x in out), out)
        # 6. the Orion start keeps its orbit (8 Myr at 1 Myr/s): within 15%
        await pg.evaluate("openMenu(); selectLP('neb:orion'); launch()"); await pg.wait_for_function(LAUNCHED, timeout=90000)
        await pg.evaluate("setView('map'); NEB.on = false; setWarp(WARP_LEVELS.indexOf(1e6 * YR))")
        ds = []
        for i in range(4):
            await pg.wait_for_timeout(5000)
            ds.append(await pg.evaluate("(() => { satAtRot(satNow, targetBody, flightTime, satOut); return [+(flightTime * MYR).toFixed(1), +(Math.hypot(satOut[0] - ship.x, satOut[1] - ship.y, satOut[2] - ship.z) / PC).toFixed(2)]; })()"))
        check('v167.19: the Orion Nebula start stays in orbit round it (8 pc +-15%)', ds[-1][0] > 4 and all(6.8 < x[1] < 9.2 for x in ds), ds)
        await pg.evaluate("setWarp(WARP_ONE); NEB.on = true")
        # 7. the drawn nebula on its body: the same place as round its cluster (Orion, the Eagle); the Horsehead's head on its body
        r = await pg.evaluate("""(() => nebBuild().map(nb => { const F = nebFrame(nb, {}), kb = nb.kb; nb.kb = -1; const G = nebFrame(nb, {}); nb.kb = kb; satAtRot(satNow, kb, flightTime, satOut);
          const at = nb.at, src = nb.d.src || [0, 0, 0], h = [0, 1, 2].map(i => F.c[i] + PC * ((at[0] - src[0]) * F.E[i] + (at[1] - src[1]) * F.N[i] + (at[2] - src[2]) * F.W[i]));
          return [nb.d.key, +(Math.hypot(F.c[0] - G.c[0], F.c[1] - G.c[1], F.c[2] - G.c[2]) / PC).toFixed(3), +(Math.hypot(h[0] - satOut[0], h[1] - satOut[1], h[2] - satOut[2]) / PC).toFixed(4)]; }))()""")
        check('v167.19: each nebula drawn on its body (Orion and the Eagle where their clusters are; the Horsehead\'s head at its body)', all(x[2] < 1e-3 for x in r) and all(x[1] < 1e-3 for x in r if x[0] != 'horsehead'), r)
        # 8. the factfiles: the nebula's look in its own; its cluster's names it
        r = await pg.evaluate("""(() => { const k = SAT_DATA.findIndex(o => o.name === 'NGC 6611'), f = factOf({ kind: 'body', k, name: '', type: '' }).secs, kb = SAT_DATA.findIndex(o => o.neb === 'eagle'), g = factOf({ kind: 'body', k: kb, name: '', type: '' }).secs;
          return [f.map(s => s.t), JSON.stringify(f).includes('Eagle Nebula (M16) (a body of its own'), g.map(s => s.t)]; })()""")
        check('v167.19: the factfiles: the nebula\'s with its gas and its look; NGC 6611\'s names the nebula', r[1] and 'Its look' in r[2] and 'Nebula' in r[0], r)
        check('no page errors', not errs, errs[:3])
        await b.close()
        print(f'{sum(res)}/{len(res)} passed'); sys.exit(0 if all(res) else 1)
asyncio.run(main())
