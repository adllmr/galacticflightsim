"""v159: open clusters' bright stars from Gaia DR3 cone counts; cluster stars only within the tidal radius; the map's cluster names
decluttered; the journey planner (a flyby of Sgr A* at 1 AU worked out, Cancel, time limits, a failed route replaced by the next
best, failed cells marked); targeting with the markers off; Find reset on launch and its clear button; the manoeuvre planner's
buttons; accepting a journey opens the manoeuvre planner; the present and planned orbits (cyan and green) kept during a burn;
SAS to the target between a journey's burns; the E-L_z panel's generalised-Newtonian terms; roll at full speed when zoomed.
Run with the names of parts to run only those: oc, tidal, labels, sgra, retry, cancel, ui, click, elz, roll, burn, leave.
(v159.1) leave: from Earth's orbit, a flyby of M4 flown: on leaving the Sun's sphere the map is centred on the ship, not left zoomed in on empty space."""
import asyncio, sys, time
from playwright.async_api import async_playwright
LAUNCHED = "!menuOpen() && !pathInFlight && path.count > 0"
ONLY = sys.argv[1:]
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=['--use-gl=swiftshader', '--enable-unsafe-swiftshader']); pg = await b.new_page(viewport={'width': 1440, 'height': 900}); errs = []
        await pg.add_init_script('Object.defineProperty(navigator, "hardwareConcurrency", { get: () => 4 })')
        pg.on('pageerror', lambda e: errs.append(str(e)))
        res = []
        def check(name, ok, info=''): res.append(bool(ok)); print(('PASS ' if ok else 'FAIL ') + name, info, flush=True)
        want = lambda s: not ONLY or s in ONLY
        async def launch():
            await pg.evaluate("openMenu(); selectLP('sun'); launch()"); await pg.wait_for_function(LAUNCHED, timeout=90000)
        await pg.goto('http://localhost:8765/index.html'); await pg.wait_for_timeout(2500)
        await launch()
        if want('oc'):
            # the stars brighter than V = 13 drawn against Gaia's cone counts (the vLF sums), and the masses back to Hunt & Reffert's
            r = await pg.evaluate("""(() => { const S = sstInit(), NB = SST_NB, out = {};
              for (const n of ['NGC 869', 'NGC 884', 'NGC 457', 'NGC 4755', 'NGC 6231', 'NGC 2264', 'Westerlund 2']) { const k = SAT_DATA.findIndex(o => o.name === n), o = SAT_DATA[k];
                let c = 0; if (o.vLF) for (let b = 0; b < NB; b++) { const lo = SST_MV0 + b - 0.5 + o.vDM; for (let s = 0; s < 20; s++) { const V = lo + (s + 0.5) / 20; if (V < (o.vHi || 13)) c += S.nb[k * NB + b] / 20; } }
                out[n] = { m: o.m, lsc: o.lsc || 1, drawn: +c.toFixed(1), gaia: o.vLF ? +o.vLF.reduce((a, b) => a + b, 0).toFixed(1) : null, vHi: o.vHi || null }; }
              return out; })()""")
            print('clusters', r)
            ok = all(abs(v['drawn'] - v['gaia']) < 0.08 * v['gaia'] + 3 for n, v in r.items() if v['gaia'] is not None)
            check('Gaia cone counts drawn (stars brighter than vHi within 8% + 3)', ok, {n: (v['drawn'], v['gaia']) for n, v in r.items()})
            check('no light scaling left; the Double Cluster keeps Currie et al.\'s masses; NGC 457, NGC 4755 back to Hunt & Reffert\'s',
                  all(v['lsc'] == 1 for v in r.values()) and r['NGC 869']['m'] == 11838 and r['NGC 457']['m'] == 5475 and r['NGC 4755']['m'] == 3926, r)
            check('Westerlund 2 (Gaia sees none brighter than 13) left as it was', r['Westerlund 2']['gaia'] is None)
            check('the Double Cluster: 120-210 stars brighter than V = 13 each (v158: ~1,100)', 120 < r['NGC 869']['drawn'] < 210 and 80 < r['NGC 884']['drawn'] < 160, r)
        if want('tidal'):
            r = await pg.evaluate("""(() => { sstInit(); const o = {}; for (const n of ['Melotte 22', 'NGC 2168', 'NGC 104', 'Melotte 25']) { const k = SAT_DATA.findIndex(x => x.name === n), rJ = clRJ(k);
              o[n] = [+(rJ * KPC * 1000).toFixed(1), +(rJ / SST.aS[k]).toFixed(2)]; } return o; })()""")
            print('r_J [pc, scale radii]', r)
            check('Jacobi radii: the Pleiades 12-16 pc, M35 18-28 pc, the Hyades 8-12 pc', 12 < r['Melotte 22'][0] < 16 and 18 < r['NGC 2168'][0] < 28 and 8 < r['Melotte 25'][0] < 12, r)
            # the map's stars and the pool's draws all within r_J; the telescope's cells' shares sum to 1
            r = await pg.evaluate("""(() => { const k = SAT_DATA.findIndex(x => x.name === 'Melotte 22'), rJ = clRJ(k); OC_MAP.delete(k); ocMapStars(k, -1e5, -1e5, 10);
              const L = OC_MAP.get(k), n = L.MC.length / 2; let mx = 0; for (let i = 0; i < n; i++) mx = Math.max(mx, Math.hypot(L.O.p[3 * i], L.O.p[3 * i + 1], L.O.p[3 * i + 2]));
              let mp = 0; for (let i = 0; i < 4000; i++) { sstProfilePos(k, sstTmp); mp = Math.max(mp, Math.hypot(...sstTmp)); }
              const a = SST.aS[k], P = 0.37 * rJ; let sum = 0; for (let i = -3; i < 3; i++) for (let j = -3; j < 3; j++) sum += plumRectT(i * P, (i + 1) * P, j * P, (j + 1) * P, a, rJ);
              return { map: +(mx / rJ).toFixed(3), pool: +(mp / rJ).toFixed(3), cells: +sum.toFixed(4), ball: +plumInBallT(0, 2 * rJ, a, rJ).toFixed(4) }; })()""")
            check('the Pleiades\' map stars and pool draws within r_J; the telescope\'s cells hold all of it', r['map'] <= 1 and r['pool'] <= 1 and abs(r['cells'] - 1) < 2e-3 and r['ball'] == 1, r)
        if want('labels'):
            await pg.evaluate("setView('map'); setTarget(-1); userZoom = 15; findCentre([ship.x, ship.y, ship.z])"); await pg.wait_for_timeout(1200)
            r = await pg.evaluate("""(() => { const C = satNow.cfg; let shown = 0; const orig = ctx.fillText, names = new Set(SAT_DATA.filter(o => o.kind === 'oc').map(o => satDisp(o))), got = [];
              ctx.fillText = function (t, x, y) { if (names.has(t)) got.push([t, x, y, this.measureText(t).width]); return orig.apply(this, arguments); };
              try { drawSatellites(); } finally { delete ctx.fillText; }
              let over = 0; for (let i = 0; i < got.length; i++) for (let j = 0; j < i; j++) { const A = got[i], B = got[j]; if (A[1] < B[1] + B[3] && B[1] < A[1] + A[3] && Math.abs(A[2] - B[2]) < 14) over++; }
              return { n: got.length, over, names: got.map(g => g[0]).slice(0, 12) }; })()""")
            check('near the Sun: the open clusters\' names placed with none overlapping (v159.1: no cap; v159 at most 12)', r['n'] > 12 and r['over'] == 0, r)
        if want('sgra'):
            await pg.evaluate("setTarget(sgraBody()); jOpen(true)"); await pg.wait_for_timeout(200)
            await pg.click('[data-jg="flyby"]'); await pg.wait_for_timeout(100)
            await pg.evaluate("jEl.off.value = '1'; jEl.offU.value = 'AU'; jEl.off.dispatchEvent(new Event('change'))")
            await pg.click('#jPlan'); t0 = time.time()
            # (v164: the routes named in under 60 s; the cheapest is then refined, up to ~40 s more, while it can already be accepted)
            await pg.wait_for_function("J.pruned", timeout=120000); dt = time.time() - t0
            await pg.wait_for_function("!J.busy", timeout=120000)
            r = await pg.evaluate("""(() => { const out = []; for (const R of J.routes) { if (!R.ok) { out.push([R.name, false]); continue; }
              const s = { ...R.sgraE }, Q = new Float64Array(6); let best = Infinity; const keep = SATE; SATE = satNow;
              try { for (let n = 0; n < 3e6 && s.t < R.sgraT + 0.2 * (R.sgraT - R.sgraE.t); n++) { canonStep(s, null); jInert(s, Q); best = Math.min(best, Math.hypot(Q[0], Q[1], Q[2])); if (s.lost) break; } } finally { SATE = keep; }
              out.push([R.name, true, +(R.sgraQ * 1000 * KPC * 206265).toFixed(3), +(best * 1000 * KPC * 206265).toFixed(3)]); } return out; })()""")
            print('Sgr A* at 1 AU [route, ok, planned AU, flown AU]:', r, '%.0f s' % dt)
            check('a flyby of Sgr A* at 1 AU: planned in under 60 s, all three routes', dt < 60 and len(r) == 3 and all(x[1] for x in r), r)
            check('flown through the pass in the game\'s own steps: within 2% of 1 AU', all(x[1] and abs(x[3] - 1) < 0.02 for x in r), r)
            await pg.evaluate("jEl.off.value = '0.15'; jEl.off.dispatchEvent(new Event('change'))"); await pg.click('#jPlan'); await pg.wait_for_timeout(300)
            r = await pg.evaluate("[J.busy, $('nodeToast').textContent]")
            check('a pass within 2.2 r_s refused with a reason', not r[0] and 'Too close' in r[1], r)
        if want('retry'):
            await pg.evaluate("setTarget(SAT_CFG.sun + 1 + starObjs().findIndex(o => o.name === 'Rigel')); jOpen(true)"); await pg.wait_for_timeout(200)
            await pg.click('[data-jg="orbit"]'); await pg.wait_for_timeout(100)
            await pg.evaluate("""(() => { const orig = jMsg; let n = 0; window.__jMsg = orig; window.__ch = null; window.jMsg = function (w, m) { const R = m.type === 'jfine' ? J.routes[m.cand] : null; if (R && R.kind === 'Cheapest' && n < 2) { n++; m = { ...m, ok: false }; } const out = orig(w, m); if (R && R.kind === 'Cheapest' && R.fine && R.ok) window.__ch = R; return out; }; })()""")
            await pg.click('#jPlan'); await pg.wait_for_function("!J.busy", timeout=120000)
            # (v164: the route retried for Cheapest may then lose the name to one of the extra cells worked out, and be dropped: its own record kept)
            r = await pg.evaluate("[J.routes.map(r => [r.name, r.kind, r.ok, r.tries]), [...J.tries], __ch ? [__ch.name, __ch.kind, __ch.ok, __ch.tries] : null]")
            await pg.evaluate("(() => { window.jMsg = window.__jMsg; })()")
            ch = [r[2]] if r[2] and any(x[0].startswith('Cheapest') and x[2] for x in r[0]) else []
            check('Cheapest failed twice: the next cells worked out in turn (3 tries), and it is a route', ch and ch[0][2] and ch[0][3] == 3 and sum(1 for k, v in r[1] if v == 'fail') == 2, r)
            await pg.screenshot(path='/tmp/v159_pork.png', clip={'x': 240, 'y': 0, 'width': 340, 'height': 620})
        if want('cancel'):
            await pg.evaluate("setTarget(sgraBody()); jOpen(true)"); await pg.wait_for_timeout(200)
            await pg.click('[data-jg="rdv"]'); await pg.click('#jPlan'); await pg.wait_for_timeout(500)
            r1 = await pg.evaluate("[J.busy, jEl.plan.textContent, jEl.plan.disabled]")
            await pg.click('#jPlan'); await pg.wait_for_timeout(300)
            r2 = await pg.evaluate("[J.busy, jEl.plan.textContent, JP.w.length]")
            check('while planning the button is Cancel; it stops the planning (threads ended)', r1 == [True, 'Cancel', False] and r2[0] is False and r2[2] == 0 and r2[1] != 'Cancel', [r1, r2])
            # a job over its time: counted as failed, the panel finishes
            await pg.evaluate("J_JOB_S.jrow = 0.05"); await pg.click('#jPlan')
            await pg.wait_for_function("!J.busy", timeout=30000)
            r = await pg.evaluate("[J.busy, J.done, J.total, J.routes.length, jEl.sum.textContent.slice(0, 60)]"); await pg.evaluate("J_JOB_S.jrow = 90")
            check('rows over their time limit: failed, the planner finishes (no route)', r[0] is False and r[3] == 0, r)
            await pg.evaluate("setTarget(-1); jUI()"); await pg.click('#jPlan'); await pg.wait_for_timeout(200)
            r = await pg.evaluate("[jEl.plan.disabled, $('nodeToast').textContent]")
            check('Plan with no target: not disabled, says why', r[0] is False and 'target' in r[1], r)
        if want('ui'):
            await pg.evaluate("openFind(); findInput.value = 'M35'; findInput.dispatchEvent(new Event('input')); FIND.cat = 'oc'; findRender()")
            r1 = await pg.evaluate("[findInput.value, $('findClear').hidden]"); await pg.click('#findClear'); r2 = await pg.evaluate("[findInput.value, $('findClear').hidden]")
            await pg.evaluate("findInput.value = 'x'; findInput.dispatchEvent(new Event('input')); FIND.cat = 'gc'; closeFind()"); await launch(); r3 = await pg.evaluate("[findInput.value, FIND.cat]")
            check('Find: the x clears the search; a new launch: "All", the search cleared', r1 == ['M35', False] and r2 == ['', True] and r3 == ['', 'all'], [r1, r2, r3])
            await pg.evaluate("nodeOpen(true)"); await pg.wait_for_timeout(200)
            r = await pg.evaluate("['nodeWarp', 'nodePoint', 'nodeClearBtn', 'nodeExec'].map(id => { const q = $(id).getBoundingClientRect(); return [Math.round(q.top), Math.round(q.width), Math.round(q.height)]; })")
            pw = await pg.evaluate("Math.round($('nodeExec').parentElement.getBoundingClientRect().width)")
            check('manoeuvre planner: Warp, Point, Reset on one row; Execute below, full width, no taller', r[0][0] == r[1][0] == r[2][0] and r[3][0] > r[0][0] and r[3][1] >= pw - 2 and r[3][2] <= r[0][2] + 1, [r, pw])
            await pg.evaluate("nodeOpen(false)")
            await pg.evaluate("setTarget(SAT_DATA.findIndex(o => o.name === 'Melotte 22')); jOpen(true)"); await pg.wait_for_timeout(200)
            await pg.click('[data-jg="rdv"]'); await pg.click('#jPlan'); await pg.wait_for_function("!J.busy && J.routes.some(r => r.ok)", timeout=120000)
            await pg.click('#jAccept'); await pg.wait_for_timeout(300)
            r = await pg.evaluate("(() => { const a = nodeEl.panel.getBoundingClientRect(), b = jEl.panel.getBoundingClientRect(); return [nodeEl.panel.hidden, nodeAll().length, a.right <= b.left + 2 || a.left >= b.right - 2 || a.bottom <= b.top + 2 || a.top >= b.bottom - 2]; })()")
            check('Accept opens the manoeuvre planner, beside the journey planner', r[0] is False and r[1] >= 1 and r[2], r)
            await pg.evaluate("nodeClearAll(); J.active = null; nodeOpen(false); jOpen(false); dirtyPath()")
        if want('click'):
            await pg.evaluate("setView('map'); $('ocMarkCheckbox').checked = false; $('ocMarkCheckbox').dispatchEvent(new Event('change'))")
            await pg.evaluate("(() => { const q = new Float64Array(6); bodyAtRotNow(SAT_DATA.findIndex(o => o.name === 'NGC 2168'), q); findCentre(q); userZoom = 200; setTarget(-1); })()"); await pg.wait_for_timeout(800)
            r = await pg.evaluate("(() => { const k = SAT_DATA.findIndex(o => o.name === 'NGC 2168'), h = mapHits.find(h => h.k === k); if (!h) return 'no hit'; frameTap(h.x, h.y); return [!!h.hid, targetBody === k]; })()")
            check('the map: an open cluster with the markers off targeted by a click', r == [True, True], r)
            await pg.evaluate("setTarget(-1); setView('pilot'); pilotZoom = 1"); await pg.wait_for_timeout(300)
            await pg.evaluate("""(() => { const k = SAT_DATA.findIndex(o => o.name === 'NGC 2168'), q = new Float64Array(6); satAtRot(satNow, k, flightTime, q);
              const F = [q[0] - ship.x, q[1] - ship.y, q[2] - ship.z], n = Math.hypot(...F); for (let i = 0; i < 3; i++) F[i] /= n; let U = [0, 0, 1]; const d = F[2]; U = U.map((u, i) => u - d * F[i]); const nn = Math.hypot(...U); U = U.map(u => u / nn);
              const r = [U[1] * F[2] - U[2] * F[1], U[2] * F[0] - U[0] * F[2], U[0] * F[1] - U[1] * F[0]]; setSas('off'); Object.assign(ship, { fx: F[0], fy: F[1], fz: F[2], ux: U[0], uy: U[1], uz: U[2], rx: r[0], ry: r[1], rz: r[2], wy: 0, wp: 0, wr: 0 }); })()""")
            await pg.wait_for_timeout(600)
            r = await pg.evaluate("(() => { const k = SAT_DATA.findIndex(o => o.name === 'NGC 2168'), h = pilotHits.find(h => h.k === k); if (!h) return 'no hit'; frameTap(h.x, h.y); return [!!h.hid, targetBody === k]; })()")
            check('the pilot\'s view: the same, by a click', r == [True, True], r)
            await pg.evaluate("$('ocMarkCheckbox').checked = true; $('ocMarkCheckbox').dispatchEvent(new Event('change')); setTarget(-1); setView('map')")
        if want('elz'):
            r = await pg.evaluate("""(() => { const rs = MW_RS, M = MW.Mbh, R0 = 2000 * rs, q = 2.9 * rs, E = 1e-4 * M / R0, L = Math.sqrt(2 * (E + M / q) * q * q * q / (q - rs)), f = R0 / (R0 - rs), vt = L / (f * R0);
              const vr = -Math.sqrt(Math.max(0, (2 * (E + M / R0) - f * vt * vt) / (f * f))), st = trajState(), s = jFromInert(st, [R0, 0, 0, vr, vt, 0], st.t), Qi = new Float64Array(6); s.patchK = -1;
              const keep = SATE; SATE = satNow; let rmin = Infinity, e0 = Infinity, e1 = -Infinity, l0 = Infinity, l1 = -Infinity, p0 = Infinity, p1 = -Infinity;
              try { for (let n = 0; n < 400000; n++) { canonStep(s, null); jInert(s, Qi); const r = Math.hypot(Qi[0], Qi[1], Qi[2]), e = elzOf(Qi[0], Qi[1], Qi[2], Qi[3], Qi[4], Qi[5]);
                rmin = Math.min(rmin, r); e0 = Math.min(e0, e[1]); e1 = Math.max(e1, e[1]); l0 = Math.min(l0, e[0]); l1 = Math.max(l1, e[0]);
                const pl = (0.5 * (Qi[3] ** 2 + Qi[4] ** 2 + Qi[5] ** 2) + axPhi(Qi[0], Qi[1], Qi[2])) * ELZ_E; p0 = Math.min(p0, pl); p1 = Math.max(p1, pl); if (r > 1.01 * R0 && n > 100) break; } } finally { SATE = keep; }
              return { rmin: +(rmin / rs).toFixed(2), dE: (e1 - e0) / (M / q * ELZ_E), dL: (l1 - l0) / l1, dEplain: (p1 - p0) / (M / q * ELZ_E) }; })()""")
            check('E-L_z: a pass at 2.9 r_s keeps the GN energy to 1e-4 of GM/q and L_z to 1e-4 (plain v^2/2 dipped by ~0.3)', abs(r['rmin'] - 2.9) < 0.05 and r['dE'] < 1e-4 and r['dL'] < 1e-4 and r['dEplain'] > 0.1, r)
        if want('roll'):
            r = await pg.evaluate("""(() => { setView('pilot'); pilotZoom = 100; setSas('off'); keyIn.rollR = true; keyIn.down = true;
              tick(); keyIn.rollR = false; keyIn.down = false; const r = [rotTorque[1] / ROT_ACC, rotTorque[2] / ROT_ACC]; ship.wp = ship.wr = ship.wy = 0; pilotZoom = 1; return r; })()""")
            check('zoomed in 100x: pitch slowed (100^-0.7), roll at full speed', abs(r[1] - 1) < 1e-9 and abs(r[0] + 100 ** -0.7) < 1e-6 or abs(r[0] - 100 ** -0.7) < 1e-6 and abs(r[1] - 1) < 1e-9, r)
        if want('burn'):
            await pg.evaluate("setView('map'); nodeOpen(true)"); await pg.wait_for_timeout(200)
            await pg.select_option('#nodeUnit', 'days'); await pg.fill('#nodeTime', '1')
            for i, v in enumerate([200, 0, 0]): await pg.fill(f'#nodeV{i}', str(v))
            await pg.evaluate("document.activeElement.blur()")
            await pg.wait_for_function("!pathInFlight && !pathDirty && path.count > 0 && path.node && node && path.node.id === node.id", timeout=120000)
            await pg.click('#nodeExec')
            seen = []
            for _ in range(160):
                await pg.wait_for_timeout(100)
                st = await pg.evaluate("node ? [node.exec, !!node.armed, pathNodeK(), !!(path.old && path.old.x.length), sasMode, node.armed ? +(Math.hypot(...node.remI) / Math.hypot(...node.remI0)).toFixed(3) : 1] : null")
                if st is None: break
                if st[1]: seen.append(st)
            r = await pg.evaluate("[node, sasMode]")
            ok = len(seen) > 3 and all(s[2] >= 0 and s[3] for s in seen[1:] if s[5] > 0.02)      # (the last ~2%: the engine closing, the rest ~0)
            check('during the burn: the planned orbit (with the rest of the burn) and the present one (path.old) both kept, frame after frame', ok, [len(seen)] + [x for x in seen[1:] if x[5] > 0.02 and not (x[2] >= 0 and x[3])][:6] + seen[-2:])
            await pg.evaluate("nodeClearAll(); nodeOpen(false)")
            # SAS to the target between a journey's burns, and kept as the pilot chose otherwise
            r = await pg.evaluate("""(() => { setTarget(SAT_DATA.findIndex(o => o.name === 'Melotte 22')); nodeQ = [];
              node = { t: flightTime + 1, basis: 'orb', dv: [1, 0, 0], body: -1, id: ++nodeSeq, armed: false, jr: true }; nodeQ.push({ t: flightTime + 2, basis: 'orb', dv: [1, 0, 0], body: -1, id: ++nodeSeq, jArr: true });
              setSas('node'); nodeClear(); const a = sasMode, au = sasAuto; keyIn.right = true; tick(); keyIn.right = false; const b = sasMode; nodeClearAll(); return [a, au, b]; })()""")
            # (v167.87, the user: Kill rotation between a journey's burns, not the target)
            check('after a journey\'s burn: SAS on Kill rotation (automatic); turning by hand keeps the pilot\'s attitude', r == ['kill', True, 'kill'], r)
        if want('leave'):
            await pg.evaluate("openMenu(); selectLP('sunorb'); launch()"); await pg.wait_for_function(LAUNCHED, timeout=90000)
            await pg.evaluate("setTarget(SAT_DATA.findIndex(o => o.name === 'NGC 6121')); jOpen(true)"); await pg.wait_for_timeout(200)
            await pg.click('[data-jg="flyby"]'); await pg.click('#jPlan'); await pg.wait_for_function("!J.busy && J.routes.some(r => r.ok)", timeout=120000)
            await pg.evaluate("J.sel = J.routes.findIndex(r => r.name.startsWith('Fastest') && r.ok); if (J.sel < 0) J.sel = J.routes.findIndex(r => r.ok); jUI()")
            await pg.click('#jAccept'); await pg.wait_for_timeout(300); await pg.evaluate("jOpen(false); nodeOpen(false); setView('pilot')")
            f0 = await pg.evaluate("frameBody")
            # (v167.66: frames change only on crossing a sphere (v167.65): the Sun's is left during the cruise, then the frame is Sgr A*'s)
            await pg.evaluate("$('nodeExec').click()"); await pg.wait_for_function(f"frameBody !== {f0}", timeout=420000, polling=100); await pg.evaluate("setWarp(WARP_ONE)")
            await pg.evaluate("setView('map')"); await pg.wait_for_timeout(500)
            r = await pg.evaluate("(() => { const p = toScreen(ship.x, ship.y, theta); return [frameBody, Math.round(p[0]), Math.round(p[1]), Math.round(scale / KPC)]; })()")
            check('the Sun\'s sphere left (pilot\'s view), the map opened: the ship on the screen, ~1 kpc across half of it', f0 >= 0 and r[0] < 0 and 0 < r[1] < 1440 and 0 < r[2] < 900 and 200 < r[3] < 1000, [f0, r])
        check('no page errors', not errs, errs[:3])
        print('%d of %d checks passed' % (sum(res), len(res)))
        await b.close()
asyncio.run(main())
