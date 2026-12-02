import asyncio
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(); pg=await b.new_page(viewport={'width':1280,'height':800}); errs=[]; pg.on('pageerror',lambda e: errs.append(str(e)))
        await pg.goto('http://localhost:8765/index.html'); await pg.wait_for_timeout(600)
        r={}
        r['galaxy, start, buttons']=await pg.evaluate("[galaxy, startLP, [...document.querySelectorAll('.galaxy-pick button')].map(b=>b.textContent+':'+b.getAttribute('aria-checked')).join(' ')]")
        r['gradient & density checks']=await pg.evaluate("""()=>{ let worst=0, dworst=0, neg=0; const h=1e-3, H=0.5;
            for(let i=0;i<3000;i++){ const x=(Math.random()-.5)*1200,y=(Math.random()-.5)*1200,z=(Math.random()-.5)*(i%2?60:600);
              grav(x,y,a,z); const g=[gX,gY,gZ]; const n=[-(Phi(x+h,y,a,z)-Phi(x-h,y,a,z))/(2*h), -(Phi(x,y+h,a,z)-Phi(x,y-h,a,z))/(2*h), -(Phi(x,y,a,z+h)-Phi(x,y,a,z-h))/(2*h)];
              worst=Math.max(worst, Math.hypot(g[0]-n[0],g[1]-n[1],g[2]-n[2])/Math.hypot(...n));
              const P=(u,v,w)=>phi3(u,v,w,a); const lap=(P(x+H,y,z)+P(x-H,y,z)+P(x,y+H,z)+P(x,y-H,z)+P(x,y,z+H)+P(x,y,z-H)-6*P(x,y,z))/(H*H);
              // halo Laplacian (dark): Hernquist 4 pi rho = 2 Mh ah / (r (r + ah)^3)
              const r=Math.hypot(x,y,z), halo=2*MW.Mh*MW.ah/(r*(r+MW.ah)**3); const d=density3(x,y,z,a);
              if (d<0) neg++; if (Math.abs(lap)>1e-9) dworst=Math.max(dworst, Math.abs(d+halo-lap)/Math.abs(lap)); }
            return [worst.toExponential(1), dworst.toExponential(1), neg] }""")
        r['v_c (km/s) 2,4,6,8.2,12,20,50 kpc']=await pg.evaluate("""()=>[2,4,6,8.2,12,20,50].map(Rk=>{ const R=Rk/KPC; let g=0; for(let m=0;m<64;m++){ const ph=(m+.5)*Math.PI/32; grav(R*Math.cos(ph),R*Math.sin(ph),a); g+=-(gX*Math.cos(ph)+gY*Math.sin(ph)); } return +(Math.sqrt(g/64*R)*KMS).toFixed(0) })""")
        r['default bar: R_CR kpc, curlyR, pattern range']=await pg.evaluate("[+(R_CR*KPC).toFixed(2), +curlyR.toFixed(3), patternSlider.min, patternSlider.max, document.getElementById('patternNote').textContent]")
        r['L points (kpc) & stability']=await pg.evaluate("LP_KEYS.map(k=>k+':'+(Math.hypot(LPs[k].x,LPs[k].y)*KPC).toFixed(2)+(LPs[k].stable?' S':' U')).join(' ')")
        r['Q_T at 2,4,6,8.2 kpc']=await pg.evaluate("""()=>[2,4,6,8.2].map(Rk=>{ const R=Rk/KPC; let qt=0,fr=0; for(let m=0;m<180;m++){ const ph=m*Math.PI/180; grav(R*Math.cos(ph),R*Math.sin(ph),a); const FR=-(gX*Math.cos(ph)+gY*Math.sin(ph)), FT=-gX*Math.sin(ph)+gY*Math.cos(ph); qt=Math.max(qt,Math.abs(FT)); fr+=FR/180; } return +(qt/fr).toFixed(3) })""")
        r['Sun: orbit R range over 1 Gyr (kpc), |z| max (pc), v_phi now']=await pg.evaluate("""()=>{ selectLP('sun'); const s=shipState(); let rmin=1e9,rmax=0,zmax=0; const n=Math.round(1000/MYR/1);
            for(let i=0;i<n;i++){ integrate(s,10); const R=Math.hypot(s.x,s.y)*KPC; rmin=Math.min(rmin,R); rmax=Math.max(rmax,R); zmax=Math.max(zmax,Math.abs(s.z)*KPC*1000); }
            return [+rmin.toFixed(2), +rmax.toFixed(2), +zmax.toFixed(0)] }""")
        r['force cost ns: mw vs W&E']=await pg.evaluate("""()=>{ const N=2e6, xs=new Float64Array(3*N); for(let i=0;i<3*N;i++) xs[i]=(Math.random()-.5)*800; const t={};
            for (const g of ['mw','bar','mw','bar']) { galaxy=g; let s=0; const t0=performance.now(); for(let i=0;i<N;i++){ grav(xs[3*i],xs[3*i+1],a,xs[3*i+2]); s+=gX; } t[g]=+((performance.now()-t0)/N*1e6).toFixed(1); } galaxy='mw'; return t }""")
        for k,v in r.items(): print(f'{k}: {v}')
        print('errors', errs); await b.close()
asyncio.run(main())
