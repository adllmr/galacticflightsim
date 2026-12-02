import asyncio
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(); pg=await b.new_page(); errs=[]; pg.on('pageerror',lambda e: errs.append(str(e)))
        await pg.goto('http://localhost:8765/index.html'); await pg.wait_for_timeout(400)
        for gal in ['bar','ell']:
            r=await pg.evaluate(f"""async()=>{{ if(galaxy!=='{gal}') setGalaxy('{gal}'); launch(); paused=true; qzBar=0.8;
              ship.z=30; ship.vz=0.2; ship.vx+=0.1; pathDirty=true; requestPath(); await new Promise(r=>setTimeout(r,500));
              const ref=buildPath(shipState(), path.n, Math.round(Dt/dt)); let d=0;
              for(let k=0;k<path.count;k++){{ const i=(path.head+k)%path.n; d=Math.max(d,Math.abs(path.x[i]-ref.x[k])+Math.abs(path.y[i]-ref.y[k])+Math.abs(path.z[i]-ref.z[k])); }}
              let zm=0; for(let k=0;k<path.n;k++) zm=Math.max(zm,Math.abs(ref.z[k]));
              // ship coasting matches path
              for(let i=0;i<30;i++) tick(); const i=(path.head+path.n-1)%path.n; const j=(path.head+29)%path.n;
              return [!!physWorker, d, zm, Math.abs(ship.z - path.z[(path.head+path.n-1)%path.n])] }}""")
            print(gal, 'worker:',r[0],' worker path vs in-place (3D) max diff', r[1], ' max |z| on path', round(r[2],1))
        print('errors', errs); await b.close()
asyncio.run(main())
