"""v167.94 (the user): the projected orbit (1) on a journey from low Earth orbit to M13: no spike at the departure (the ship was moved ~10
million km along its Kepler orbit round the Sun, the excess velocity's host, and put back the next step); (2) a journey's arrival burn at a
black hole as the flight makes it: at the closest approach and to a circular orbit there (before: the planned components at the planned
time sent it out of the system, above the Galaxy's escape energy on the E-L_z panel)."""
import asyncio, json, sys
from playwright.async_api import async_playwright
res = []
def check(name, ok, info=''): res.append(bool(ok)); print(('PASS ' if ok else 'FAIL ') + name, info, flush=True)
async def main():
  async with async_playwright() as p:
    b = await p.chromium.launch(); pg = await b.new_page(viewport={'width':1100,'height':700}); errs=[]; pg.on('pageerror', lambda e: errs.append(str(e)[:200]))
    await pg.goto('http://localhost:8765/index.html'); await pg.wait_for_timeout(2000)
    await pg.evaluate("openMenu(); selectLP('earth'); launch()"); await pg.wait_for_function("!menuOpen() && !pathInFlight && path.count > 0", timeout=120000); await pg.wait_for_timeout(1500)
    s = await pg.evaluate("""(() => { const C = SAT_CFG, L = starObjs(), k = C.sun + 1 + L.findIndex(o => /BH3 \\(black/.test(o.name)), mu = jMuOf(C, k), AU = AU_U(), out = {};
      for (const mode of ['new', 'old']) {
        SATE = satClone(satNow, true); const s0 = trajState(), t0 = s0.t, q = new Float64Array(6); bodyTo(SATE, k, t0); satAt(SATE, k, t0, q);
        // a hyperbola: v_inf 410 km/s, pericentre 0.172 AU, from 1 AU in (built backwards from the pericentre)
        const rp = 0.172 * AU, vinf = 410 / KMS, vp = Math.sqrt(vinf * vinf + 2 * mu / rp), a = -mu / (vinf * vinf), e = 1 - rp / a, pp = a * (1 - e * e), nu = -0.9 * Math.acos(-1 / e), rn = pp / (1 + e * Math.cos(nu)), vs = Math.sqrt(mu / pp), S = [[rn * Math.cos(nu), rn * Math.sin(nu), 0], [-vs * Math.sin(nu), vs * (e + Math.cos(nu)), 0]];
        const st = jFromInert(s0, [q[0] + S[0][0], q[1] + S[0][1], q[2] + S[0][2], q[3] + S[1][0], q[4] + S[1][1], q[5] + S[1][2]], t0);
        st.lpK = -1; st.lp = null; st.lpV = null; const tA = t0 + 3600 / UNIT_S; out.dbg = { q: Array.from(q).map(c=>c*KPC), st: [st.x,st.y,st.z].map(c=>c*KPC), lpK: st.lpK, plk: s0.lpK, k, isStar: C.star[k], t0 }; out.r0_AU = rn / AU;   // (the planned time 10 min late)
        const nd = { t: tA, basis: 'orb', dv: [-3000 / KMS, 0, 0], body: -1, scale: 1, id: 1 }; if (mode === 'new') nd.arr = { k, mu, rdv: false };
        const r = buildPath(st, 200000, 1e-12, null, nd, null, (tA - t0) * 50, null, 1);
        const w = jInert(st, new Float64Array(6)); bodyTo(SATE, k, st.t); satAt(SATE, k, st.t, q);
        const dx = [0,1,2].map(i => w[i]-q[i]), dv = [3,4,5].map(i => w[i]-q[i]), rr = Math.hypot(...dx), vv = Math.hypot(...dv);
        let Em = -1e12; const n = r.x.length; for (let i = 0; i < n; i++) Em = Math.max(Em, r.v[2*i+1]);
        const J2 = []; for (let i = 1; i < n; i++) J2.push(Math.hypot(r.x[i] - r.x[i-1], r.y[i] - r.y[i-1], r.z[i] - r.z[i-1])); const srt = J2.slice().sort((p, q) => p - q), jump = srt[srt.length - 1] / srt[srt.length >> 1];
        out[mode] = { jump, n, stop: r.stop, done: nd.done, relE: 0.5*vv*vv - mu/rr, r_AU: rr / AU, v_kms: vv * KMS, EmaxPanel: Em, last: [r.v[2*n-2], r.v[2*n-1]] }; SATE = satNow; }
      return out; })()""")
    check('an arrival at Gaia BH3 (0.17 AU pass, burn timed 1 h early): the projected orbit ends bound to it, circular at the pass, no jump at the burn (v167.96)', s['new']['relE'] < 0 and abs(s['new']['r_AU'] / 0.172 - 1) < 0.02 and s['new']['EmaxPanel'] < 0 and s['new']['jump'] < 20, s['new'])
    check('(the planned components, as before, sent it out)', s['old']['relE'] > 0, s['old'])
    await pg.evaluate("(() => { const k = SAT_DATA.findIndex(o => /M 13|M13|NGC 6205/.test(satDisp(o))); setTarget(k, true); J.defK = -1; jOpen(true); })()")
    await pg.wait_for_timeout(800); await pg.click('[data-jg="orbit"]'); await pg.click('#jPlan')
    await pg.wait_for_function("!J.busy && J.routes.length && J.routes.every(r => r.fine)", timeout=600000, polling=500)
    await pg.evaluate("(() => { J.sel = J.routes.findIndex(q => q.name.startsWith('Cheapest')); jEl.corr.checked = true; jAccept(); })()")
    await pg.wait_for_timeout(2000); await pg.wait_for_function("!pathInFlight && !pathDirty && path.count > 0", timeout=300000); await pg.wait_for_timeout(2000)
    r = await pg.evaluate("""(() => { const out = { FR: FR.k, nodes: nodeAll().map(n => [n.t, n.basis, !!n.jv, !!n.jArr]) }; const tmp = [0,0,0];
      const scan = (src, N, idx, name) => { const R = []; for (let j = 0; j < N; j++) { relOf(src, idx(j), tmp); R.push([Math.hypot(...tmp), src.t[idx(j)], src.pf ? src.pf[idx(j)] : -1]); }
        const sp = []; for (let j = 1; j < N - 1; j++) if (R[j][0] > 3 * Math.max(R[j-1][0], R[j+1][0])) sp.push([j, ...R[j], R[j-1][0], R[j+1][0], R[j-1][2], R[j+1][2]]);
        out[name] = { N, spikes: sp.slice(0, 8), nsp: sp.length, r0: R[0], rN: R[N-1] }; };
      const pb = { ...path, bod: path.bod || path.bods };
      if (path.bod) scan(path, path.count, (j) => (path.head - path.count + j + path.n) % path.n, 'path'); else out.pathbod = Object.keys(path).filter(k => /bod/.test(k));
      if (path.old && path.old.bod) scan(path.old, path.old.x.length, (j) => j, 'old');
      return out; })()""")
    check('LEO to M13: no spike in the projected orbit at the departure (Earth frame)', r.get('path') and r['path']['nsp'] == 0, r.get('path'))
    check('no page errors', not errs, errs[:3])
    await b.close()
  print(f'{sum(res)}/{len(res)} passed'); return all(res)
sys.exit(0 if asyncio.run(main()) else 1)
