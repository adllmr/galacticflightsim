"""v167: the nebulae (the Eagle, the Orion Nebula, the Horsehead): ray-marched volumes drawn into the glow; M42's and M16's light
painted from survey images, the Pillars, the Spire and the Horsehead in 3D. Checks their build, a render from Earth of each (light
there, no NaN, M42's middle not orange), the stars' dimming through the Veil and the factfiles' Nebula sections."""
import asyncio, sys, math
from playwright.async_api import async_playwright
LAUNCHED = "!menuOpen() && !pathInFlight && path.count > 0"
AIM = """([neb, at, zoom]) => {
  const nb = nebBuild().find(n => n.d.key === neb), F = nebFrame(nb, {}), P = (v) => [0, 1, 2].map(i => F.c[i] + PC * (v[0] * F.E[i] + v[1] * F.N[i] + v[2] * F.W[i]));
  const st = earthState(), s = [st.x, st.y, st.z], t = P(at), nrm = (v) => { const n = Math.hypot(...v); return v.map(x => x / n); }, cr = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]];
  const f = nrm(t.map((x, i) => x - s[i])), nd = F.N[0] * f[0] + F.N[1] * f[1] + F.N[2] * f[2], u = nrm(F.N.map((x, i) => x - nd * f[i])), r = cr(u, f);
  ship.x = s[0]; ship.y = s[1]; ship.z = s[2]; ship.vx = ship.vy = ship.vz = 0; shipJumps++; setSas('off');
  Object.assign(ship, { fx: f[0], fy: f[1], fz: f[2], ux: u[0], uy: u[1], uz: u[2], rx: r[0], ry: r[1], rz: r[2], wy: 0, wp: 0, wr: 0 }); pilotZoom = zoom; }"""
