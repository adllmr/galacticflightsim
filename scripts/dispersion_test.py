import asyncio
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(); pg=await b.new_page(); errs=[]; pg.on('pageerror',lambda e: errs.append(str(e)))
        await pg.goto('http://localhost:8765/index.html'); await pg.wait_for_timeout(300)
        for gal,q in [('bar',0.71),('bar',0.9),('ell',0.85)]:
            r=await pg.evaluate(f"""()=>{{ if(galaxy!=='{gal}') setGalaxy('{gal}'); if(galaxy==='bar') qzBar={q}; else qEll={q};
              const N=40000, S=sampleStars(N, skyRMax(), a, 9, N, galaxy==='bar'?Omega:0), K=S.kin, d=0.25;
              const A=new Float32Array(3*N), B=new Float32Array(3*N); const out=[];
              const bins=[[30,80],[80,150],[150,250],[250,450]];
              const acc=bins.map(()=>({{n:0,vr:0,vr2:0,vp:0,vp2:0,vz:0,vz2:0}}));
              for (const t0 of [500, 1500, 2500, 3500]) {{
                for(let k=0;k<N;k++){{ starOrbitPos(K,k,t0,A,3*k); starOrbitPos(K,k,t0+d,B,3*k); }}
                for(let k=0;k<N;k++){{ const x=A[3*k],y=A[3*k+1],R=Math.hypot(x,y); const bi=bins.findIndex(([a1,a2])=>R>=a1&&R<a2); if(bi<0) continue;
                  const vx=(B[3*k]-x)/d, vy=(B[3*k+1]-y)/d, vz=(B[3*k+2]-A[3*k+2])/d;
                  const vr=(vx*x+vy*y)/R, vp=(-vx*y+vy*x)/R*K.sense[k];
                  const a=acc[bi]; a.n++; a.vr+=vr; a.vr2+=vr*vr; a.vp+=vp; a.vp2+=vp*vp; a.vz+=vz; a.vz2+=vz*vz; }}
              }}
              return bins.map((bb,i)=>{{ const a=acc[i], sd=(s,s2)=>Math.sqrt(Math.max(0,s2/a.n-(s/a.n)**2)); return [bb, a.n, sd(a.vr,a.vr2), sd(a.vp,a.vp2), sd(a.vz,a.vz2)] }}) }}""")
            print(f'{gal} q={q}:  velocity dispersions in units of v0 (sigma_R / sigma_phi / sigma_z), mean streaming removed')
            for bb,n,sr,sp,sz in r: print(f'   R {bb[0]:>3}-{bb[1]:<3} ({n:>6} samples): {sr:.2f} / {sp:.2f} / {sz:.2f}   sigma_R/sigma_z = {sr/sz:.2f}')
        print('errors', errs); await b.close()
asyncio.run(main())
