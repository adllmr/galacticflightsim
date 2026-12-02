"""v167.18: a lost WebGL context made again whole (the live dust's cube kept); a Nebulae category in the launch menu (each nebula from the
Sun's side, the nose at it); the nebulae drawn in the relativistic view (the CPU glow); far nebulae copied at the glow's full resolution
from mipmapped impostors (no flickering square from Earth); the Eagle's painted volume split into its smooth part and a thin layer of
detail (the same from Earth)."""
import asyncio, sys
from playwright.async_api import async_playwright
LAUNCHED = "!menuOpen() && !pathInFlight && path.count > 0"
DSUM = """(() => { if (!GLD.fb || !GLD.t0) return null; const gl = GLG.gl, a = new Float32Array(GLD.w * GLD.h * 4); gl.bindFramebuffer(gl.FRAMEBUFFER, GLD.fb); gl.readBuffer(gl.COLOR_ATTACHMENT0);
  gl.readPixels(0, 0, GLD.w, GLD.h, gl.RGBA, gl.FLOAT, a); gl.bindFramebuffer(gl.FRAMEBUFFER, null); let s = 0; for (const v of a) s += v; return s / a.length; })()"""
AIM_EARTH = """([key, zoom, off]) => { const nb = nebBuild().find(n => n.d.key === key), F = nebFrame(nb, {}), st = earthState();
  const D = Math.hypot(F.c[0] - st.x, F.c[1] - st.y, F.c[2] - st.z), f0 = [F.c[0] - st.x, F.c[1] - st.y, F.c[2] - st.z].map(v => v / D);
  const nd = F.N[0] * f0[0] + F.N[1] * f0[1] + F.N[2] * f0[2], u0 = F.N.map((x, i) => x - nd * f0[i]), un = Math.hypot(...u0), u = u0.map(x => x / un), r = [u[1] * f0[2] - u[2] * f0[1], u[2] * f0[0] - u[0] * f0[2], u[0] * f0[1] - u[1] * f0[0]];
  const f = f0.map((x, i) => Math.cos(off) * x + Math.sin(off) * r[i]), rr = r.map((x, i) => Math.cos(off) * x - Math.sin(off) * f0[i]);
  ship.x = st.x; ship.y = st.y; ship.z = st.z; ship.vx = ship.vy = ship.vz = 0; setSas('off');
  Object.assign(ship, { fx: f[0], fy: f[1], fz: f[2], ux: u[0], uy: u[1], uz: u[2], rx: rr[0], ry: rr[1], rz: rr[2], wy: 0, wp: 0, wr: 0 }); pilotZoom = zoom; }"""
