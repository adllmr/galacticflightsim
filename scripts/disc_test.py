import asyncio, sys
from playwright.async_api import async_playwright
async def run(f):
    async with async_playwright() as p:
        b=await p.chromium.launch(); pg=await b.new_page(viewport={'width':800,'height':600})
        await pg.goto('http://localhost:8765/'+f); await pg.wait_for_timeout(400)
        await pg.keyboard.press('3'); await pg.click('#launchBtn'); await pg.wait_for_timeout(1500)
        res=[]
        for mode in ['pro','retro']:
            await pg.evaluate(f"setSas('{mode}')"); await pg.wait_for_timeout(5000)
            await pg.screenshot(path=f'shots/disc_{f[:-5]}_{mode}.png')
            h=await pg.evaluate("""()=>{ draw(performance.now()); const H=new Array(20).fill(0); for(const b of bandBuf) for(let i=0;i<b.n;i++){ const k=Math.floor(b.xy[2*i]/W*20); if(k>=0&&k<20) H[k]++; } 
               const T=lensTable(bhLens(pilotFocal()).D); let mono=true; for(let k=1;k<LENS_N;k++) if(T.be[k]<=T.be[k-1]) {mono=false;break;} return [H, mono] }""")
            res.append((mode,h))
        await b.close(); return res
for f in sys.argv[1:]:
    for mode,(H,mono) in asyncio.run(run(f)): print(f, mode, 'stars per column:', H, 'monotonic table:', mono)
