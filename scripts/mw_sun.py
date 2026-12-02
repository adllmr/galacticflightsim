import asyncio
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(); pg=await b.new_page(); await pg.goto('http://localhost:8765/index.html'); await pg.wait_for_timeout(600)
        for mb in [0, 0.5, 1.0, 1.5]:
            for om in [35, 39]:
                r=await pg.evaluate(f"""()=>{{ setMwBarMass({mb}e10/MW_MU); patternKms={om}; applyBar(); selectLP('sun'); const s=shipState(); let rmin=1e9,rmax=0,zmax=0; const n=Math.round(1000/MYR/10);
                    for(let i=0;i<n;i++){{ integrate(s,100); const R=Math.hypot(s.x,s.y)*KPC; rmin=Math.min(rmin,R); rmax=Math.max(rmax,R); zmax=Math.max(zmax,Math.abs(s.z)*KPC*1000); }}
                    return [+rmin.toFixed(2), +rmax.toFixed(2), +zmax.toFixed(0), +(R_CR*KPC).toFixed(2)] }}""")
                print(f'bar {mb}e10, Ωp {om}: Sun R range over 1 Gyr {r[0]}–{r[1]} kpc, |z|max {r[2]} pc, R_CR {r[3]}')
        await b.close()
asyncio.run(main())
