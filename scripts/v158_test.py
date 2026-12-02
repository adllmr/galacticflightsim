"""v158: the streams setting a checkbox again; the journey planner's routes named by their real costs (and the orbit's arrival burn
estimated from energy); young clusters' brightness (populations scaled to measured integrated V); the glow drawn with WebGL.
Run with the names of parts to run only those: streams, planner, oc, glow, tuc, scope, orbits."""
import asyncio, sys, json
from playwright.async_api import async_playwright
LAUNCHED = "!menuOpen() && !pathInFlight && path.count > 0"
ONLY = sys.argv[1:]
OC_AIM = """((name) => { const k = SAT_DATA.findIndex(o => o.name === name), q = new Float64Array(6); satAtRot(satNow, k, flightTime, q);
  const F = [q[0] - ship.x, q[1] - ship.y, q[2] - ship.z], n = Math.hypot(...F); for (let i = 0; i < 3; i++) F[i] /= n; let U = [0, 0, 1]; const d = F[2]; U = U.map((u, i) => u - d * F[i]); const nn = Math.hypot(...U); U = U.map(u => u / nn);
  const r = [U[1] * F[2] - U[2] * F[1], U[2] * F[0] - U[0] * F[2], U[0] * F[1] - U[1] * F[0]]; setSas('off'); ship.fx = F[0]; ship.fy = F[1]; ship.fz = F[2]; ship.ux = U[0]; ship.uy = U[1]; ship.uz = U[2]; ship.rx = r[0]; ship.ry = r[1]; ship.rz = r[2]; return k; })"""
TUC_LOOK = """((l, b) => { const st = sunState(); const R = Math.hypot(st.x, st.y), sx = st.x / R, sy = st.y / R, tx = -sy, ty = sx;
  const L = l * Math.PI / 180, B = b * Math.PI / 180, g = [Math.cos(B) * Math.cos(L), Math.cos(B) * Math.sin(L), Math.sin(B)], F = [-g[0] * sx + g[1] * tx, -g[0] * sy + g[1] * ty, g[2]];
  let U = [0, 0, 1]; const d = F[2]; U = U.map((u, i) => u - d * F[i]); const n = Math.hypot(...U); U = U.map(u => u / n);
  const r = [U[1] * F[2] - U[2] * F[1], U[2] * F[0] - U[0] * F[2], U[0] * F[1] - U[1] * F[0]];
  if (typeof setSas === 'function') setSas('off'); ship.fx = F[0]; ship.fy = F[1]; ship.fz = F[2]; ship.ux = U[0]; ship.uy = U[1]; ship.uz = U[2]; ship.rx = r[0]; ship.ry = r[1]; ship.rz = r[2]; })"""
