"""v167.25: the user's crash: from the Sun, the engines fired north (vz over 1,000 km/s), 1 Gyr/s, looking back at the Milky Way.
Logs each few seconds: which glow, REL, the ship's place, frame times, live WebGL objects (textures, framebuffers, buffers, renderbuffers),
the JS heap, the sheet's level remakes and the nebulae's impostors. Usage: v167_25_north.py <port> [secs] [vz km/s] [warp]"""
import asyncio, sys, os
from playwright.async_api import async_playwright
LAUNCHED = "!menuOpen() && !pathInFlight && path.count > 0"
HOOK = """(() => { const P = WebGL2RenderingContext.prototype; window._gl = { tex: 0, fb: 0, buf: 0, rb: 0, texB: 0, up: 0 };
  for (const [c, d, k] of [['createTexture', 'deleteTexture', 'tex'], ['createFramebuffer', 'deleteFramebuffer', 'fb'], ['createBuffer', 'deleteBuffer', 'buf'], ['createRenderbuffer', 'deleteRenderbuffer', 'rb']]) {
    const C = P[c], D = P[d]; P[c] = function () { _gl[k]++; return C.apply(this, arguments); }; P[d] = function (t) { if (t) _gl[k]--; return D.apply(this, arguments); }; }
  for (const n of ['texImage2D', 'texImage3D', 'texStorage2D', 'texStorage3D']) { const F = P[n]; P[n] = function () { _gl.up++; return F.apply(this, arguments); }; }
  for (const n of ['texSubImage2D', 'texSubImage3D']) { const F = P[n]; P[n] = function () { const a = arguments; let px = 0; for (const x of a) if (x && x.byteLength) px += x.byteLength; _gl.texB += px; return F.apply(this, a); }; }
})()"""
ST = """[GLG.usedDrawn, REL.on, +REL.b.toFixed(4), WARP_NAMES[warpEff], +(flightTime * MYR).toFixed(0), +(Math.hypot(ship.x, ship.y) * KPC).toFixed(1), +(ship.z * KPC).toFixed(1),
  {..._gl, texB: Math.round(_gl.texB / 1e6)}, performance.memory ? Math.round(performance.memory.usedJSHeapSize / 1e6) : null,
  (() => { const I = PERF.iv.filter(r => performance.now() - r.at < 3000).map(r => r.dt).sort((a, b) => a - b); return I.length ? [I.length, +I[I.length >> 1].toFixed(0), +I[I.length - 1].toFixed(0)] : null; })(),
  SHEET.lv.map(L => L.n || 0).join(','), NEB.renders || 0, NEB.nDrawn, GLD.marches || 0, skyGlow.stale]"""
async def main():
    port = sys.argv[1]; secs = int(sys.argv[2]) if len(sys.argv) > 2 else 60; vz = float(sys.argv[3]) if len(sys.argv) > 3 else 1100; wl = sys.argv[4] if len(sys.argv) > 4 else '1e9'
    async with async_playwright() as p:
        b = await p.chromium.launch(args=['--use-gl=swiftshader', '--enable-unsafe-swiftshader', '--enable-precise-memory-info']); pg = await b.new_page(viewport={'width': 800, 'height': 500})
        errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
        pg.on('console', lambda m: print('console:', m.text[:200]) if m.type in ('error', 'warning') and 'GPU stall' not in m.text else None)
        await pg.add_init_script(HOOK)
        await pg.goto(f'http://localhost:{port}/index.html'); await pg.wait_for_timeout(1000)
        if not os.environ.get('CPU'): await pg.evaluate("try { localStorage.setItem('gfs-glglow', '1') } catch (_) {}"); await pg.reload(); await pg.wait_for_timeout(1500)
        await pg.evaluate("openMenu(); selectLP('sun'); launch()"); await pg.wait_for_function(LAUNCHED, timeout=90000); await pg.wait_for_function("dustReady", timeout=60000)
        await pg.evaluate("setView('pilot'); GLD.qFix = 4; NEB.qFix = 4")
        await pg.wait_for_timeout(8000)
        # north: +z in the galaxy's frame (the Sun's own rotation kept); looking back down at the centre
        await pg.evaluate(f"""(() => {{ ship.vz += {vz} / KMS; shipJumps++; setSas('off'); const n = Math.hypot(ship.x, ship.y, ship.z), f = [-ship.x / n, -ship.y / n, -ship.z / n - 0.6], fn = Math.hypot(...f), F = f.map(x => x / fn);
          const u0 = [0, 0, 1], d = F[2], u1 = u0.map((x, i) => x - d * F[i]), un = Math.hypot(...u1), U = u1.map(x => x / un), R = [F[1] * U[2] - F[2] * U[1], F[2] * U[0] - F[0] * U[2], F[0] * U[1] - F[1] * U[0]];
          Object.assign(ship, {{ fx: F[0], fy: F[1], fz: F[2], ux: U[0], uy: U[1], uz: U[2], rx: R[0], ry: R[1], rz: R[2], wy: 0, wp: 0, wr: 0 }}); relUpdate(); glowAtt = null; }})()""")
        await pg.wait_for_timeout(3000); print('before', await pg.evaluate(ST), flush=True)
        if os.environ.get('AIM'): await pg.evaluate("""setInterval(() => { const n = Math.hypot(ship.x, ship.y, ship.z), F = [-ship.x / n, -ship.y / n, -ship.z / n], u0 = [1, 0, 0], d = F[0], u1 = u0.map((x, i) => x - d * F[i]), un = Math.hypot(...u1), U = u1.map(x => x / un), R = [F[1] * U[2] - F[2] * U[1], F[2] * U[0] - F[0] * U[2], F[0] * U[1] - F[1] * U[0]];
          Object.assign(ship, { fx: F[0], fy: F[1], fz: F[2], ux: U[0], uy: U[1], uz: U[2], rx: R[0], ry: R[1], rz: R[2] }); }, 50)""")
        await pg.evaluate(f"setWarp(WARP_LEVELS.indexOf({wl} * YR))")
        for i in range(secs // 4):
            await pg.wait_for_timeout(4000)
            try: print(i, await asyncio.wait_for(pg.evaluate(ST), 60), flush=True)
            except Exception as e: print(i, 'eval failed', e); break
        print('errors', errs[:3]); await b.close()
asyncio.run(main())
