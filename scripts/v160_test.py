"""v160: the near dust drawn live on the graphics card (marched from the ship each frame; each distance shell's light dimmed by the
dust in front of it), B-spline sampling, fine wisps; the procedural dust calibrated to the real maps, with bubbles; the LMC and SMC
drawn per glow pixel from outside them; the clusters' light sampled as a B-spline in the WebGL glow; Earth where it really is at
launch (the Earth-Moon barycentre's ellipse); Sgr A* clickable in every frame.
Run with the names of parts to run only those: proc, shells, live, smooth, shapes, earth, sgra."""
import asyncio, sys, math, json
from playwright.async_api import async_playwright
LAUNCHED = "!menuOpen() && !pathInFlight && path.count > 0"
ONLY = sys.argv[1:]
LOOK = """((l, b) => { const st = sunState(); const R = Math.hypot(st.x, st.y), sx = st.x / R, sy = st.y / R, tx = -sy, ty = sx;
  const L = l * Math.PI / 180, B = b * Math.PI / 180, g = [Math.cos(B) * Math.cos(L), Math.cos(B) * Math.sin(L), Math.sin(B)], F = [-g[0] * sx + g[1] * tx, -g[0] * sy + g[1] * ty, g[2]];
  let U = [0, 0, 1]; const d = F[2]; U = U.map((u, i) => u - d * F[i]); const n = Math.hypot(...U); U = U.map(u => u / n);
  const r = [U[1] * F[2] - U[2] * F[1], U[2] * F[0] - U[0] * F[2], U[0] * F[1] - U[1] * F[0]];
  setSas('off'); ship.fx = F[0]; ship.fy = F[1]; ship.fz = F[2]; ship.ux = U[0]; ship.uy = U[1]; ship.uz = U[2]; ship.rx = r[0]; ship.ry = r[1]; ship.rz = r[2]; })"""
AIM = """((x, y, z) => { const F = [x - ship.x, y - ship.y, z - ship.z], n = Math.hypot(...F); for (let i = 0; i < 3; i++) F[i] /= n; let U = [0, 0, 1]; const d = F[2]; U = U.map((u, i) => u - d * F[i]); const nn = Math.hypot(...U); U = U.map(u => u / nn);
  const r = [U[1] * F[2] - U[2] * F[1], U[2] * F[0] - U[0] * F[2], U[0] * F[1] - U[1] * F[0]]; setSas('off'); ship.fx = F[0]; ship.fy = F[1]; ship.fz = F[2]; ship.ux = U[0]; ship.uy = U[1]; ship.uz = U[2]; ship.rx = r[0]; ship.ry = r[1]; ship.rz = r[2]; })"""
