"""(v152) Put the observed tracks (tracks.json: galstreams, resampled; every third point, 10 pc) and how close the game's stream comes
to each today (the median angle from the track's points to the nearest particle) into STREAM_DATA in docs/index.html, for the streams'
factfiles. Needs the page served on localhost:8765. Run from this folder."""
import asyncio, json, re, numpy as np
from playwright.async_api import async_playwright
TR = json.load(open('tracks.json'))
HELIO = """(() => { const sun = sunState(), R = Math.hypot(sun.x, sun.y), sx = sun.x / R, sy = sun.y / R, tx = -sy, ty = sx, out = {};
  STREAM_DATA.forEach((o, j) => { const P = []; for (let i = ST.rng[j][0]; i < ST.rng[j][1]; i++) if (ST.alive[i]) {
    const dx = ST.x[6 * i] - sun.x, dy = ST.x[6 * i + 1] - sun.y, dz = ST.x[6 * i + 2] - sun.z;
    P.push([-(dx * sx + dy * sy) * KPC, (dx * tx + dy * ty) * KPC, dz * KPC]); } out[o.name] = P; });
  return out; })()"""
def unit(X): X = np.asarray(X, float); return X / np.linalg.norm(X, axis=1)[:, None]
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(); pg = await b.new_page()
        await pg.goto('http://localhost:8765/index.html'); await pg.wait_for_timeout(1500)
        P = await pg.evaluate(HELIO); await b.close()
    med = {}
    for n, pts in P.items():
        T = np.array(TR[n]['x']); ang = np.degrees(np.arccos(np.clip(unit(T) @ unit(pts).T, -1, 1))).min(axis=1); med[n] = round(float(np.median(ang)), 2)
    path = '../../docs/index.html'; s = open(path).read()
    m = re.search(r'const STREAM_DATA = (\[.*?\]);\n', s, re.S); D = json.loads(m.group(1))
    for o in D:
        T = TR[o['name']]; o['trk'] = [[round(c, 2) for c in x] for x in T['x'][::3]]; o['med'] = med[o['name']]; o['trkRef'] = T['ref']
    s = s[:m.start(1)] + json.dumps(D, ensure_ascii=False, separators=(',', ':')) + s[m.end(1):]
    open(path, 'w').write(s); print(med)
asyncio.run(main())