RAW = """(() => { const O = nebOutPixels(), w = O.w, h = O.h, a = O.a;
  let nan = 0; for (const v of a) if (!isFinite(v)) nan++;
  const box = (x0, x1, y0, y1) => { let s = [0, 0, 0], n = 0; for (let y = Math.floor(y0 * h); y < y1 * h; y++) for (let x = Math.floor(x0 * w); x < x1 * w; x++) { const i = 4 * (y * w + x); s[0] += a[i]; s[1] += a[i + 1]; s[2] += a[i + 2]; n++; } return s.map(v => v / n); };
  return { nan, mid: box(0.45, 0.55, 0.45, 0.55), corner: box(0, 0.06, 0, 0.1), w, h }; })()"""
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=['--use-gl=swiftshader', '--enable-unsafe-swiftshader']); pg = await b.new_page(viewport={'width': 800, 'height': 500}); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        res = []
        def check(name, ok, info=''): res.append(bool(ok)); print(('PASS ' if ok else 'FAIL ') + name, info, flush=True)
        await pg.goto('http://localhost:8765/index.html'); await pg.wait_for_timeout(1000)
        await pg.evaluate("try { localStorage.setItem('gfs-glglow', '1') } catch (_) {}"); await pg.reload(); await pg.wait_for_timeout(1500)
        await pg.evaluate("openMenu(); selectLP('sun'); launch()"); await pg.wait_for_function(LAUNCHED, timeout=90000); await pg.wait_for_function("dustReady", timeout=60000)
        r = await pg.evaluate("""(() => { const L = nebBuild(); return { keys: L.map(n => n.d.key), maps: L.filter(n => n.map).map(n => [n.d.key, n.map.n, +n.Lv.toPrecision(3), Array.from(n.map.data).every(isFinite)]),
          seg: L.map(n => n.seg.length), Rb: L.map(n => +n.Rb.toFixed(1)) }; })()""")
        check('three nebulae built (M43 in the Orion Nebula\'s image)', r['keys'] == ['eagle', 'orion', 'horsehead'], r['keys'])
        check('the painted maps: 128 x 128, finite, with light', len(r['maps']) == 2 and all(m[1] == 128 and m[2] > 1e4 and m[3] for m in r['maps']), r['maps'])
        check('no nebula over the round cones\' 32 (bit masks)', max(r['seg']) <= 32, r['seg'])
        await pg.evaluate("""setView('pilot'); GLD.qFix = 4; NEB.qFix = 2; NEB.ipAt = 1e15; NEB.bakeVox = 1e8; paused = true; targetBody = -1""")
        out = {}
        for neb, at, zoom in [('orion', [0, 0, 0], 60), ('eagle', [1.5, -0.5, 0], 60), ('horsehead', [3.9, 0.6, 0], 120)]:
            await pg.evaluate(AIM, [neb, at, zoom]); await pg.wait_for_timeout(1500)
            await pg.wait_for_function("!skyGlow.stale", timeout=400000, polling=500)
            r0 = await pg.evaluate("(NEB.key = '', NEB.renders || 0)")
            await pg.wait_for_function(f"(NEB.renders || 0) > {r0}", timeout=300000, polling=500); await pg.wait_for_timeout(1500)
            await pg.wait_for_function("!NEB.pending", timeout=600000, polling=500); await pg.wait_for_timeout(1000)
            out[neb] = await pg.evaluate(RAW); out[neb]['drawn'] = await pg.evaluate("NEB.nDrawn")
        r = await pg.evaluate("""(() => { const r0 = NEB.impRenders || 0, k0 = NEB.renders || 0, t = [];
          for (let i = 0; i < 3; i++) { const c = Math.cos(0.003), s = Math.sin(0.003), f = [ship.fx, ship.fy, ship.fz], rr = [ship.rx, ship.ry, ship.rz];
            [ship.fx, ship.fy, ship.fz] = f.map((x, j) => c * x + s * rr[j]); [ship.rx, ship.ry, ship.rz] = rr.map((x, j) => c * x - s * f[j]); NEB.key = ''; draw(performance.now()); }
          return [(NEB.impRenders || 0) - r0, (NEB.renders || 0) - k0, NEB.list.map(n => !!(n.imp && n.imp.front))]; })()""")
        check('v167.1: turning the view only copies the impostors (none marched again); M16 and M42 impostors (v167.4: the Horsehead, zoomed in to 120x, marched directly)', r[0] == 0 and r[1] >= 3 and r[2][:2] == [True, True], r)
        r = await pg.evaluate("""(() => { const nb = NEB.list.find(n => n.d.key === 'eagle'), F = nebFrame(nb, {}), c = F.c, p = [0, 1, 2].map(i => c[i] - 3.6 * PC * F.W[i]);
          ship.x = p[0]; ship.y = p[1]; ship.z = p[2]; const f = F.W.slice(), u = F.N.slice(), r = [u[1] * f[2] - u[2] * f[1], u[2] * f[0] - u[0] * f[2], u[0] * f[1] - u[1] * f[0]];
          Object.assign(ship, { fx: f[0], fy: f[1], fz: f[2], ux: u[0], uy: u[1], uz: u[2], rx: r[0], ry: r[1], rz: r[2] }); pilotZoom = 1;
          const gl = GLG.gl, rd = (J) => { gl.bindFramebuffer(gl.FRAMEBUFFER, J.fb); const a = new Float32Array(J.S * J.S * 4); gl.readPixels(0, 0, J.S, J.S, gl.RGBA, gl.FLOAT, a); gl.bindFramebuffer(gl.FRAMEBUFFER, null); return a; };
          NEB.nearImp = true; nb.imp = {}; NEB.key = ''; NEB.impPx = 1 << 30; draw(performance.now()); const one = nb.imp.front, A1 = rd(one), p1 = NEB.pending;
          one.key = 'x'; NEB.impPx = 131072; NEB.impShare = true; let n = 0; const r0 = NEB.impRenders; do { NEB.key = ''; draw(performance.now()); n++; } while (NEB.pending && n < 100);
          const two = nb.imp.front, A2 = rd(two); let d = 0, m = 0; for (let i = 0; i < A1.length; i++) { d = Math.max(d, Math.abs(A1[i] - A2[i])); m = Math.max(m, Math.abs(A1[i])); }
          NEB.impShare = false; NEB.nearImp = false; nb.imp = {}; return [one.S, p1, n, NEB.impRenders - r0, two !== one, +(d / m).toExponential(2)]; })()""")
        check('v167.2 (off by default since v167.3): inside M16 an impostor drawn again in shares over several frames (into the spare texture), the same as drawn at once', r[0] > 256 and not r[1] and r[2] >= 3 and r[3] == 1 and r[4] and r[5] < 1e-3, r)
        r = await pg.evaluate("""(() => { const nb = NEB.list.find(n => n.d.key === 'eagle'), F = nebFrame(nb, {}), c = F.c, P = (v) => [0, 1, 2].map(i => c[i] + PC * (v[0] * F.E[i] + v[1] * F.N[i] + v[2] * F.W[i]));
          const s = P([2.4, -1.5, 3.6]), t = P([2.4, -1.7, 0]); ship.x = s[0]; ship.y = s[1]; ship.z = s[2]; const n = Math.hypot(...t.map((x, i) => x - s[i])), f = t.map((x, i) => (x - s[i]) / n);
          const d = F.N[0] * f[0] + F.N[1] * f[1] + F.N[2] * f[2], u0 = F.N.map((x, i) => x - d * f[i]), un = Math.hypot(...u0), u = u0.map(x => x / un), r = [u[1] * f[2] - u[2] * f[1], u[2] * f[0] - u[0] * f[2], u[0] * f[1] - u[1] * f[0]];
          Object.assign(ship, { fx: f[0], fy: f[1], fz: f[2], ux: u[0], uy: u[1], uz: u[2], rx: r[0], ry: r[1], rz: r[2] }); pilotZoom = 1;
          const gl = GLG.gl, rd = () => nebOutPixels().a;
          let k = 0; do { NEB.key = ''; draw(performance.now()); k++; } while (NEB.pending && k < 50);
          NEB.ss = false; NEB.key = ''; draw(performance.now()); const bk = nb.bk, A1 = rd(), i0 = NEB.impRenders; NEB.key = ''; draw(performance.now()); const di = NEB.impRenders - i0;
          nb.bk = null; NEB.noBake = true; NEB.ss = false; NEB.key = ''; draw(performance.now()); const A0 = rd(); nb.bk = bk; NEB.noBake = false; NEB.ss = false; NEB.key = '';
          let dd = 0, m = 0, nan = 0; for (let i = 0; i < A0.length; i += 4) for (let j = 0; j < 3; j++) { if (!isFinite(A1[i + j])) nan++; dd += Math.abs(A1[i + j] - A0[i + j]); m += A0[i + j]; }
          return [!!(bk && bk.done), bk && bk.F.n, bk && +bk.F.v.toFixed(3), di, nan, +(dd / m).toFixed(4)]; })()""")
        check('v167.4: near M16 the fields baked (fine voxel <= 0.03 pc), marched directly (no impostor drawn), no NaN, the same as unbaked within 3%', r[0] and r[2] <= 0.03 and r[3] == 0 and r[4] == 0 and r[5] < 0.03, r)
        o = out['orion']
        check('M42 from Earth: drawn, no NaN, its middle far brighter than the field', o['drawn'] >= 1 and o['nan'] == 0 and o['mid'][0] > 50 * max(o['corner'][0], 1e-6), [o['drawn'], o['nan'], o['mid'], o['corner']])
        check('M42\'s middle not orange (blue over red > 0.6: the photograph\'s colour, de-reddened)', o['mid'][2] > 0.6 * o['mid'][0], o['mid'])
        e = out['eagle']
        check('M16 from Earth: drawn, no NaN, light round the cluster', e['drawn'] >= 1 and e['nan'] == 0 and e['mid'][0] > 0, [e['nan'], e['mid']])
        h = out['horsehead']
        check('the Horsehead from Earth: drawn, no NaN', h['drawn'] >= 1 and h['nan'] == 0, [h['nan'], h['mid']])
        r = await pg.evaluate("""(() => { const nb = NEB.list.find(n => n.d.key === 'orion'), F = nebFrame(nb, {}), st = earthState(), dx = F.c[0] - st.x, dy = F.c[1] - st.y, dz = F.c[2] - st.z, D = Math.hypot(dx, dy, dz);
          ship.x = st.x; ship.y = st.y; ship.z = st.z; nebRender(1000, ship.fx, ship.fy, ship.fz, ship.rx, ship.ry, ship.rz, ship.ux, ship.uy, ship.uz, 64, 40, 1);
          return [+nebTauTo(dx, dy, dz, D - 0.5 * PC).toFixed(2), +nebTauTo(dx, dy, dz, D * 0.5).toFixed(2), +nebTauTo(dx, dy, dz, D + 4 * PC).toFixed(2)]; })()""")
        check('stars dimmed: one in M42 just in front of the Trapezium through the Veil (A_V 0.5-3), one halfway there not, one behind it through OMC-1 (A_V > 5)', 0.5 < r[0] < 3 and r[1] == 0 and r[2] > 5, r)
        r = await pg.evaluate("""(() => { const C = SAT_CFG, f = (e) => factOf(e).secs.find(s => s.t === 'Nebula');
          const k = SAT_DATA.findIndex(o => o.name === 'NGC 6611'), j = STAR_DATA.findIndex(r => r[0] === 'σ Ori');
          const a = f({ k, type: 'Open cluster', name: 'NGC 6611' }), b = f({ k: C.sun + 1 + j, type: 'Star', name: 'σ Ori' });
          return [a && a.r[0][1], b && b.r[0][1]]; })()""")
        check('factfiles: the Nebula section (NGC 6611, sigma Ori; v167.19: naming the nebula, a body of its own)', r[0] and r[0].startswith('Eagle Nebula (M16)') and r[1] and 'Horsehead' in r[1], r)
        check('no page errors', not errs, errs[:3])
        await b.close()
        print(f'{sum(res)}/{len(res)} passed'); sys.exit(0 if all(res) else 1)
asyncio.run(main())
