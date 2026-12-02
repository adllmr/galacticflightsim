"""v167: the nebulae seen (screenshots for the eye). Usage: v167_neb_shots.py <port> <prefix> view...
A view is name=E,N,W@e,n,w#zoom: the ship at (E, N, W) pc from the nebula's cluster in its sky frame (east, north, towards the Sun),
looking at (e, n, w), north up; 'earth' for the ship at the Sun. Writes /tmp/<prefix>_<name>.png (the page, 800 x 500) and
/tmp/<prefix>_<name>_glow.png (the glow alone, RAW as on screen) and prints the nebula pass's time."""
import asyncio, sys, os
from playwright.async_api import async_playwright
LAUNCHED = "!menuOpen() && !pathInFlight && path.count > 0"
AIM = """([pos, at, zoom, neb, grp, upc]) => {
  const nb = nebBuild().find(n => n.d.key === neb), F = nebFrame(nb, {}), P = (v) => [0, 1, 2].map(i => F.c[i] + PC * (v[0] * F.E[i] + v[1] * F.N[i] + v[2] * F.W[i]));
  let s; const Pg = (v) => grp ? P(nb.G(v)) : P(v); if (pos === 'earth') { const st = earthState(); s = [st.x, st.y, st.z]; } else s = Pg(pos);
  const t = Pg(at), nrm = (v) => { const n = Math.hypot(...v); return v.map(x => x / n); }, cr = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]];
  const f = nrm(t.map((x, i) => x - s[i])), Up = upc ? (grp ? nrm(P(nb.G([0, 1, 0])).map((x, i) => x - P(nb.G([0, 0, 0]))[i])) : nrm(F.c.map((x, i) => x - s[i]))) : F.N, nd = Up[0] * f[0] + Up[1] * f[1] + Up[2] * f[2], u = nrm(Up.map((x, i) => x - nd * f[i])), r = cr(u, f);   // (the game's axes: U = F x R)
  ship.x = s[0]; ship.y = s[1]; ship.z = s[2]; ship.vx = ship.vy = ship.vz = 0; shipJumps++; setSas('off');
  Object.assign(ship, { fx: f[0], fy: f[1], fz: f[2], ux: u[0], uy: u[1], uz: u[2], rx: r[0], ry: r[1], rz: r[2], wy: 0, wp: 0, wr: 0 }); pilotZoom = zoom; }"""
