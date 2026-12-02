import asyncio, json
from playwright.async_api import async_playwright
JS = r"""async () => {
  paused = true; await new Promise(r => setTimeout(r, 200));
  const S0 = trajState(); const { interval, n } = pathSize();
  // main-thread build
  SATE = satClone(satNow, true); const local = buildPath({ ...S0 }, 22550, interval); SATE = satNow;
  // worker build of the same state
  const res = await new Promise(resolve => { const id = 987654; const h = (e) => { if (e.data.id === id) { physWorker.removeEventListener('message', h); resolve(e.data); } };
    physWorker.addEventListener('message', h); physWorker.postMessage({ type: 'path', id, state: { ...S0 }, n: 22550, interval, satVer: SAT_CFG ? satVer : 0, ...physicsParams() }); });
  let first = -1; for (let i = 0; i < 22550; i++) if (res.x[i] !== local.x[i] || res.y[i] !== local.y[i] || res.z[i] !== local.z[i]) { first = i; break; } const d = first < 0 ? null : { first, t: local.t[first] + S0.t, worker: [res.x[first], res.y[first]], main: [local.x[first], local.y[first]] };
  return { satVer, workerHadSat: !!res.sat, d_pc: d };
}"""
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(); pg = await b.new_page(); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
        pg.on('console', lambda m: errs.append(m.text) if m.type == 'error' else None)
        await pg.goto('http://localhost:8765/index.html'); await pg.wait_for_timeout(400)
        await pg.keyboard.press('6'); await pg.click('#launchBtn'); await pg.wait_for_timeout(500)
        await pg.evaluate("setWarp(WARP_NAMES.indexOf('10 Myr/s'))"); await pg.wait_for_timeout(1500)
        print(json.dumps(await pg.evaluate(JS)))
        print('errors', errs); await b.close()
asyncio.run(main())
