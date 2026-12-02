import asyncio
from playwright.async_api import async_playwright
JS = r"""() => { const out = [];
  for (const R0 of [300, 3e4, 3e5]) {             // 10 kpc, 1 Mpc, 10 Mpc
    const vi = 147;                                  // 0.12 c outward (inertial)
    const s = { x: R0, y: 0, z: 0, vx: vi, vy: -Omega * R0, vz: 0, a, Om: Omega, OmD: 0, th: 0, gOK: false };
    const T = 20000; let t = 0; while (t < T) t += canonStep(s);
    const r = Math.hypot(s.x, s.y), vin = Math.hypot(s.vx - Omega * s.y, s.vy + Omega * s.x);
    out.push({ R0_kpc: R0 / 30, r_kpc: +(r / 30).toFixed(1), straight_line_kpc: +((R0 + vi * T) / 30).toFixed(1), v_inertial_end: +vin.toFixed(2) });
  } return out; }"""
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(); pg = await b.new_page()
        await pg.goto('http://localhost:8765/index.html'); await pg.wait_for_timeout(400)
        await pg.keyboard.press('6'); await pg.click('#launchBtn'); await pg.wait_for_timeout(500)
        for o in await pg.evaluate(JS): print(o)
        await b.close()
asyncio.run(main())
