"""v167.95 (the user): (1) while Execute warps to a burn the pilot's warp is kept (lowered, paused, raised), only brought down for the burn;
(2) a steered arrival burn round a black hole finishes: at 0.06 AU round Gaia BH3 (a 22-hour orbit) on target, and round a 61 s orbit
(75,000 km, its direction turning faster than the ship can follow) ended with a message instead of going round for ever."""
import asyncio, json, sys, time
from playwright.async_api import async_playwright
res = []
def check(name, ok, info=''): res.append(bool(ok)); print(('PASS ' if ok else 'FAIL ') + name, info, flush=True)
SETUP = """([RAU, DV]) => { const C = SAT_CFG, L = starObjs(), j = L.findIndex(o => /BH3 \\(black/.test(o.name)), k = C.sun + 1 + j, mu = jMuOf(C, k), AU = AU_U();
  const s = trajState(); delete s.obj; const q = new Float64Array(6); bodyTo(satNow, k, s.t); satAt(satNow, k, s.t, q);
  const r = RAU * AU, vc = Math.sqrt(mu / r), v = vc - DV / KMS;
  const P2 = jFromInert(s, [q[0] + r, q[1], q[2], q[3], q[4] + v, q[5]], s.t); P2.lpK = -1; P2.lp = null; P2.lpV = null; P2.sp = null; P2.spK = -1;
  traj.s = P2; traj.lag = 0; Object.assign(ship, { x: P2.x, y: P2.y, z: P2.z, vx: P2.vx, vy: P2.vy, vz: P2.vz }); soiBody = -1; setFrame(-1, true); setTarget(k, true); dirtyPath();
  J.active = { goal: 'orbit', k, off: r, vIns: vc, span: 0, tA: flightTime, trims: 4 };
  node = { t: flightTime + 120 / UNIT_S, basis: 'orb', dv: [-DV, 0, 0], body: -1, id: ++nodeSeq, armed: false, jArr: true }; nodeQ = []; nodeUI(); nodeExecute(true);
  window._T = []; const f = nodeToast; nodeToast = (m) => { _T.push(m); return f(m); }; }"""
STATE = """(() => { const R = jHostRelNow(J.active.k), mu = jMuOf(SAT_CFG, J.active.k), r = Math.hypot(...R.x), v = Math.hypot(...R.w), rv = R.x.reduce((a, c, i) => a + c * R.w[i], 0) / r;
  return { done: !node, vr: rv * KMS, dvc: (v - Math.sqrt(mu / r)) * KMS, T: _T }; })()"""
async def fly(pg, rau, dv, wait):
    await pg.evaluate("openMenu(); selectLP('earth'); launch()"); await pg.wait_for_function("!menuOpen() && !pathInFlight && path.count > 0", timeout=120000); await pg.wait_for_timeout(1500)
    await pg.evaluate(SETUP, [rau, dv]); t0 = time.time()
    while time.time() - t0 < wait:
        await pg.wait_for_timeout(3000); st = await pg.evaluate(STATE)
        if st['done']: break
    return st, time.time() - t0
async def main():
  async with async_playwright() as p:
    b = await p.chromium.launch(); pg = await b.new_page(viewport={'width':1100,'height':700}); errs=[]; pg.on('pageerror', lambda e: errs.append(str(e)[:200]))
    await pg.goto('http://localhost:8765/index.html'); await pg.wait_for_timeout(2000)
    await pg.evaluate("openMenu(); selectLP('sunorb'); launch()"); await pg.wait_for_function("!menuOpen() && !pathInFlight && path.count > 0", timeout=120000); await pg.wait_for_timeout(1500)
    await pg.evaluate("node = { t: flightTime + 60 * 86400 / UNIT_S, basis: 'orb', dv: [0.01, 0, 0], body: -1, id: ++nodeSeq, armed: false }; nodeQ = []; nodeUI(); nodeExecute(true)")
    W = lambda: pg.evaluate("[warpIdx, node ? node.exec : null, +((node ? node.t - flightTime : 0) * UNIT_S / 86400).toFixed(3)]")
    await pg.wait_for_timeout(1500); a = await W()
    await pg.keyboard.press(','); await pg.keyboard.press(','); await pg.wait_for_timeout(300); b1 = await W(); await pg.wait_for_timeout(4000); b2 = await W()
    check('Execute: two warp levels down by hand, kept (not raised again)', b1[0] == b2[0] and b2[0] < a[0] and b2[1] == 'warp', [a, b1, b2])
    for _ in range(8): await pg.keyboard.press(',')
    await pg.wait_for_timeout(300); c1 = await W(); await pg.wait_for_timeout(3000); c2 = await W()
    check('paused by hand: stays paused', c1[0] == 0 and c2[0] == 0 and c1[2] == c2[2], [c1, c2])
    for _ in range(6): await pg.keyboard.press('.')
    t0 = time.time()
    while time.time() - t0 < 90:
        await pg.wait_for_timeout(1000); d = await W()
        if d[1] != 'warp': break
    check('raised by hand: brought down for the burn, which is made', d[1] in ('align', 'up', 'burn', 'down', None) and d[0] <= 1, d)
    st, dt = await fly(pg, 0.06, 40, 120)
    check('a steered 40 km/s circularisation 0.06 AU round Gaia BH3: finished, circular within 0.1 km/s', st['done'] and abs(st['dvc']) < 0.1 and abs(st['vr']) < 0.1, [st, round(dt)])
    st, dt = await fly(pg, 0.0005, 0.06, 150)
    check('round a 61 s orbit (direction faster than the ship can turn): the burn ends, with a message', st['done'] and any('faster than the ship could follow' in m for m in st['T']), [st, round(dt)])
    check('no page errors', not errs, errs[:3])
    await b.close()
  print(f'{sum(res)}/{len(res)} passed'); return all(res)
sys.exit(0 if asyncio.run(main()) else 1)