# the march read back: optical depths to the shells' distances at some pixels, against the CPU's dustAt integrated finely along the same lines
MARCH = """((pts) => { const gl = GLG.gl, S = ship, f = pilotFocal(); GLD.key = ''; glgDustMarch(f, S.fx, S.fy, S.fz, S.rx, S.ry, S.rz, S.ux, S.uy, S.uz, GLG.cv.width, GLG.cv.height);
  const w = GLD.w, h = GLD.h; gl.bindFramebuffer(gl.FRAMEBUFFER, GLD.fb); const A = new Float32Array(w * h * 4), B = new Float32Array(w * h * 4);
  gl.readBuffer(gl.COLOR_ATTACHMENT0); gl.readPixels(0, 0, w, h, gl.RGBA, gl.FLOAT, A); gl.readBuffer(gl.COLOR_ATTACHMENT1); gl.readPixels(0, 0, w, h, gl.RGBA, gl.FLOAT, B); gl.bindFramebuffer(gl.FRAMEBUFFER, null);
  dustFrameSet(dustFrameAt(flightTime)); const out = [];
  for (const [fx, fy] of pts) {
    const i = Math.floor(fx * w), j = Math.floor(fy * h), qx = (i + 0.5) / w, qy = (j + 0.5) / h, sx = qx * W - 0.5 * W, sy = (1 - qy) * H - 0.5 * H;
    let d = [S.fx * f + S.rx * sx - S.ux * sy, S.fy * f + S.ry * sx - S.uy * sy, S.fz * f + S.rz * sx - S.uz * sy]; const n = Math.hypot(...d); d = d.map(v => v / n);
    let tau = 0, s = 0, k = 0; const T = [];
    while (k < 7) { const ds = Math.min(Math.max(0.05, 0.005 * s), SH_D[k] - s + 1e-9), sm = s + 0.5 * ds; const dt = dustAt(S.x + d[0] * sm, S.y + d[1] * sm, S.z + d[2] * sm, a, false) * ds; if (s + ds >= SH_D[k]) { T.push(tau + dt); k++; } tau += dt; s += ds; }
    const o = 4 * (j * w + i); out.push({ cpu: T, gpu: [A[o], A[o + 1], A[o + 2], A[o + 3], B[o], B[o + 1], B[o + 2]].map(v => -Math.log(v)) }); }
  return out; })"""
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=['--use-gl=swiftshader', '--enable-unsafe-swiftshader']); pg = await b.new_page(viewport={'width': 800, 'height': 500}); errs = []
        await pg.add_init_script('Object.defineProperty(navigator, "hardwareConcurrency", { get: () => 4 })')
        pg.on('pageerror', lambda e: errs.append(str(e)))
        res = []
        def check(name, ok, info=''): res.append(bool(ok)); print(('PASS ' if ok else 'FAIL ') + name, info, flush=True)
        want = lambda s: not ONLY or s in ONLY
        await pg.goto('http://localhost:8765/index.html'); await pg.wait_for_timeout(2500)
        await pg.evaluate("try { localStorage.removeItem('gfs-glglow'); localStorage.removeItem('gfs-livedust') } catch (_) {}")
        await pg.evaluate("openMenu(); selectLP('sun'); launch()"); await pg.wait_for_function(LAUNCHED, timeout=90000)
        await pg.wait_for_function("dustReady", timeout=60000)
        if want('proc'):
            # the procedural clouds: mean 1 in the dust layer (bubbles included); a bubble's inside and wall; the model's new midplane and height
            r = await pg.evaluate("""(() => { let s = 0, n = 0, seed = 7; const rnd = () => { seed = (Math.imul(seed, 1664525) + 1013904223) | 0; return (seed >>> 0) / 4294967296; };
              for (let i = 0; i < 30000; i++) { const z = (rnd() < 0.5 ? 1 : -1) * DUST_HZ * -Math.log(1 - rnd()); s += dustClouds(1000 * rnd() - 500, 1000 * rnd() - 500, z, true); n++; }
              // (v166: a large bubble from the table itself (only on the arms now, drawn out along the shear in the plane): its profile up
              // through its centre, where it is round; the first with no other bubble at 1.6 radii)
              if (!DUST_BUBT || DUST_BUBT.gal !== galaxy) { DUST_BUBT = dustBubTable(); DUST_BUBT.gal = galaxy; }
              let prof = null;
              for (let q = 0; q < 65536 && !prof; q++) { const o = 4 * q, R = DUST_BUBT[o + 3]; if (!(R > 0)) continue;
                const bx = DUST_BUBT[o], by = DUST_BUBT[o + 1], bz = DUST_BUBT[o + 2];
                const pr = [0, 0.5, 0.9, 1.0, 1.15, 1.6].map(u => +dustBubbles(bx, by, bz + u * R).toFixed(3)); if (Math.abs(pr[5] - 1) < 0.005 && pr[0] < 0.2) prof = pr; }
              return [s / n, prof, +(DUST_TAU0 * 30 / 0.92).toFixed(3), +(DUST_HZ * KPC).toFixed(3)]; })()""")
            check('the clouds\' mean is 1 in the dust layer, bubbles included (within 6%)', abs(r[0] - 1) < 0.06, r[0])
            ins, wall = r[1][:2], r[1][3]
            check('a bubble: nearly empty inside (4%), its wall ~2.2x (the mass swept out of it), 1 beyond', max(ins) < 0.06 and 1.8 < wall < 2.6 and abs(r[1][5] - 1) < 0.01, r[1])
            check('the model\'s disc: 1.25 mag/kpc in the plane at the Sun, scale height 115 pc (from Vergely et al.\'s map within 1.5 kpc)', r[2] == 1.25 and abs(r[3] - 0.115) < 0.002, r[2:])
        if want('shells'):
            # the sky map's shells: their light dimmed by the map's own dust to each shell's inner edge adds up to the map's light
            await pg.wait_for_function("skyGlow.maps.length && skyGlow.maps[0].w >= 288 && skyGlow.maps[0].sh0", timeout=120000)
            r = await pg.evaluate("""(() => { const M = skyGlow.maps[0], w = M.w, h = M.h, out = []; dustFrameSet(dustFrameAt(M.t));
              for (const [i, j] of [[0, h / 2], [w / 2, h / 2], [w / 4, h / 2 + 3], [w - 10, h / 2 - 2], [30, h / 2 - 8], [100, 20]]) {
                const jj = Math.floor(j), lat = Math.PI / 2 - Math.PI * (jj + 0.5) / h, lon = 2 * Math.PI * (i + 0.5) / w, d = [Math.cos(lat) * Math.cos(lon), Math.cos(lat) * Math.sin(lon), Math.sin(lat)];
                const P = M.pos; let tau = 0, s = 0, k = 0; const T = [0];
                while (k < 7) { const ds = Math.min(0.1, SH_D[k] - s + 1e-9); tau += dustSeg(P[0] + d[0] * s, P[1] + d[1] * s, P[2] + d[2] * s, P[0] + d[0] * (s + ds), P[1] + d[1] * (s + ds), P[2] + d[2] * (s + ds), a); s += ds; if (s >= SH_D[k] - 1e-9) { T.push(tau); k++; } }
                const o = 4 * (jj * w + i), J = [...M.sh0.slice(o, o + 4), ...M.sh1.slice(o, o + 4)]; let sum = 0; for (let q = 0; q < 8; q++) sum += J[q] * Math.exp(-T[q]);
                out.push(+(sum / M.map[jj * w + i]).toFixed(4)); }
              return out; })()""")
            # (v161: within 4%: beyond 1 kpc the procedural clouds, which the map samples every ~20 pc and this check every 3 pc)
            check('the shells, each dimmed by the dust to its inner edge, add up to the map\'s light (within 4%)', all(abs(x - 1) < 0.04 for x in r), r)
            # (v160.1) with the LMC in the map and its extent reaching the ship (a fake one 6 kpc off, in the plane): its light went into
            # the last shell with the dust to 3.3 kpc undone, up to e^30 too bright (white blocks in the WebGL glow, 3.4 Gyr on)
            r = await pg.evaluate("""(() => { const P = [ship.x, ship.y, ship.z], ob = sstMapObjects(flightTime).find(o => o.disc), sats = [{ ...ob, x: P[0] + 6 / KPC * 0.6, y: P[1] - 6 / KPC * 0.8, z: P[2] }];
              const w = 72, h = 36; dustFrameSet(dustFrameAt(flightTime)); const M = skyMap(P[0], P[1], P[2], skyRMax(), a, w, h, 0, STAR_D0 * STAR_D0, skyGlow.mass, sats, skyUndrawn(skyMlimEff(sky2.mlim)));
              let worst = 0;
              for (let j = h / 2 - 3; j < h / 2 + 3; j++) for (let i = 0; i < w; i += 3) {
                const lat = Math.PI / 2 - Math.PI * (j + 0.5) / h, lon = 2 * Math.PI * (i + 0.5) / w, d = [Math.cos(lat) * Math.cos(lon), Math.cos(lat) * Math.sin(lon), Math.sin(lat)];
                let tau = 0, s = 0, k = 0; const T = [0];
                while (k < 7) { const ds = Math.min(0.1, SH_D[k] - s + 1e-9); tau += dustSeg(P[0] + d[0] * s, P[1] + d[1] * s, P[2] + d[2] * s, P[0] + d[0] * (s + ds), P[1] + d[1] * (s + ds), P[2] + d[2] * (s + ds), a); s += ds; if (s >= SH_D[k] - 1e-9) { T.push(tau); k++; } }
                const o = 4 * (j * w + i), J = [...M.sh0.slice(o, o + 4), ...M.sh1.slice(o, o + 4)]; let sum = 0; for (let q = 0; q < 8; q++) sum += J[q] * Math.exp(-T[q]);
                worst = Math.max(worst, Math.abs(sum / M[j * w + i] - 1)); }
              return +worst.toFixed(4); })()""")
            check('v160.1: with the LMC\'s extent reaching the ship, the shells still add up to the map\'s light (within 30%: v161, the procedural clouds sampled every ~20 pc by the map, 3 pc by this check; v166, the clouds drawn out by the shear, narrower across, and the arms\' lanes: within 15% before; v160: up to e^30 over)', r < 0.3, r)
        if want('live') or want('smooth'):
            await pg.evaluate("setView('pilot'); paused = true")
            await pg.wait_for_function("skyGlow.maps.length && skyBlend() && skyGlow.as0", timeout=120000)
            r = await pg.evaluate("[$('liveDustCheckbox').checked, GLD.want]")
            check('Display settings: "Live dust on the graphics card", on by default', r == [True, True], r)
            await pg.evaluate("(() => { const c = $('glGlowCheckbox'); c.checked = true; c.dispatchEvent(new Event('change')); })(); GLD.qFix = 4")
            await pg.wait_for_function("GLG.usedDrawn && GLD.used", timeout=60000)
            check('with the WebGL glow, the dust is marched live (float targets available)', await pg.evaluate("GLD.ok === true && GLD.used"))
        if want('live'):
            out = {}
            for nm, l, bb in [('centre', 0, 0), ('Taurus', 175, -15), ('Cygnus', 80, 2)]:
                await pg.evaluate(LOOK + "(%g, %g)" % (l, bb))
                out[nm] = await pg.evaluate(MARCH + "([[0.5, 0.5], [0.3, 0.5], [0.7, 0.45], [0.5, 0.6], [0.5, 0.4], [0.2, 0.52]])")
            worst = max(abs(g - c) / (0.05 + c) for v in out.values() for x in v for g, c in zip(x['gpu'], x['cpu']))
            print('tau to 50 pc ... 3.3 kpc, GPU / CPU:', {k: [[round(g, 2) for g in x['gpu']] for x in v[:2]] + [[round(c, 2) for c in x['cpu']] for x in v[:2]] for k, v in out.items()})
            check('the graphics card\'s optical depths match dustAt\'s (fine steps) to each shell, within 35% + 0.05 (B-splines and wisps)', worst < 0.35, round(worst, 3))
            # the glow: live against the CPU's (maps and sharp maps): the same light on average
            r = await pg.evaluate("""(() => { const S = ship, f = pilotFocal(), fov = Math.min(PILOT_FOV / pilotZoom, 2.6), sb = GLOW_W * (PILOT_FOV / fov) ** 2;
              skyBlend(); glowReset(); glowFromMap(f, S.fx, S.fy, S.fz, S.rx, S.ry, S.rz, S.ux, S.uy, S.uz, sb); sstGlow(f, W / 2, H / 2, S.fx, S.fy, S.fz, S.rx, S.ry, S.rz, S.ux, S.uy, S.uz, sb); glowCompute();
              const C = glow.img.data; let sc = 0; for (let i = 0; i < C.length; i += 4) sc += Math.max(C[i], C[i + 1], C[i + 2]); sc /= C.length / 4;
              glowReset(); sstGlow(f, W / 2, H / 2, S.fx, S.fy, S.fz, S.rx, S.ry, S.rz, S.ux, S.uy, S.uz, sb); glgAddUpload(); GLD.key = ''; glgRender(f, S.fx, S.fy, S.fz, S.rx, S.ry, S.rz, S.ux, S.uy, S.uz, sb);
              const gl = GLG.gl, cw = GLG.cv.width, ch = GLG.cv.height, px = new Uint8Array(cw * ch * 4); gl.readPixels(0, 0, cw, ch, gl.RGBA, gl.UNSIGNED_BYTE, px);
              let sg = 0; for (let i = 0; i < px.length; i += 4) { const al = px[i + 3]; sg += al ? Math.max(px[i], px[i + 1], px[i + 2]) * 255 / al : 0; } sg /= px.length / 4;
              return [+sc.toFixed(1), +sg.toFixed(1), GLD.used]; })()""")
            check('the live glow\'s mean brightness (Cygnus) within 6 of the CPU glow\'s (of 255)', r[2] and abs(r[0] - r[1]) < 6, r)
            await pg.evaluate("(() => { const c = $('liveDustCheckbox'); c.checked = false; c.dispatchEvent(new Event('change')); })()"); await pg.wait_for_timeout(1500)
            r = await pg.evaluate("[GLD.used, GLD.want, GLG.usedDrawn]")
            await pg.evaluate("(() => { const c = $('liveDustCheckbox'); c.checked = true; c.dispatchEvent(new Event('change')); })()")
            check('switched off: the WebGL glow with v157\'s sharp maps again', r == [False, False, True], r)
        if want('smooth'):
            # the ship moved in steps of 0.5 pc towards a nearby cloud: the optical depths change a little each step, with no jumps (no maps cross-faded)
            await pg.evaluate(LOOK + "(175, -15)")
            r = await pg.evaluate("""(() => { const gl = GLG.gl, S = ship, f = pilotFocal(), x0 = [S.x, S.y, S.z], seq = [];
              for (let k = 0; k <= 12; k++) { S.x = x0[0] + k * 0.5 * PC * S.fx; S.y = x0[1] + k * 0.5 * PC * S.fy; S.z = x0[2] + k * 0.5 * PC * S.fz;
                GLD.key = ''; glgDustMarch(f, S.fx, S.fy, S.fz, S.rx, S.ry, S.rz, S.ux, S.uy, S.uz, GLG.cv.width, GLG.cv.height);
                const w = GLD.w, h = GLD.h, A = new Float32Array(w * h * 4); gl.bindFramebuffer(gl.FRAMEBUFFER, GLD.fb); gl.readBuffer(gl.COLOR_ATTACHMENT1); gl.readPixels(0, 0, w, h, gl.RGBA, gl.FLOAT, A); gl.bindFramebuffer(gl.FRAMEBUFFER, null);
                seq.push(A); }
              S.x = x0[0]; S.y = x0[1]; S.z = x0[2]; GLD.key = '';
              const steps = []; for (let k = 1; k < seq.length; k++) { let m = 0, s = 0, n = 0; for (let i = 1; i < seq[k].length; i += 4) { const d = Math.abs(seq[k][i] - seq[k - 1][i]); m = Math.max(m, d); s += d; n++; } steps.push([+(1000 * s / n).toFixed(2), +(1000 * m).toFixed(1)]); }
              return steps; })()""")
            means = [x[0] for x in r]; mx = [x[1] for x in r]
            print('transmission to 1.6 kpc, change per 0.5 pc step (mean, largest; per mille):', r)
            check('moving 0.5 pc at a time: each step changes the dust a little, evenly (largest step\'s mean under 3x the median; no pixel jumps by more than 0.15)',
                  max(means) < 3 * sorted(means)[len(means) // 2] + 0.05 and max(mx) < 150, [means, mx])
            r = await pg.evaluate("""(() => { const S = ship, f = pilotFocal(); GLD.key = ''; glgDustMarch(f, S.fx, S.fy, S.fz, S.rx, S.ry, S.rz, S.ux, S.uy, S.uz, GLG.cv.width, GLG.cv.height);
              const n0 = GLD.marches; glgDustMarch(f, S.fx, S.fy, S.fz, S.rx, S.ry, S.rz, S.ux, S.uy, S.uz, GLG.cv.width, GLG.cv.height); return GLD.marches - n0; })()""")
            check('nothing changed: not marched again', r == 0, r)
        if want('shapes'):
            # the SMC and LMC from the Sun: drawn per glow pixel (not in the maps), their isophotes ellipses: the half-light contour's radius
            # against an ellipse fitted to the light's second moments, at 1x, 10x and 36x
            await pg.evaluate("setView('pilot'); paused = true; $('glowCheckbox').checked = true")
            await pg.wait_for_function("skyGlow.maps.length && skyBlend() && skyGlow.maps[skyGlow.maps.length - 1].w >= 288", timeout=120000)
            r = await pg.evaluate("[skyGlow.bigA.length, skyGlow.bigB.length]")
            check('from the Sun the maps hold neither the LMC nor the SMC (sstBigNear)', r == [0, 0], r)
            SHAPE = """((name, zoom) => { const k = SAT_DATA.findIndex(o => o.name === name), q = new Float64Array(6); satAtRot(satNow, k, flightTime, q); %s(q[0], q[1], q[2]);
              pilotZoom = zoom; const S = ship, f = pilotFocal(), fov = Math.min(PILOT_FOV / pilotZoom, 2.6), sb = GLOW_W * (PILOT_FOV / fov) ** 2;
              glowReset(); glow.buf.fill(0); const E = sstBigGlow(sstInit(), null).filter(e => e.k === k);    // (that one alone)
              (E[0].disc ? sstDiscGlow : sstPlumGlow)(E, f, W / 2, H / 2, S.fx, S.fy, S.fz, S.rx, S.ry, S.rz, S.ux, S.uy, S.uz, sb, lumBelow(Infinity), skyGlow.mass);
              const { w, h, buf } = glow; let m0 = 0, mx = 0, my = 0, best = 0;
              for (let j = 0; j < h; j++) for (let i = 0; i < w; i++) { const v = buf[3 * (j * w + i)]; m0 += v; mx += v * i; my += v * j; best = Math.max(best, v); }
              mx /= m0; my /= m0; let xx = 0, yy = 0, xy = 0;
              { let sx = 0, sy = 0, sw = 0; for (let j = 0; j < h; j++) for (let i = 0; i < w; i++) { const v = buf[3 * (j * w + i)]; if (v > 0.5 * best) { sx += v * i; sy += v * j; sw += v; } } mx = sx / sw; my = sy / sw; }   // (the centroid of the light above half the peak's: the screen can cut the outskirts)
              const thr = 0.5 * best;
              for (let j = 0; j < h; j++) for (let i = 0; i < w; i++) { const v = buf[3 * (j * w + i)]; if (v < 0.05 * best) continue; xx += v * (i - mx) ** 2; yy += v * (j - my) ** 2; xy += v * (i - mx) * (j - my); }
              const at = (x, y) => { const i = Math.floor(x), j = Math.floor(y), fx = x - i, fy = y - j, v = (a, b) => buf[3 * (b * w + a)] || 0; return (1 - fx) * (1 - fy) * v(i, j) + fx * (1 - fy) * v(i + 1, j) + (1 - fx) * fy * v(i, j + 1) + fx * fy * v(i + 1, j + 1); };
              const rs = []; for (let t = 0; t < 32; t++) { const th = t * Math.PI / 16, c = Math.cos(th), s = Math.sin(th); let r = 0; while (r < 0.45 * w && at(mx + r * c, my + r * s) > thr) r += 0.05; rs.push(r); }
              // the ellipse through those radii (least squares in 1/r^2 = A c^2 + B s^2 + 2 C c s), and the largest misfit
              let Sm = [[0, 0, 0], [0, 0, 0], [0, 0, 0]], Sv = [0, 0, 0];
              rs.forEach((r, t) => { const th = t * Math.PI / 16, v = [Math.cos(th) ** 2, Math.sin(th) ** 2, 2 * Math.cos(th) * Math.sin(th)], y = 1 / (r * r); for (let a = 0; a < 3; a++) { Sv[a] += v[a] * y; for (let b = 0; b < 3; b++) Sm[a][b] += v[a] * v[b]; } });
              const det = (M) => M[0][0] * (M[1][1] * M[2][2] - M[1][2] * M[2][1]) - M[0][1] * (M[1][0] * M[2][2] - M[1][2] * M[2][0]) + M[0][2] * (M[1][0] * M[2][1] - M[1][1] * M[2][0]);
              const D = det(Sm), sol = [0, 1, 2].map(c => det(Sm.map((row, i) => row.map((x, j) => j === c ? Sv[i] : x))) / D);
              let worst = 0; rs.forEach((r, t) => { const th = t * Math.PI / 16, re = 1 / Math.sqrt(Math.max(1e-12, sol[0] * Math.cos(th) ** 2 + sol[1] * Math.sin(th) ** 2 + 2 * sol[2] * Math.cos(th) * Math.sin(th))); worst = Math.max(worst, Math.abs(r / re - 1)); });
              return { zoom, rmin: +Math.min(...rs).toFixed(2), rmax: +Math.max(...rs).toFixed(2), misfit: +worst.toFixed(3) }; })""" % AIM
            out = {}
            for name, zs in [('SMC', [1, 10, 36]), ('LMC', [1, 3, 10])]:
                for z in zs:
                    out['%s %dx' % (name, z)] = await pg.evaluate(SHAPE + "('%s', %d)" % (name, z))
            print('half-light contours (glow pixels):', out)
            ok = [v for v in out.values() if v['rmin'] > 5]
            check('the SMC\'s and LMC\'s half-light contours ellipses (within 6%, no straight edges) wherever they are a few glow pixels or more across', ok and all(v['misfit'] < 0.06 for v in ok), out)
            # the clusters' light in the WebGL glow as a B-spline: NGC 2808 at 36x from the Sun, its contours round
            await pg.evaluate("(() => { const c = $('glGlowCheckbox'); c.checked = true; c.dispatchEvent(new Event('change')); })(); GLD.want = false")
            r = await pg.evaluate("""(() => { const k = SAT_DATA.findIndex(o => o.name === 'NGC 2808'), q = new Float64Array(6); satAtRot(satNow, k, flightTime, q); %s(q[0], q[1], q[2]);
              pilotZoom = 36; const S = ship, f = pilotFocal(), fov = Math.min(PILOT_FOV / pilotZoom, 2.6), sb = GLOW_W * (PILOT_FOV / fov) ** 2;
              const gl = GLG.gl, img = () => { const cw = GLG.cv.width, ch = GLG.cv.height, px = new Uint8Array(cw * ch * 4); gl.readPixels(0, 0, cw, ch, gl.RGBA, gl.UNSIGNED_BYTE, px); return [px, cw, ch]; };
              glowReset(); glow.buf.fill(0); sstGlow(f, W / 2, H / 2, S.fx, S.fy, S.fz, S.rx, S.ry, S.rz, S.ux, S.uy, S.uz, sb); glgAddUpload(); glgRender(f, S.fx, S.fy, S.fz, S.rx, S.ry, S.rz, S.ux, S.uy, S.uz, sb);
              const [A, cw, ch] = img(); GLG.addOn = false; GLG.cmpN = 0; glgRender(f, S.fx, S.fy, S.fz, S.rx, S.ry, S.rz, S.ux, S.uy, S.uz, sb); const [B] = img(); GLG.cmpN = undefined;   // (v162: the clusters drawn per pixel left out too)
              const v = (x, y) => { const o = 4 * (y * cw + x); return Math.max(0, A[o] - B[o]); };
              let best = 0, bx = 0, by = 0, sw = 0; for (let y = 0; y < ch; y++) for (let x = 0; x < cw; x++) best = Math.max(best, v(x, y));
              for (let y = 0; y < ch; y++) for (let x = 0; x < cw; x++) { const q = v(x, y); if (q > 0.2 * best) { bx += q * x; by += q * y; sw += q; } } bx = Math.round(bx / sw); by = Math.round(by / sw);   // (the centroid: the top is flat, the tone near its cap)
              const rs = []; for (let t = 0; t < 16; t++) { const th = t * Math.PI / 8; let r = 0; while (r < 60 && v(Math.round(bx + r * Math.cos(th)), Math.round(by + r * Math.sin(th))) > 0.4 * best) r += 0.5; rs.push(r); }
              GLD.want = true; pilotZoom = 1; return { best, rs, axis: (rs[0] + rs[4] + rs[8] + rs[12]) / 4, diag: (rs[2] + rs[6] + rs[10] + rs[14]) / 4 }; })()""" % AIM)
            print('NGC 2808 at 36x (WebGL glow, 40% contour, px):', r)
            check('NGC 2808 at 36x in the WebGL glow: round (the 40% contour\'s radius along the diagonals within 15% of along the axes)', r['best'] > 20 and r['axis'] > 2 and abs(r['diag'] / r['axis'] - 1) < 0.15, [r['axis'], r['diag']])
        if want('earth'):
            await pg.evaluate("targetBody = -1; openMenu(); selectLP('sunorb'); launch()"); await pg.wait_for_function(LAUNCHED, timeout=90000)
            r = await pg.evaluate("""(() => { const s = sunState(), e = earthState(), k = embKepler(Date.now()), au = AU_KPC / KPC;
              const dr = Math.hypot(e.x - s.x, e.y - s.y, e.z - s.z) / au, vs = [s.vx - Omega * s.y, s.vy + Omega * s.x, s.vz], ve = [e.vx - Omega * e.y, e.vy + Omega * e.x, e.vz];
              const dv = Math.hypot(ve[0] - vs[0], ve[1] - vs[1], ve[2] - vs[2]) * KMS;
              return [+dr.toFixed(5), +Math.hypot(...k.p).toFixed(5), +dv.toFixed(3), +(Math.hypot(...k.v) * 1731.4568).toFixed(3)]; })()""")
            check('Earth\'s start: the barycentre\'s distance from the Sun today (0.983-1.017 AU) and its speed (29.3-30.3 km/s), as JPL\'s elements give',
                  abs(r[0] - r[1]) < 1e-5 and 0.983 < r[0] < 1.017 and abs(r[2] - r[3]) < 0.15 and 29.25 < r[2] < 30.35, r)
        if want('sgra'):
            CLICK = """(async () => { await new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r))); const h = pilotHits.find(h => h.k === sgraBody()); return h ? [h.x, h.y] : null; })()"""
            out = {}
            k104 = await pg.evaluate("SAT_DATA.findIndex(o => o.name === 'NGC 104')")
            for start in ['sun', 'sgraS2', 'sat:%d' % k104]:
                await pg.evaluate("targetBody = -1; openMenu(); selectLP('%s'); launch()" % start); await pg.wait_for_function(LAUNCHED, timeout=90000)
                await pg.evaluate("setView('pilot'); paused = true; targetBody = -1"); await pg.evaluate(AIM + "(0, 0, 0)")
                xy = await pg.evaluate(CLICK)
                if xy: await pg.mouse.click(xy[0] + 2, xy[1] + 1); await pg.wait_for_timeout(300)
                out[start] = [xy is not None, await pg.evaluate("[FR.k, isSgraBody(targetBody)]")]
            print(out)
            check('a click on Sgr A*\'s marker targets it: from the Sun, beside it (the S stars), and in 47 Tucanae\'s frame (was the Quintuplet)', all(v[0] and v[1][1] for v in out.values()) and out['sat:%d' % k104][1][0] >= 0, out)
        check('no page errors', not errs, errs[:3])
        print('%d of %d checks passed' % (sum(res), len(res)))
        await b.close()
asyncio.run(main())