async def main():
    port, pre = sys.argv[1], sys.argv[2]; views = sys.argv[3:]
    neb = os.environ.get('NEB', 'eagle')
    async with async_playwright() as p:
        b = await p.chromium.launch(); pg = await b.new_page(viewport={'width': 800, 'height': 500})
        pg.on('console', lambda m: print('console:', m.text[:300]) if m.type in ('error', 'warning') else None)
        pg.on('pageerror', lambda e: print('pageerror:', str(e)[:300]))
        await pg.goto(f'http://localhost:{port}/' + os.environ.get('PAGE', 'index.html')); await pg.wait_for_timeout(500)
        await pg.evaluate("try { localStorage.setItem('gfs-glglow', '1') } catch (_) {}"); await pg.reload(); await pg.wait_for_timeout(1500)
        await pg.evaluate("openMenu(); selectLP('sun'); launch()"); await pg.wait_for_function(LAUNCHED, timeout=90000); await pg.wait_for_function("dustReady", timeout=60000); print('launched', flush=True)
        await pg.evaluate("""setView('pilot'); GLD.qFix = 4; NEB.ipAt = 1e15; NEB.bakeVox = 1e8; NEB.qFix = +(%s); paused = !!+(%s); targetBody = -1; for (const id of ['orbitCheckbox', 'lpCheckbox', 'gcMarkCheckbox', 'dwMarkCheckbox', 'ocMarkCheckbox', 'stMarkCheckbox', 'contourCheckbox']) { const e = $(id); if (e && e.checked) e.click(); }
          if (!+(%s)) { const st = document.createElement('style'); st.textContent = 'body > *:not(canvas):not(:has(#spaceCanvas)) { display: none !important; } #clockCanvas, #timePanel { display: none !important; } .clock, #clockPanel { display: none !important; }'; document.head.appendChild(st); drawSideView = drawElz = drawMiniMap = () => {}; }""" % (os.environ.get('NQ', '1'), os.environ.get('PAUSE', '0'), os.environ.get('UI', '0')))
        if os.environ.get('JS'): await pg.evaluate(os.environ['JS'])
        for v in views:
            name, rest = v.split('='); grp = rest.startswith('g:'); rest = rest[2:] if grp else rest; pos, rest = rest.split('@'); at, zoom = rest.split('#'); upc = zoom.endswith('c'); zoom = zoom.rstrip('c')
            pos = 'earth' if pos == 'earth' else [float(x) for x in pos.split(',')]; at = [float(x) for x in at.split(',')]
            await pg.evaluate(AIM, [pos, at, float(zoom), neb, grp, upc]); await pg.evaluate("NEB.gainX = %s; NEB.dbg = %s" % (os.environ.get('NEBGAIN', '1'), os.environ.get('NEBDBG', '0')))
            await pg.wait_for_timeout(2000); print('aimed', await pg.evaluate("[NEB.ms, NEB.nDrawn, NEB.renders, PERF.gGl]"), flush=True)
            await pg.wait_for_function("!skyGlow.stale", timeout=int(os.environ.get("STALE", "110000")), polling=500)
            r0 = await pg.evaluate("(NEB.key = '', NEB.renders || 0)")
            await pg.wait_for_function(f"(NEB.renders || 0) > {r0} || NEB.nDrawn === 0 || !GLG.usedDrawn", timeout=300000, polling=500)
            await pg.wait_for_timeout(int(os.environ.get('WAIT', '6000')))
            if not os.environ.get("NOPEND"): await pg.wait_for_function("!NEB.pending", timeout=600000, polling=500)
            await pg.wait_for_timeout(1000)   # (v167.20: NOPEND=1: not waiting for it (a view that never settles headless))
            print('proj', await pg.evaluate("""(() => { const nb = NEB.list[0], F = nebFrame(nb, {}), f = pilotFocal(); const pr = (v) => { const p = [0,1,2].map(i => F.c[i] + PC * (v[0]*F.E[i] + v[1]*F.N[i] + v[2]*F.W[i]) - [ship.x, ship.y, ship.z][i]);
              const fw = p[0]*ship.fx + p[1]*ship.fy + p[2]*ship.fz; return [Math.round(W/2 + f*(p[0]*ship.rx+p[1]*ship.ry+p[2]*ship.rz)/fw), Math.round(H/2 - f*(p[0]*ship.ux+p[1]*ship.uy+p[2]*ship.uz)/fw)]; };
              return { f, P1tip: pr(nb.seg[2].b), spireTip: pr(nb.seg[nb.seg.length - 1].b), east1pc: pr([1, 0, 0]), north1pc: pr([0, 1, 0]) }; })()"""))
            if os.environ.get('PRINT'): print('PRINT', await pg.evaluate(os.environ['PRINT']))
            if os.environ.get('RAW'):
                r = await pg.evaluate("(() => { const O = nebOutPixels(); return [O.w, O.h, Array.from(O.a)]; })()")
                import numpy as np
                np.save(f'/tmp/{pre}_{name}_raw.npy', np.array(r[2], dtype=np.float32).reshape(r[1], r[0], 4)[::-1])
            await pg.screenshot(path=f'/tmp/{pre}_{name}.png', timeout=400000)
            g = await pg.evaluate("(() => { const g = glowImage(); return [g.w, g.h, Array.from(g.data)]; })()")
            from PIL import Image
            import numpy as np
            a = np.array(g[2], dtype=np.float32).reshape(g[1], g[0], 4); rgb = np.clip(a[..., :3] * a[..., 3:4] / 255.0, 0, 255).astype(np.uint8)
            Image.fromarray(rgb).resize((800, 500)).save(f'/tmp/{pre}_{name}_glow.png')
            print(name, await pg.evaluate("[NEB.ms, NEB.nDrawn, NEB.renders, GLG.ok, NEB.ok, pilotZoom, GLD.used]"), flush=True)
        await b.close()
asyncio.run(main())
