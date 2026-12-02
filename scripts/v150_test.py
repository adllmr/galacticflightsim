"""v150: the projected orbit (the whole point buffer after a burn to 7 r_s round Sgr A*; revealed smoothly, computed 30% ahead; a
stale request dropped for a newer one), the map's stars on their own tracks at high warp, the orbit analysis window (four panels, Y,
its close button; the Sun's and NGC 104's frequencies and actions), the steady (L_z, E) view and its arrow near Sgr A*, the settings
window, markers hidden behind a star's disc (and one behind a black hole drawn at its main image), M<sub>sun</sub> as a subscript,
and the keys without Esc (L / Ctrl+F toggle Find, R the coordinates, M the menu and back, Backspace back from a list, K's tooltip)."""
import asyncio, sys, math
from playwright.async_api import async_playwright
ORB = """((rp) => { const Ra = 0.2e-3 / KPC, rs = MW_RS, M = MW.Mbh;
  const h2 = 2 * (M / Ra - M / rp + phiMW(0, -rp, a, 0, false) - phiMW(0, -Ra, a, 0, false)) / ((Ra - rs) / Ra ** 3 - (rp - rs) / rp ** 3); return Math.sqrt(h2) * (Ra - rs) / (Ra * Ra); })"""
FRAMES = "new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r)))"
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=['--use-gl=swiftshader']); pg = await b.new_page(viewport={'width': 1440, 'height': 900}); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        res = []
        def check(name, ok, info=''): res.append(bool(ok)); print(('PASS ' if ok else 'FAIL ') + name, info, flush=True)
        await pg.goto('http://localhost:8765/index.html'); await pg.wait_for_timeout(1500)
        # --- keys: Backspace back from a launch list; no Esc
        await pg.click('[data-cat=gc]'); await pg.wait_for_timeout(300)
        await pg.click('.lp.item'); await pg.wait_for_timeout(300)
        await pg.keyboard.press('Escape'); await pg.wait_for_timeout(150)
        r1 = await pg.evaluate("!!startSub")
        await pg.keyboard.press('Backspace'); await pg.wait_for_timeout(150)
        r2 = await pg.evaluate("[!!startSub, menuOpen()]")
        check('launch menu: Esc does nothing; Backspace goes back from a list (the menu stays)', r1 and not r2[0] and r2[1], [r1, r2])
        await pg.evaluate("selectLP('sun')"); await pg.click('#launchBtn')
        await pg.wait_for_function("!menuOpen() && !pathInFlight && !pathDirty && path.count > 0", timeout=60000)
        await pg.keyboard.press('m'); await pg.wait_for_timeout(200); a1 = await pg.evaluate("menuOpen()")
        await pg.keyboard.press('Escape'); await pg.wait_for_timeout(150); a2 = await pg.evaluate("menuOpen()")
        await pg.keyboard.press('m'); await pg.wait_for_timeout(300); a3 = await pg.evaluate("menuOpen()")
        check('M opens the menu in flight; Esc leaves it open; M again resumes the flight', a1 and a2 and not a3, [a1, a2, a3])
        await pg.keyboard.press('l'); await pg.wait_for_timeout(200); f1 = await pg.evaluate("[findOpen(), document.activeElement === findInput]")
        await pg.keyboard.press('Escape'); await pg.wait_for_timeout(100); f2 = await pg.evaluate("findOpen()")
        await pg.keyboard.press('Control+f'); await pg.wait_for_timeout(150); f3 = await pg.evaluate("findOpen()")
        await pg.keyboard.press('Control+f'); await pg.wait_for_timeout(150); f4 = await pg.evaluate("findOpen()")
        await pg.evaluate("document.activeElement.blur()"); await pg.keyboard.press('l'); await pg.wait_for_timeout(150); f5 = await pg.evaluate("findOpen()")
        check('Find: L opens (search focused), Esc leaves it, Ctrl+F closes and opens it, L closes it', f1[0] and f1[1] and f2 and not f3 and f4 and not f5, [f1, f2, f3, f4, f5])
        c0 = await pg.evaluate("coordSys"); await pg.keyboard.press('r'); await pg.wait_for_timeout(100); c1 = await pg.evaluate("coordSys")
        await pg.keyboard.press('r'); await pg.keyboard.press('r'); await pg.wait_for_timeout(100); c2 = await pg.evaluate("coordSys")
        check('R steps the coordinates round (cylindrical, spherical, Cartesian)', c0 != c1 and c2 == c0, [c0, c1, c2])
        r = await pg.evaluate("$('nodeBtn').title")
        check("the Manoeuvre button's tooltip: K", '(K)' in r, r)
        # --- the settings window: in the middle, closed by its button
        await pg.click('#settingsBtn'); await pg.wait_for_timeout(300)
        r = await pg.evaluate("(() => { const q = $('settingsSheet').getBoundingClientRect(); return [q.left + q.width / 2 - innerWidth / 2, q.top + q.height / 2 - innerHeight / 2, q.width, q.height]; })()")
        await pg.keyboard.press('Escape'); await pg.wait_for_timeout(100); s1 = await pg.evaluate("$('settingsSheet').classList.contains('open')")
        await pg.click('#closeSettings'); await pg.wait_for_timeout(200); s2 = await pg.evaluate("$('settingsSheet').classList.contains('open')")
        check('settings: a window in the middle; Esc leaves it; its close button closes it', abs(r[0]) < 2 and abs(r[1]) < 40 and r[2] < 900 and s1 and not s2, [r, s1, s2])
        # --- the orbit analysis window (Y), its data
        await pg.keyboard.press('y')
        await pg.wait_for_function("AN.open && AN.ship && AN.objs.has(SAT_CFG.sun) && AN.objs.has(SAT_DATA.findIndex(o => o.name === 'NGC 104')) && AN.act.has(SAT_CFG.sun) && AN.act.has(SAT_DATA.findIndex(o => o.name === 'NGC 104'))", timeout=90000)   # (v151: the actions in AN.act)
        await pg.wait_for_timeout(300)
        r = await pg.evaluate("""(() => { const k = SAT_DATA.findIndex(o => o.name === 'NGC 104'), S = AN.objs.get(SAT_CFG.sun), G = AN.objs.get(k), f = (o) => [o.OR, o.Ophi, o.Oz].map(v => v * KMS_KPC), j = (o) => AN.act.get(o.k).map(v => v * AN_KPCKMS);
          return { sunF: f(S), sunJ: j(S), gcF: f(G), gcJ: j(G), panels: Object.keys(AN.rects), sec: AN.ship.sec ? AN.ship.sec.length : 0 }; })()""")
        sF, sJ, gF, gJ = r['sunF'], r['sunJ'], r['gcF'], r['gcJ']
        check('the Sun: Omega_R 30-42, Omega_phi 22-29, Omega_z 55-75 km/s/kpc; J_R 2-12, J_z 0.1-1.5 kpc km/s', 30 < sF[0] < 42 and 22 < sF[1] < 29 and 55 < sF[2] < 75 and 2 < sJ[0] < 12 and 0.1 < sJ[1] < 1.5, r)
        check('NGC 104: J_R 15-35, J_z 150-280, L_z 1,100-1,300 kpc km/s; Omega_R 42-58, Omega_phi 33-45 km/s/kpc', 15 < gJ[0] < 35 and 150 < gJ[1] < 280 and 1100 < gJ[2] < 1300 and 42 < gF[0] < 58 and 33 < gF[1] < 45, r)
        check('four panels; the surface of section has crossings', len(r['panels']) >= 4 and r['sec'] > 20, [r['panels'], r['sec']])
        await pg.keyboard.press('Escape'); await pg.wait_for_timeout(100); y1 = await pg.evaluate("AN.open")
        await pg.keyboard.press('y'); await pg.wait_for_timeout(150); y2 = await pg.evaluate("AN.open")
        await pg.keyboard.press('y'); await pg.wait_for_timeout(150); await pg.click('#closeAn'); await pg.wait_for_timeout(150); y3 = await pg.evaluate("AN.open")
        check('Esc leaves it open; Y closes it; its close button too', y1 and not y2 and not y3, [y1, y2, y3])
        # --- the steady (L_z, E) view; the map's stars on their tracks at 10 Myr/s; the projected orbit revealed smoothly
        await pg.evaluate("setView('map')")
        v0 = await pg.evaluate("ELZ.auto && [ELZ.auto.l0, ELZ.auto.l1, ELZ.auto.e0, ELZ.auto.e1]")
        await pg.evaluate("setWarp(WARP_LEVELS.indexOf(1e7 * YR))")
        samp = await pg.evaluate("""(async () => { const out = [], t = new Float64Array(6); const t0 = performance.now();
          while (performance.now() - t0 < 6000) { await new Promise(r => setTimeout(r, 120)); starPosRot(SAT_CFG.sun, flightTime, t);
            const n = pathN(), last = path.count ? path.t[(path.head + n - 1) % path.n] : NaN;
            out.push([flightTime * MYR, Math.hypot(t[0], t[1]) * KPC, isFinite(path.showW) ? (last - path.elapsed) / path.showW : 1, path.count]); }
          return out; })()""")
        await pg.evaluate("setWarp(WARP_LEVELS.indexOf(1))")
        v1 = await pg.evaluate("ELZ.auto && [ELZ.auto.l0, ELZ.auto.l1, ELZ.auto.e0, ELZ.auto.e1]")
        check('E-L_z: the view steady while the clusters move on (the ship\'s orbit unchanged)', v0 and v1 and all(abs(x - y) < 1e-6 * max(1, abs(x)) for x, y in zip(v0, v1)), [v0, v1])
        R = [s[1] for s in samp]; jumps = max(abs(R[i + 1] - R[i]) for i in range(len(R) - 1))
        check('the Sun on the map at 10 Myr/s: on its orbit (R 7-10 kpc), no runaway and snap back (steps under 0.35 kpc)', samp[-1][0] - samp[0][0] > 20 and min(R) > 7 and max(R) < 10 and jumps < 0.35, [round(min(R), 2), round(max(R), 2), round(jumps, 3), round(samp[-1][0] - samp[0][0])])
        ahead = [s[2] for s in samp[5:]]
        check('the projected orbit revealed smoothly: always at least 80% of its length ahead (computed 30% further)', min(ahead) > 0.8, [round(min(ahead), 3), round(max(ahead), 3)])
        # --- markers hidden behind a star's disc: NGC 6397 behind the Sun, seen from 1 AU
        OCC = """(async (off) => { const C = SAT_CFG, k = SAT_DATA.findIndex(o => o.name === 'NGC 6397'), t = new Float64Array(6), g = new Float64Array(6);
          starPosRot(C.sun, flightTime, t); satAtRot(satNow, k, flightTime, g);
          let ux = t[0] - g[0], uy = t[1] - g[1], uz = t[2] - g[2]; const n = Math.hypot(ux, uy, uz); ux /= n; uy /= n; uz /= n;
          const au = AU_KPC / KPC, o = off * 6.96e5 / 1.496e8, pn = Math.hypot(ux, uy), px = -uy / pn, py = ux / pn;
          Object.assign(ship, { x: t[0] + (ux + px * o) * au, y: t[1] + (uy + py * o) * au, z: t[2] + uz * au }); setNose([-ux, -uy, -uz]); setWarp(0);
          await """ + FRAMES + """; return [pilotHits.some(h => h.k === k), pilotHits.some(h => h.k === C.sun)]; })"""
        await pg.evaluate("setView('pilot')")
        h0 = await pg.evaluate(OCC + "(0)"); h5 = await pg.evaluate(OCC + "(0.5)"); h2 = await pg.evaluate(OCC + "(2)")
        check('a cluster behind the Sun\'s disc: no marker (not tappable); beside it, its marker', not h0[0] and not h5[0] and h2[0] and h0[1], [h0, h5, h2])
        BH = """(async (D) => { const C = SAT_CFG, kb = C.sun + 1 + starObjs().findIndex(o => o.name === 'Gaia BH1 (black hole)'), k = SAT_DATA.findIndex(o => o.name === 'NGC 6397'), t = new Float64Array(6), g = new Float64Array(6);
          starPosRot(kb, flightTime, t); satAtRot(satNow, k, flightTime, g);
          let ux = t[0] - g[0], uy = t[1] - g[1], uz = t[2] - g[2]; const n = Math.hypot(ux, uy, uz); ux /= n; uy /= n; uz /= n; const rs = 0.5 * C.a[kb];
          Object.assign(ship, { x: t[0] + ux * D * rs, y: t[1] + uy * D * rs, z: t[2] + uz * D * rs }); setNose([-ux, -uy, -uz]); setWarp(0);
          await """ + FRAMES + """; const h = pilotHits.find(h => h.k === k), L = bhLens(pilotFocal());
          return [!!h && Math.hypot(h.x - W / 2, h.y - H / 2), Math.sqrt(2 / D) * pilotFocal(), L && L.D]; })"""
        r = await pg.evaluate(BH + "(1000)")
        check('a cluster right behind Gaia BH1 (1,000 r_s away): marked at its main image, on the Einstein ring, not hidden', r[0] is not False and abs(r[0] / r[1] - 1) < 0.1, r)
        # --- the Sun's symbol as a subscript
        await pg.evaluate("openFind(); findSelect(findDB().find(e => e.kind === 'body' && e.k === SAT_DATA.findIndex(o => o.name === 'NGC 104')))"); await pg.wait_for_timeout(300)
        r = await pg.evaluate("[findFact.innerHTML.includes('M<sub>☉</sub>'), /M☉/.test(findFact.innerHTML)]")
        check('M_sun written with the Sun\'s symbol as a subscript', r[0] and not r[1], r)
        await pg.click('#closeFind')
        # --- the planner near Sgr A*: a burn at apocentre down to a 7 r_s pericentre: the whole orbit (pericentre and apocentre)
        await pg.evaluate("openMenu(); selectLP('sgraEcc'); launch()"); await pg.wait_for_timeout(800)
        dv = await pg.evaluate(f"""(() => {{ const f = {ORB}, Ra = 0.2e-3 / KPC, v = f(30 * MW_RS); Object.assign(ship, {{ x: 0, y: -Ra, z: 0, vx: v + Omega * -Ra, vy: 0, vz: 0 }}); pathDirty = true; return (f(7 * MW_RS) - v) * KMS; }})()""")
        await pg.wait_for_function("!pathInFlight && !pathDirty", timeout=60000)
        await pg.click('#nodeBtn'); await pg.wait_for_timeout(200)
        await pg.select_option('#nodeUnit', 'days'); await pg.fill('#nodeTime', '10'); await pg.fill('#nodeV0', f'{dv:.4f}'); await pg.evaluate("document.activeElement.blur()")
        t0 = await pg.evaluate("performance.now()"); await pg.wait_for_timeout(100)
        await pg.wait_for_function("!pathInFlight && !pathDirty && path.node && path.node.id === node.id", timeout=120000, polling=50)
        lat = await pg.evaluate(f"performance.now() - {t0}")
        r = await pg.evaluate("""(() => { const rs = []; for (let i = 0; i < path.count; i++) { const j = (path.head + i) % path.n; rs.push(Math.hypot(path.x[j], path.y[j], path.z[j]) / MW_RS); }
          let im = 0; for (let i = 0; i < rs.length; i++) if (rs[i] < rs[im]) im = i; let ia = im; for (let i = im; i < rs.length; i++) if (rs[i] > rs[ia]) ia = i;
          return [path.stop, path.count, rs[im], im, rs[ia], ia, $('readout').textContent.includes('peri'), path.n]; })()""")
        check('a burn to a 7 r_s pericentre: the projected orbit goes on past the pericentre (6-8.5 r_s) out to the apocentre again', r[0] != 'capture' and 6 < r[2] < 8.5 and r[5] > r[3] and r[4] > 1e5, [r, round(dv, 3)])
        check('answered within 15 s', lat < 15000, round(lat))
        # rapid changes: the stale requests dropped, the last answered about one calculation after it
        for i in range(6):
            await pg.fill('#nodeV0', f'{dv - 0.05 * (i + 1):.4f}'); await pg.evaluate("document.activeElement.blur()"); await pg.wait_for_timeout(200)
        t0 = await pg.evaluate("performance.now()")
        await pg.wait_for_function("!pathInFlight && !pathDirty && path.node && path.node.id === node.id", timeout=120000, polling=50)
        lat2 = await pg.evaluate(f"[performance.now() - {t0}, pathMs]")
        check('six quick changes: the last answered within two calculations\' time (+1.5 s)', lat2[0] < 2 * lat2[1] + 1500, [round(x) for x in lat2])
        # the (L_z, E) view near Sgr A*: not zoomed out to the hole's depth; the ship below it marked by an arrow
        r = await pg.evaluate("(() => { const sh = elzShip(), V = ELZ.auto, g = ELZ.objs.filter(o => o.gc).reduce((m, o) => Math.min(m, o.E), Infinity); return [sh.E, V.e0, V.e1, g]; })()")
        check('E-L_z near Sgr A*: the view floored near the deepest cluster, the ship below it (an arrow)', r[0] < r[1] and r[1] > r[3] - 0.5 * (r[2] - r[3]), r)
        check('no page errors', not errs, errs[:3])
        await b.close(); print(f'{sum(res)}/{len(res)} passed'); sys.exit(0 if all(res) else 1)
asyncio.run(main())