TUC_SHAPE = """((zoom) => { pilotZoom = zoom; const S = ship, f = pilotFocal(), fov = Math.min(PILOT_FOV / pilotZoom, 2.6), sb = GLOW_W * (PILOT_FOV / fov) ** 2;
  glowReset(); glow.buf.fill(0); sstGlow(f, W / 2, H / 2, S.fx, S.fy, S.fz, S.rx, S.ry, S.rz, S.ux, S.uy, S.uz, sb);
  const { w, h, buf, tmp } = glow; blurRows(buf, tmp, w, h, true); blurCols(tmp, buf, w, h, true);
  let best = 0, bi = 0; for (let i = 0; i < buf.length; i += 3) if (buf[i] > best) { best = buf[i]; bi = i / 3; }
  const cx = bi % w, cy = Math.floor(bi / w), at = (x, y) => { const i = Math.floor(x), j = Math.floor(y), fx = x - i, fy = y - j, v = (a, b) => buf[3 * (b * w + a)] || 0;
    return (1 - fx) * (1 - fy) * v(i, j) + fx * (1 - fy) * v(i + 1, j) + (1 - fx) * fy * v(i, j + 1) + fx * fy * v(i + 1, j + 1); };
  const out = []; for (const r of [1, 1.5, 2, 3, 4]) { const ax = (at(cx + r, cy) + at(cx - r, cy) + at(cx, cy + r) + at(cx, cy - r)) / 4, q = r / Math.SQRT2;
    const dg = (at(cx + q, cy + q) + at(cx - q, cy + q) + at(cx + q, cy - q) + at(cx - q, cy - q)) / 4; out.push([r, +(ax / best).toFixed(3), +(dg / best).toFixed(3)]); }
  const k = SAT_DATA.findIndex(o => o.name === 'NGC 104'), o = SAT_DATA[k]; return { zoom, pix: +((W / glow.w) / f * 206265 / 60).toFixed(2), a_arcmin: +(sstInit().aS[k] / Math.hypot(...(() => { const q = new Float64Array(6); bodyAtRotNow(k, q); return [q[0]-ship.x, q[1]-ship.y, q[2]-ship.z]; })()) * 206265 / 60).toFixed(2), out }; })"""
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=['--use-gl=swiftshader', '--enable-unsafe-swiftshader']); pg = await b.new_page(viewport={'width': 1440, 'height': 900}); errs = []
        await pg.add_init_script('Object.defineProperty(navigator, "hardwareConcurrency", { get: () => 4 })')
        pg.on('pageerror', lambda e: errs.append(str(e)))
        res = []
        def check(name, ok, info=''): res.append(bool(ok)); print(('PASS ' if ok else 'FAIL ') + name, info, flush=True)
        want = lambda s: not ONLY or s in ONLY
        await pg.goto('http://localhost:8765/index.html'); await pg.wait_for_timeout(2500)
        await pg.evaluate("try { localStorage.removeItem('gfs-glglow') } catch (_) {}")
        if want('streams'):
          r = await pg.evaluate("[!!$('stModeSel'), $('stMarkCheckbox').type, $('stMarkCheckbox').hidden, $('stMarkCheckbox').checked, stMode]")
          check('Stellar streams: a checkbox (no drop-down), on by default', r == [False, 'checkbox', False, True, 'stars'], r)
          await pg.evaluate("(() => { const c = $('stMarkCheckbox'); c.checked = false; c.dispatchEvent(new Event('change')); })()")
          r = await pg.evaluate("[stMode, streamsShown()]")
          await pg.evaluate("(() => { const c = $('stMarkCheckbox'); c.checked = true; c.dispatchEvent(new Event('change')); })()")
          r2 = await pg.evaluate("stMode")
          check('unticked: the streams off; ticked: on', r[0] == 'off' and r[1] is False and r2 == 'stars', [r, r2])
        if want('planner'):
          await pg.evaluate("openMenu(); selectLP('sun'); launch()"); await pg.wait_for_function(LAUNCHED, timeout=90000); await pg.evaluate("setView('map')")
          await pg.evaluate("openFind(); findSelect({ kind: 'sgra', name: 'Sgr A*' })"); await pg.wait_for_timeout(300)
          await pg.evaluate("setTarget(sgraBody()); closeFind()"); await pg.wait_for_timeout(200)
          await pg.evaluate("jOpen(true)"); await pg.wait_for_timeout(200)
          await pg.click('[data-jg="orbit"]'); await pg.wait_for_timeout(200)
          await pg.click('#jPlan')
          await pg.wait_for_function("!J.busy && J.routes.length && J.routes.every(r => r.fine)", timeout=240000)
          r = await pg.evaluate("J.routes.map(r => [r.name, r.ok, Math.round(r.cost), Math.round(r.dv1k || 0), Math.round(r.dv2k || 0), Math.round(jTot(r)), +(tToYr(r.tA - flightTime) / 1e6).toFixed(2)])")
          print('routes [name, ok, estimate, burn1, arrival, total, Myr]:', r)
          ok = [x for x in r if x[1]]
          ch = [x for x in ok if x[0].startswith('Cheapest')]; fa = [x for x in ok if x[0] == 'Fastest' or x[0] == 'Cheapest and fastest']
          check('named by their real totals: Cheapest the least total of those worked out', ch and ch[0][5] == min(x[5] for x in ok), r)
          check('Fastest the soonest arrival', fa and fa[0][6] == min(x[6] for x in ok), r)
          check('failed routes shown as "No route" (disabled)', all(x[0] == 'No route' for x in r if not x[1]), r)
          check('the estimates within 25% of the real totals (the arrival burn from energy)', all(abs(x[2] - x[5]) < 0.25 * x[5] for x in ok), [(x[2], x[5]) for x in ok])
          # a constructed case: the estimates' order wrong (the user's report): renamed by the real totals
          r = await pg.evaluate("""(() => { const sv = [J.routes, J.sel]; J.routes = [
              { name: 'Fastest', fine: true, ok: true, dv1k: 2700, dv2k: 2683, tA: 1 }, { name: 'Balanced', fine: true, ok: false, tA: 2 },
              { name: 'Cheapest', fine: true, ok: true, dv1k: 300, dv2k: 469, tA: 3 }, { name: 'X', fine: true, ok: true, dv1k: 100, dv2k: 500, tA: 2.5 }];
            J.sel = 2; const chosen = J.routes[2]; jRename(); const out = [J.routes.map(r => [r.name, Math.round(jTot(r))]), J.routes[J.sel] === chosen]; [J.routes, J.sel] = sv; return out; })()""")
          check('renamed when the estimates misled: Cheapest the 600 one, the 769 one Balanced, the failure No route, the selection kept', r[0] == [['Fastest', 5383], ['Balanced', 769], ['Cheapest', 600], ['No route', 0]] and r[1], r)
          r = await pg.evaluate("[Math.round(jArrEst(0, 300)), Math.round(jArrEst(400, 300))]")
          check('jArrEst: from rest (sqrt2 - 1) v_c; v_rel 400, v_c 300 -> 283', r == [124, 283], r)
        if want('oc'):
          # the light drawn (whole stars per bin, the fractions carried down, with the catalogue members); and the stars brighter than
          # V = 8 ... 13 as seen from the Sun (the game's distance and Hunt & Reffert's A_V)
          r = await pg.evaluate("""(() => { const S = sstInit(), out = {};
            SAT_DATA.forEach((o, k) => { if (o.kind !== 'oc') return;
              let acc = 0, Ld = 0, n5 = 0; const q = new Float64Array(6); bodyAtRotNow(k, q); const d = Math.hypot(q[0] - ship.x, q[1] - ship.y, q[2] - ship.z) / PC;
              const DM = o.vDM != null ? o.vDM : 5 * Math.log10(d / 10), mags = [];
              for (let b = S.bmin[k]; b < SST_NB; b++) { acc += S.nb[k * SST_NB + b]; const n = Math.floor(acc); acc -= n; Ld += n * 10 ** (-0.4 * (SST_MV0 + b - 4.83)); if (SST_MV0 + b <= -5) n5 += n;
                for (let i = 0; i < n; i++) mags.push(SST_MV0 + b + DM + (i + 0.5) / n - 0.5); }
              let Lm = 0; for (const j of ocMembers().list.get(k) || []) { const s = starObjs()[j]; if (s && isFinite(s.MV)) { Lm += 10 ** (-0.4 * (s.MV - 4.83)); mags.push(s.MV + DM); } }
              out[o.name] = [4.83 - 2.5 * Math.log10(Ld + Lm), d, o.Vint == null ? null : o.Vint, o.lsc || 1, o.m, o.mHR || null, n5, [8, 9, 10, 11, 12, 13].map(m => mags.filter(x => x < m).length), !!o.vLF]; });
            return out; })()""")
          import math
          AV = {'NGC 869': 1.577, 'NGC 884': 1.579, 'NGC 4755': 1.090, 'NGC 457': 1.454}
          off = {n: round(r[n][0] - (r[n][2] - 5 * math.log10(r[n][1] / 10) - AV[n]), 2) for n in AV}
          # (v159: the distant ones' bright stars from Gaia DR3 cone counts instead of v158's scaling to K09: v159_test)
          check('the distant ones (the Double Cluster, the Jewel Box, NGC 457): no light scaling, Gaia\'s cone counts (v159)', all(r[n][3] == 1 and r[n][8] for n in AV), {n: [r[n][3], r[n][8], off[n]] for n in AV})
          check('the Double Cluster: Currie et al. 2010\'s mass (20,000 Msun in all), was 2,402 + 1,656', round(r['NGC 869'][4] + r['NGC 884'][4], -2) == 20000, [r['NGC 869'][4:6], r['NGC 884'][4:6]])
          check('the Double Cluster: a dozen or more stars of M_V -5 and brighter (V ~ 8.4 there; was ~1 each)', r['NGC 869'][6] + r['NGC 884'][6] >= 12, [r['NGC 869'][6], r['NGC 884'][6]])
          # (v158.2) Gaia's members set the stars drawn within 1.6 kpc: their numbers brighter than V = 11 and 13 within 15% (+3)
          LF = json.load(open(__import__('os').path.join(__import__('os').path.dirname(__file__), '..', 'data', 'oc_gaia_lf_hr23.json')))['lf']
          cmp = {}
          for n in ['Melotte 22', 'NGC 2168', 'NGC 1960', 'NGC 2099', 'NGC 1912', 'NGC 1039', 'NGC 2287', 'NGC 2422', 'NGC 2516', 'NGC 6475', 'NGC 6405', 'NGC 3532', 'NGC 2632']:
              g = [sum(LF[n][:2 * m]) for m in (11, 13)]; cmp[n] = [r[n][7][3], g[0], r[n][7][5], g[1]]
          print('stars brighter than V = 11 and 13 [game, Gaia, game, Gaia]:', cmp)
          check('v158.2: open clusters within 1.6 kpc drawn with Gaia\'s numbers of members (V < 13 within 15% + 3, V < 11 within 30% + 5: the population\'s bins are 1 mag wide; v158: M34 39 to V = 13 against 139, M35 154 against 273)', all(abs(v[0] - v[1]) <= 0.3 * v[1] + 5 and abs(v[2] - v[3]) <= 0.15 * v[3] + 3 for v in cmp.values()), cmp)
          n_lf = sum(1 for v in r.values() if v[8])
          check('37 clusters from Gaia\'s members (v159: and 23 from Gaia\'s cone counts); their masses unchanged (Pleiades 985 Msun)', n_lf == 60 and r['Melotte 22'][4] == 985 and r['Melotte 22'][3] == 1, [n_lf, r['Melotte 22'][3:5]])
        if want('glow'):
          await pg.evaluate("openMenu(); selectLP('sun'); launch()"); await pg.wait_for_function(LAUNCHED, timeout=90000)
          await pg.evaluate("setView('pilot')")
          await pg.wait_for_function("skyGlow.maps.length && skyBlend() && dustHiBlend() && dustHiBlend().al > 0.9", timeout=120000)
          r = await pg.evaluate("[glgInit(), GLG.soft, $('glGlowCheckbox').checked, !$('glGlowCheckbox').disabled, GLG.renderer]")
          check('WebGL2 available headless; SwiftShader recognised as a software renderer, so off by default there (on with a graphics card)', r[:4] == [True, True, False, True], r)
          await pg.evaluate("(() => { const c = $('glGlowCheckbox'); c.checked = true; c.dispatchEvent(new Event('change')); })()")
          await pg.wait_for_timeout(1500)
          r = await pg.evaluate("GLG.usedDrawn")
          check('the pilot\'s view draws the glow with WebGL', r is True, r)
          # the two glows pixel by pixel, in several directions (towards the centre, Cygnus, the anticentre, the pole, Orion's dust)
          CMP = """((l, b) => { %s; look(l, b);
            const S = ship, f = pilotFocal(), fov = Math.min(PILOT_FOV / pilotZoom, 2.6), sb = GLOW_W * (PILOT_FOV / fov) ** 2;
            skyBlend(); glowReset(); glowFromMap(f, S.fx, S.fy, S.fz, S.rx, S.ry, S.rz, S.ux, S.uy, S.uz, sb); sstGlow(f, W / 2, H / 2, S.fx, S.fy, S.fz, S.rx, S.ry, S.rz, S.ux, S.uy, S.uz, sb); glowCompute();
            const C = glow.img.data, w = glow.w, h = glow.h;
            glowReset(); sstGlow(f, W / 2, H / 2, S.fx, S.fy, S.fz, S.rx, S.ry, S.rz, S.ux, S.uy, S.uz, sb); glgAddUpload();
            const t0 = performance.now(); glgRender(f, S.fx, S.fy, S.fz, S.rx, S.ry, S.rz, S.ux, S.uy, S.uz, sb);
            const gl = GLG.gl, cw = GLG.cv.width, ch = GLG.cv.height, px = new Uint8Array(cw * ch * 4); gl.readPixels(0, 0, cw, ch, gl.RGBA, gl.UNSIGNED_BYTE, px); const tg = performance.now() - t0;
            const d = [], bright = []; let sumC = 0, sumG = 0;
            for (let j = 1; j < h - 1; j++) for (let i = 1; i < w - 1; i++) {
              // the GL pixels within this glow pixel, unpremultiplied, averaged (rows from the bottom)
              const x0 = Math.floor(i * cw / w), x1 = Math.floor((i + 1) * cw / w), y0 = Math.floor(j * ch / h), y1 = Math.floor((j + 1) * ch / h); let g = 0, n = 0;
              for (let y = y0; y < y1; y++) for (let x = x0; x < x1; x++) { const o = 4 * ((ch - 1 - y) * cw + x), a = px[o + 3]; g += a ? Math.max(px[o], px[o + 1], px[o + 2]) * 255 / a : 0; n++; }
              g /= Math.max(1, n); const o = 4 * (j * w + i), c = Math.max(C[o], C[o + 1], C[o + 2]); d.push(Math.abs(g - c)); sumC += c; sumG += g; }
            d.sort((a, b) => a - b); const q = (p) => +d[Math.floor(p * (d.length - 1))].toFixed(1);
            return { med: q(0.5), p95: q(0.95), p99: q(0.99), meanC: +(sumC / d.length).toFixed(1), meanG: +(sumG / d.length).toFixed(1), ms: +tg.toFixed(1) }; })"""
          LOOKJS = """const look = (l, b) => { const st = sunState(); const Rr = Math.hypot(st.x, st.y), sx = st.x / Rr, sy = st.y / Rr, tx = -sy, ty = sx;
            const L = l * Math.PI / 180, B = b * Math.PI / 180, g = [Math.cos(B) * Math.cos(L), Math.cos(B) * Math.sin(L), Math.sin(B)], F = [-g[0] * sx + g[1] * tx, -g[0] * sy + g[1] * ty, g[2]];
            let U = [0, 0, 1]; const dd = F[2]; U = U.map((u, i) => u - dd * F[i]); const nn = Math.hypot(...U); U = U.map(u => u / nn);
            const r = [U[1] * F[2] - U[2] * F[1], U[2] * F[0] - U[0] * F[2], U[0] * F[1] - U[1] * F[0]];
            if (typeof setSas === 'function') setSas('off'); ship.fx = F[0]; ship.fy = F[1]; ship.fz = F[2]; ship.ux = U[0]; ship.uy = U[1]; ship.uz = U[2]; ship.rx = r[0]; ship.ry = r[1]; ship.rz = r[2]; }"""
          out = {}
          await pg.evaluate("GLD.want = false")      # (v160: the live dust compared in v160_test; here v158's maps on both)
          for name, l, bl in [('centre', 0, 0), ('Cygnus', 80, 0), ('anticentre', 180, 0), ('pole', 0, 89), ('Orion', 210, -19), ('Ophiuchus', 355, 17)]:
              out[name] = await pg.evaluate((CMP % LOOKJS) + '(%g, %g)' % (l, bl))
          print('glow CPU vs WebGL (tone 0-255, max channel):', out)
          check('the WebGL glow matches the CPU one: median difference under 3 (v166: 3.5 towards the pole, ~20% fainter now, the glow by population: 3.0 there, 2.5 before), 95% under 12 (of 255), the mean within 4', all(v['med'] < (3.5 if k == 'pole' else 3) and v['p95'] < 12 and abs(v['meanC'] - v['meanG']) < 4 for k, v in out.items()), out)
          # (v158.1) a new map sent in slices over several frames, through one reused buffer; the clusters' light updated in place
          r = await pg.evaluate("""(async () => { const arr = new Float32Array(864 * 432).map((_, i) => i % 97); GLG.frame++; GLG.budget = GLG_SLICE; const e = glgTex(arr, 864, 432); const seq = [e.done];
            for (let k = 0; k < 8; k++) { GLG.frame++; GLG.budget = GLG_SLICE; glgTex(arr, 864, 432); seq.push(e.done); }
            const scr = GLG.scr.length, t0 = GLG.add && GLG.add.t; glowAtt = null; await new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r)));
            const same = !GLG.add || !t0 || GLG.add.t === t0; GLG.tex.delete(arr); GLG.gl.deleteTexture(e.t); return [seq, e.ready, GLG.scr.length === scr, same]; })()""")
          check('v158.1: a new 864 x 432 map sent ~75 rows a frame (ready after 6 frames), through one reused buffer; the clusters\' light texture updated in place', r[0][:6] == [75, 150, 225, 300, 375, 432] and r[1] and r[2] and r[3], r)
          # switched off: the CPU code again; and the lens near Sgr A* stays on the CPU
          await pg.evaluate("(() => { const c = $('glGlowCheckbox'); c.checked = false; c.dispatchEvent(new Event('change')); })()"); await pg.wait_for_timeout(800)
          r = await pg.evaluate("[GLG.usedDrawn, GLG.want]")
          await pg.evaluate("(() => { const c = $('glGlowCheckbox'); c.checked = true; c.dispatchEvent(new Event('change')); })()"); await pg.wait_for_timeout(800)
          r2 = await pg.evaluate("GLG.usedDrawn")
          check('the setting off: the CPU glow; on again: WebGL', r == [False, False] and r2 is True, [r, r2])
          # a lost context: back to the CPU glow, no errors
          await pg.evaluate("window._lc = GLG.gl.getExtension('WEBGL_lose_context'); _lc.loseContext()"); await pg.wait_for_timeout(800)
          r = await pg.evaluate("[GLG.ok, GLG.usedDrawn, glow.w]")
          check('a lost WebGL context: the CPU glow (256 columns) takes over', r[0] is False and r[1] is False and r[2] == 256, r)
          await pg.evaluate("_lc.restoreContext()"); await pg.wait_for_timeout(1200)
          r = await pg.evaluate("[GLG.ok, GLG.usedDrawn]")
          check('restored: WebGL again', r == [True, True], r)
          # frame times while turning (headless, software GL: only a rough guide; the user to check in Safari)
          FT = """(async (gl) => { GLG.want = gl; glowAtt = null; const ts = [], gs = []; setSas && setSas('off');
            for (let i = 0; i < 40; i++) { const a = 0.004, c = Math.cos(a), s = Math.sin(a), S = ship; const fx = c * S.fx + s * S.rx, fy = c * S.fy + s * S.ry, fz = c * S.fz + s * S.rz; S.rx = c * S.rx - s * S.fx; S.ry = c * S.ry - s * S.fy; S.rz = c * S.rz - s * S.fz; S.fx = fx; S.fy = fy; S.fz = fz;
              const t0 = performance.now(); await new Promise(r => requestAnimationFrame(r)); ts.push(performance.now() - t0); gs.push(PERF.glowMs || 0); }
            ts.sort((a, b) => a - b); gs.sort((a, b) => a - b); GLG.want = true; return [+ts[20].toFixed(1), +gs[20].toFixed(1)]; })"""
          await pg.evaluate("PERF.on = true")
          cpu = await pg.evaluate(FT + '(false)'); glr = await pg.evaluate(FT + '(true)')
          print('turning, median frame interval (ms), software GL: CPU', cpu[0], 'WebGL', glr[0])
          # (SwiftShader draws on the CPU, so it says nothing about a graphics card: only that both run)
          check('turning: frames drawn both ways (timings for information: software GL headless)', cpu[0] > 0 and glr[0] > 0, [cpu, glr])
        if want('scope'):
          # (v158.4) a cluster's telescope stars where its profile puts them: M35 from the Sun at 15x, half its stars within its scale
          # radius (v157-v158.3: 17 of 216, the rest spread evenly over cells many times its size)
          if ONLY and not any(x in ONLY for x in ('glow', 'tuc')):
            await pg.evaluate("openMenu(); selectLP('sun'); launch()"); await pg.wait_for_function(LAUNCHED, timeout=90000); await pg.evaluate("setView('pilot')")
          k = await pg.evaluate(OC_AIM + "('NGC 2168')"); await pg.evaluate("pilotZoom = 15"); await pg.wait_for_timeout(3000)
          r = await pg.evaluate("""((k) => { const f = pilotFocal(), S = ship, q = new Float64Array(6); satAtRot(satNow, k, flightTime, q); const dx = q[0]-S.x, dy = q[1]-S.y, dz = q[2]-S.z, D = Math.hypot(dx,dy,dz);
            const apx = f * sstInit().aS[k] / D, hx = W/2, hy = H/2; let n = 0, inA = 0, in2 = 0;
            for (const [key, c] of SCOPE.cells) { if (!key.startsWith('o' + k + ':')) continue; const B = c.B;
              for (let i = 0; i < c.n; i++) { const px = dx + c.X[i]*B.e1[0] + c.Y[i]*B.e2[0], py = dy + c.X[i]*B.e1[1] + c.Y[i]*B.e2[1], pz = dz + c.X[i]*B.e1[2] + c.Y[i]*B.e2[2];
                const fwd = px*S.fx+py*S.fy+pz*S.fz, sx = hx + f*(px*S.rx+py*S.ry+pz*S.rz)/fwd, sy = hy - f*(px*S.ux+py*S.uy+pz*S.uz)/fwd, rr = Math.hypot(sx-hx, sy-hy); n++; if (rr < apx) inA++; if (rr < 2 * apx) in2++; } }
            return [n, inA, in2]; })(%d)""" % k)
          await pg.evaluate("pilotZoom = 1")
          check('v158.4: M35 at 15x: its telescope stars by its Plummer profile (within a: 50%, 2a: 80%; v158.3: 8% and 13%)', r[0] > 150 and 0.4 < r[1] / r[0] < 0.6 and 0.7 < r[2] / r[0] < 0.9, r)
        if want('orbits'):
          # (v158.5) the clusters' stars on the map and in the telescope go round their centres: at a warp of 1 Myr/s the Pleiades'
          # map stars move, keep their radii; 47 Tuc's clock is held back to 0.4 rad a frame at a fifth of its scale; M35's telescope
          # stars move too
          if ONLY:
            await pg.evaluate("openMenu(); selectLP('sun'); launch()"); await pg.wait_for_function(LAUNCHED, timeout=90000)
          k = await pg.evaluate("SAT_DATA.findIndex(o => o.name === 'Melotte 22')")
          await pg.evaluate("setView('map'); OC_MAP.delete(%d); (() => { const q = new Float64Array(6); bodyAtRotNow(%d, q); })()" % (k, k))
          await pg.evaluate("ocMapStars(%d, W / 2, H / 2, 10)" % k)
          SNAP = "((k) => { const L = OC_MAP.get(k), tau = clClock(k); const out = []; for (let i = 0; i < Math.min(50, L.MC.length / 2); i++) out.push([...clPos(L.O, i, tau, [0,0,0])]); return [tau, out]; })(%d)" % k
          a = await pg.evaluate(SNAP)
          await pg.evaluate("setWarp(WARP_LEVELS.indexOf(1e6 * YR))"); await pg.wait_for_timeout(3000); await pg.evaluate("setWarp(WARP_ONE)")
          b2 = await pg.evaluate(SNAP)
          import math
          moved = sum(1 for p, q in zip(a[1], b2[1]) if math.dist(p, q) > 0.05 * math.hypot(*p)); kept = max(abs(math.hypot(*p) / math.hypot(*q) - 1) for p, q in zip(a[1], b2[1]))
          check('v158.5: the Pleiades\' map stars move round its centre while warping (most of 50 moved; their radii kept)', moved > 30 and kept < 1e-9 and b2[0] > a[0], [moved, kept, a[0], b2[0]])
          r = await pg.evaluate("""(() => { const k = SAT_DATA.findIndex(o => o.name === 'NGC 104'); CL_CLOCK.delete(k); const t0 = clClock(k), c = CL_CLOCK.get(k); flightTime += 1; const t1 = clClock(k); flightTime -= 1; c.last = flightTime;
              return [+(t1 - t0).toExponential(3), +c.cap.toExponential(3), +(clOmega(k, 0.2 * SST.aS[k]) * (t1 - t0)).toFixed(3)]; })()""")
          check('47 Tuc: a big step of time held to 0.4 rad of its inner orbits', abs(r[2] - 0.4) < 1e-6, r)
          await pg.evaluate("setView('pilot')"); kk = await pg.evaluate(OC_AIM + "('NGC 2168')"); await pg.evaluate("pilotZoom = 15"); await pg.wait_for_timeout(3000)
          # (v167.26: waited for M35's telescope cells as below: made as time allows, they were sometimes not there yet after 3 s ([0, 0]))
          await pg.wait_for_function("SCOPE.cells && [...SCOPE.cells.keys()].some(x => x.startsWith('o%d:'))" % kk, timeout=30000); await pg.wait_for_timeout(1000)
          TS = "((k) => { const out = []; for (const [key, c] of SCOPE.cells) { if (!key.startsWith('o' + k + ':') || !c.O) continue; const tau = clClock(k); for (let i = 0; i < Math.min(c.n, 20); i++) out.push([...clPos(c.O, i, tau, [0,0,0])]); if (out.length > 40) break; } return out; })(%d)" % kk
          a = await pg.evaluate(TS)
          await pg.evaluate("setWarp(WARP_LEVELS.indexOf(1e6 * YR))"); await pg.wait_for_timeout(2000); await pg.evaluate("setWarp(WARP_ONE)")
          # (v159: the ship moves on by more than the cells' 1% of the distance while warping, so they are dropped and made again (the
          # same seeds: the same stars) as time allows: waited for)
          await pg.wait_for_function("SCOPE.cells && [...SCOPE.cells.keys()].some(x => x.startsWith('o%d:'))" % kk, timeout=20000); await pg.wait_for_timeout(1500)
          b2 = await pg.evaluate(TS); await pg.evaluate("pilotZoom = 1")
          moved = sum(1 for p, q in zip(a, b2) if math.dist(p, q) > 0.02 * math.hypot(*p))
          check('M35 in the telescope: its stars move within it while warping', len(a) > 20 and moved > len(a) // 2, [len(a), moved])
        if want('tuc'):
          # (v158.2) 47 Tucanae from the Sun stays round as the view zooms in (v158.1: square past 3.5x, its profile sampled at the glow
          # pixels' centres once it was over half a pixel, then box-blurred): the light at 2 and 3 glow pixels from its centre along the
          # axes and the diagonals
          if ONLY and 'glow' not in ONLY:
            await pg.evaluate("openMenu(); selectLP('sun'); launch()"); await pg.wait_for_function(LAUNCHED, timeout=90000); await pg.evaluate("setView('pilot')")
          await pg.wait_for_function("skyGlow.maps.length && skyGlow.mass", timeout=90000)
          await pg.evaluate(TUC_LOOK + '(305.9, -44.89)')
          out = []
          for z in [1, 3.5, 5, 8]:
              r = await pg.evaluate(TUC_SHAPE + '(' + str(z) + ')'); out.append([z] + [round(x[2] / x[1], 3) for x in r['out'] if x[0] in (2, 3)])
          check('v158.2: 47 Tucanae round at 1x, 3.5x, 5x, 8x (diagonal / axis at 2 and 3 glow pixels within 3% and 15%; v158.1 at 3.5x: 1.28 and 2.1)', all(abs(o[1] - 1) < 0.03 and abs(o[2] - 1) < 0.15 for o in out), out)
        check('no page errors', not errs, errs[:3])
        print(f'{sum(res)}/{len(res)} passed'); await b.close()
asyncio.run(main())
