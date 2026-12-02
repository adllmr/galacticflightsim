"""v158: each open cluster's light in the game (its population's light per solar mass times its mass: sstInit), its distance, and the
dust's A_V to it from the Sun (the game's map, at the start) -> the JSON file named (data/oc_light_game_v1571.json: v157.1's data,
before any scaling; data/oc_light_game_pass1.json: after the first pass), for build_open_clusters.py's scaling to the
measured integrated V (Kharchenko et al. 2009). Needs the test server (scripts/srv.sh)."""
import asyncio, json, sys
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=['--use-gl=swiftshader']); pg = await b.new_page(viewport={'width': 1280, 'height': 800})
        await pg.goto('http://localhost:8765/index.html'); await pg.wait_for_timeout(2000)
        await pg.evaluate("openMenu(); selectLP('sun'); launch()"); await pg.wait_for_function("!menuOpen() && !pathInFlight && path.count > 0", timeout=90000)
        await pg.evaluate("setView('pilot')"); await pg.wait_for_function("skyGlow.maps.length && skyGlow.maps[0].tau && dustHiBlend()", timeout=90000)
        r = await pg.evaluate("""(() => { const S = sstInit(), P = POP_DATA.pops, out = {}, q = new Float64Array(6), dmap = skyGlow.maps[skyGlow.maps.length - 1];
          SAT_DATA.forEach((o, k) => { if (o.kind !== 'oc') return; bodyAtRotNow(k, q); const dx = q[0] - ship.x, dy = q[1] - ship.y, dz = q[2] - ship.z, d = Math.hypot(dx, dy, dz);
            // the light of the stars as drawn: each bin's whole stars, the fractions carried down to fainter bins (as the pilot's view and
            // the map take them), and the members that are catalogue stars
            let acc = 0, Ld = 0; for (let b = S.bmin[k]; b < SST_NB; b++) { acc += S.nb[k * SST_NB + b]; const n = Math.floor(acc); acc -= n; Ld += n * 10 ** (-0.4 * (SST_MV0 + b - 4.83)); }
            let Lm = 0; for (const j of ocMembers().list.get(k) || []) { const s = starObjs()[j]; if (s && isFinite(s.MV)) Lm += 10 ** (-0.4 * (s.MV - 4.83)); }
            const MVd = 4.83 - 2.5 * Math.log10(Ld + Lm);
            out[o.name] = { MVdrawn: MVd, Lmem: Lm, Ldrawn: Ld, m: o.m, LperM: P[S.pop[k]].LV, MV: 4.83 - 2.5 * Math.log10(S.LV[k]), dpc: d / PC, AVgame: 1.086 * dustTauTo(dx, dy, dz, d, dmap),
              Vgame: MVd + 5 * Math.log10(d / PC / 10) + 1.086 * dustTauTo(dx, dy, dz, d, dmap) }; });
          return out; })()""")
        json.dump(r, open(sys.argv[1] if len(sys.argv) > 1 else '/tmp/oc_light_game.json', 'w'), indent=0); await b.close()
        for k, v in r.items(): print('%-14s m %6d  MVmean %6.2f  MVdrawn %6.2f  d %6.0f  AV %5.2f  V %5.2f' % (k, v['m'], v['MV'], v['MVdrawn'], v['dpc'], v['AVgame'], v['Vgame']))
asyncio.run(main())