GLOWSUM = """(() => { const I = glowImage(), w = I.w, h = I.h, d = I.data; let best = 0, bx = 0, by = 0;
  for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) { const o = 4 * (y * w + x), v = d[o] * d[o + 3] / 255; if (v > best) { best = v; bx = x; by = y; } }
  let s = 0; for (let y = by - 12; y <= by + 12; y++) for (let x = bx - 12; x <= bx + 12; x++) { if (x < 0 || y < 0 || x >= w || y >= h) continue; const o = 4 * (y * w + x); s += (d[o] + d[o + 1] + d[o + 2]) * d[o + 3] / 255; }
  return [best, s]; })()"""
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=['--use-gl=swiftshader', '--enable-unsafe-swiftshader']); pg = await b.new_page(viewport={'width': 640, 'height': 400})
        errs, glerr = [], []
        pg.on('pageerror', lambda e: errs.append(str(e)[:300]))
        pg.on('console', lambda m: glerr.append(m.text[:160]) if 'INVALID_OPERATION' in m.text or 'not big enough' in m.text else None)
        res = []
        def check(name, ok, info=''): res.append(bool(ok)); print(('PASS ' if ok else 'FAIL ') + name, info, flush=True)
        await pg.goto('http://localhost:8765/index.html'); await pg.wait_for_timeout(1000)
        await pg.evaluate("try { localStorage.setItem('gfs-glglow', '1') } catch (_) {}"); await pg.reload(); await pg.wait_for_timeout(1500)
        await pg.evaluate("openMenu(); selectLP('sun'); launch()"); await pg.wait_for_function(LAUNCHED, timeout=90000); await pg.wait_for_function("dustReady", timeout=60000)
        await pg.evaluate("setView('pilot'); GLD.qFix = 4; NEB.qFix = 4; paused = true; NEB.ipAt = 1e15")
        await pg.wait_for_timeout(4000)
        S0 = await pg.evaluate("JSON.stringify({ x: ship.x, y: ship.y, z: ship.z, fx: ship.fx, fy: ship.fy, fz: ship.fz, rx: ship.rx, ry: ship.ry, rz: ship.rz, ux: ship.ux, uy: ship.uy, uz: ship.uz })")
        d0 = await pg.evaluate(DSUM)
        # 1. the context lost near M16 and restored; then lost and never restored (a new one made)
        await pg.evaluate("""(() => { const nb = nebBuild().find(n => n.d.key === 'eagle'), F = nebFrame(nb, {}), p = [0, 1, 2].map(i => F.c[i] - 6 * PC * F.W[i]);
          ship.x = p[0]; ship.y = p[1]; ship.z = p[2]; shipJumps++; const f = F.W.slice(), u = F.N.slice(), r = [u[1] * f[2] - u[2] * f[1], u[2] * f[0] - u[0] * f[2], u[0] * f[1] - u[1] * f[0]];
          Object.assign(ship, { fx: f[0], fy: f[1], fz: f[2], ux: u[0], uy: u[1], uz: u[2], rx: r[0], ry: r[1], rz: r[2] }); })()""")
        await pg.wait_for_timeout(12000)
        await pg.evaluate("window._lc = GLG.gl.getExtension('WEBGL_lose_context'); _lc.loseContext()"); await pg.wait_for_timeout(1500)
        r = await pg.evaluate("[GLG.lost, NEB.ok, GLD.ok, GLD.cN]")
        check('v167.18: a lost context drops the nebulae\'s and the live dust\'s objects (made again later)', r[0] is True and r[1] is None and r[2] is None and r[3] is None, r)
        await pg.evaluate("_lc.restoreContext()"); await pg.wait_for_timeout(6000)
        r = await pg.evaluate("[GLG.ok, GLD.ok, !!GLD.cN, NEB.ok, NEB.renders || 0]")
        check('v167.18: restored: the glow, the live dust (with the dust map\'s cube) and the nebulae made again', r[0] and r[1] and r[2] and r[3], r)
        await pg.evaluate("window._lc = GLG.gl.getExtension('WEBGL_lose_context'); _lc.loseContext()"); await pg.wait_for_timeout(6000)
        r = await pg.evaluate("[GLG.ok, GLG.fresh || 0, GLD.ok, !!GLD.cN, NEB.ok]")
        check('v167.18: lost and not restored: a new context made within 3 s, all of it made again', r[0] and r[1] >= 1 and r[2] and r[3] and r[4], r)
        await pg.evaluate("openMenu(); selectLP('sun'); launch()"); await pg.wait_for_function(LAUNCHED, timeout=90000)
        await pg.evaluate("setView('pilot'); paused = true; Object.assign(ship, JSON.parse(" + repr(S0) + ")); pilotZoom = 1; shipJumps++"); await pg.wait_for_timeout(8000)
        d1 = await pg.evaluate(DSUM)
        check('v167.18: relaunched near the Sun, the live dust as before the losses (the dust map\'s cube in it), no WebGL errors', d0 and d1 and abs(d1 - d0) < 1e-4 * abs(d0) and not glerr, [d0, d1, glerr[:3]])
        # 2. the launch menu's Nebulae
        await pg.evaluate("openMenu(); startSub = null; buildStartList()")
        r = await pg.evaluate("[...lpList.querySelectorAll('[data-cat]')].map(b => b.dataset.cat)")
        check('v167.18: a Nebulae category in the launch menu (after the open clusters)', r[r.index('oc') + 1] == 'neb' if 'oc' in r else False, r)
        await pg.evaluate("openStartSub('neb')")
        r = await pg.evaluate("[...lpList.querySelectorAll('[data-lp]')].map(b => b.dataset.lp)")
        check('v167.18: its list: the Orion Nebula, the Eagle, the Horsehead', r == ['neb:orion', 'neb:eagle', 'neb:horsehead'], r)
        out = {}
        for key in ['orion', 'eagle', 'horsehead']:
            await pg.evaluate(f"selectLP('neb:{key}')")
            card = await pg.evaluate("[launchBtn.textContent, scCat.textContent, scText.textContent.includes('Nebula')]")
            await pg.evaluate("launch()"); await pg.wait_for_function(LAUNCHED, timeout=90000)
            out[key] = await pg.evaluate("""(() => { const nb = NEB.list.find(n => n.d.key === startLP.slice(4)), F = nebFrame(nb, {}), at = NEB_START_AT[nb.d.key], o = nb.d.src || [0, 0, 0], L = at ? [0, 1, 2].map(i => F.c[i] + PC * ((at[0] - o[0]) * F.E[i] + (at[1] - o[1]) * F.N[i] + (at[2] - o[2]) * F.W[i])) : F.c, d = [L[0] - ship.x, L[1] - ship.y, L[2] - ship.z], D = Math.hypot(...d);
              return [+(D / PC).toFixed(2), +((d[0] * ship.fx + d[1] * ship.fy + d[2] * ship.fz) / D).toFixed(5), +(-(d[0] * F.W[0] + d[1] * F.W[1] + d[2] * F.W[2]) / D).toFixed(5), FR.k === nb.kb, targetBody === nb.kb, sasMode, NEB_START_PC[nb.d.key], Math.hypot(F.c[0] - ship.x, F.c[1] - ship.y, F.c[2] - ship.z) / PC > nb.Rb]; })()""") + card
            await pg.evaluate("openMenu()")
        ok = all(abs(v[0] - v[6]) < 0.01 and v[1] > 0.99 and v[2] > 0.99999 and v[3] and v[4] and v[5] == 'centre' and v[7] and v[8] == 'Launch' and v[9] == 'Nebula' and v[10] for v in out.values())
        check('v167.18: each nebula\'s start: on the line from the Sun, its distance (outside its sphere), the nose at it, (v167.19) the nebula the frame and target, the SAS on Centre (v167.20), the card its factfile', ok, out)
        r = await pg.evaluate("(() => { FIND.db = null; return findDB().filter(e => e.cat === 'neb').map(e => [e.name, e.k, !!findWhere(e)]); })()")
        check('v167.18: Find: the three nebulae (targeting their clusters or star)', len(r) == 3 and all(x[2] for x in r), r)
        await pg.evaluate("closeMenu()")
        # 3. the relativistic view: the Eagle from its start, at rest (WebGL glow) and at ~1,500 km/s towards it (CPU glow with the nebulae)
        await pg.evaluate("openMenu(); selectLP('neb:eagle'); launch()"); await pg.wait_for_function(LAUNCHED, timeout=90000)
        await pg.evaluate("setView('pilot'); paused = true; pilotZoom = 1")
        await pg.wait_for_function("!skyGlow.stale", timeout=400000, polling=500); await pg.wait_for_timeout(10000)
        g0 = await pg.evaluate("[GLG.usedDrawn, REL.on]") + await pg.evaluate(GLOWSUM)
        await pg.evaluate("(() => { const v = 1500 / KMS; ship.vx += v * ship.fx; ship.vy += v * ship.fy; ship.vz += v * ship.fz; shipJumps++; relUpdate(); glowAtt = null; })()")
        await pg.wait_for_timeout(12000)
        g1 = await pg.evaluate("[GLG.usedDrawn, REL.on, NEB.nDrawn || 0]") + await pg.evaluate(GLOWSUM)
        check('v167.18: above ~900 km/s the nebula still drawn, about as bright (v167.24: by the WebGL glow, aberrated)', g0[0] and not g0[1] and g1[0] and g1[1] and g1[2] >= 1 and 0.6 < g1[4] / g0[3] < 1.6, [g0, g1])
        # 4. M42 from Earth at 1x, the view turned by fractions of a pixel: no flicker
        await pg.evaluate("openMenu(); selectLP('sunorb'); launch()"); await pg.wait_for_function(LAUNCHED, timeout=90000)
        await pg.evaluate("setView('pilot'); paused = true"); await pg.evaluate(AIM_EARTH, ['orion', 1, 0])
        await pg.wait_for_function("!skyGlow.stale", timeout=400000, polling=500); await pg.wait_for_timeout(6000)
        f = await pg.evaluate("pilotFocal()"); sm = []
        for i in range(8):
            await pg.evaluate(AIM_EARTH, ['orion', 1, i * 0.23 / f]); await pg.wait_for_timeout(1200); sm.append((await pg.evaluate(GLOWSUM))[1])
        w = await pg.evaluate("[NEB.w, Math.round(W)]")
        check('v167.18: M42 from Earth at 1x turned by quarter pixels: steady (its summed glow within 15%), drawn at the glow\'s full resolution', (max(sm) - min(sm)) / (sum(sm) / len(sm)) < 0.15 and w[0] == min(1024, w[1]), [sm, w])
        # 5. the Eagle's painted volume: the split (smooth part through the volume, detail in a layer) the same from Earth
        r = await pg.evaluate("(() => { const m = NEB.list.find(n => n.d.key === 'eagle').map; return [!!m.lo, +m.loShare.toFixed(3), m.lo.every(v => isFinite(v) && v >= 0)]; })()")
        check('v167.18: the Eagle\'s map split: a smooth part (lower envelope, ~20-80% of its light), finite', r[0] and 0.2 < r[1] < 0.8 and r[2], r)
        await pg.evaluate(AIM_EARTH, ['eagle', 40, 0]); await pg.wait_for_function("!skyGlow.stale", timeout=400000, polling=500); await pg.wait_for_timeout(4000)
        SUMN = """(() => { NEB.key = ''; draw(performance.now()); const O = nebOutPixels(); let s = [0, 0, 0], n = 0; for (let i = 0; i < O.a.length; i += 4) { for (let k = 0; k < 3; k++) s[k] += O.a[i + k]; n++; } return s.map(v => v / n); })()"""
        # (v167.26: both read the same way: the impostors made afresh and left still for 2 s (v167.20: a far nebula's impostor is finer once
        # still for 0.3 s), so neither reading is from a coarser moving impostor; the first had been read after 4 s, the second at once)
        RD = lambda on: f"NEB_VLO.on = {on}; NEB.key = ''; NEB.list.forEach(n => {{ n.imp = {{}}; }})"
        await pg.evaluate(RD('true')); await pg.wait_for_timeout(2000); a = await pg.evaluate(SUMN)
        await pg.evaluate(RD('false')); await pg.wait_for_timeout(2000); b0 = await pg.evaluate(SUMN); await pg.evaluate(RD('true'))
        dv = max(abs(a[k] - b0[k]) / max(b0[k], 1e-12) for k in range(3))
        check('v167.18: from Earth the split Eagle the same as before (its light within 5%)', dv < 0.05, [a, b0, round(dv, 4)])
        check('no page errors', not errs, errs[:3])
        await b.close()
        print(f'{sum(res)}/{len(res)} passed'); sys.exit(0 if all(res) else 1)
asyncio.run(main())
