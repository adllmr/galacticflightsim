import asyncio, math, json, numpy as np, pandas as pd
from playwright.async_api import async_playwright
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
T=np.array([[-0.0548755604,-0.8734370902,-0.4838350155],[0.4941094279,-0.4448296300,0.7469822445],[-0.8676661490,-0.1980763734,0.4559837762]])
def eq(ra_h,dec): a=math.radians(ra_h*15); d=math.radians(dec); return np.array([math.cos(d)*math.cos(a), math.cos(d)*math.sin(a), math.sin(d)])
views=[('Orion',5.6,1),('Big Dipper',12.2,55),('Cassiopeia',0.9,60),('Crux & Centaurus',13.2,-60)]
d=pd.read_csv('hyg/h.csv'); d=d[(d.mag<4.0)&(d.dist>0)&(d.dist<100000)]
async def app_xy():
    async with async_playwright() as p:
        b=await p.chromium.launch(); pg=await b.new_page(viewport={'width':800,'height':800})
        await pg.goto('http://localhost:8765/index.html'); await pg.wait_for_timeout(400)
        await pg.click('#launchBtn'); await pg.wait_for_timeout(1500)
        out=[]
        for name,ra,dec in views:
            F=(T@eq(ra,dec)).tolist(); N=(T@eq(0,90)).tolist()
            pts=await pg.evaluate("""(a)=>{ const [F,N]=a; const S=ship, R=Math.hypot(S.x,S.y), sx=S.x/R, sy=S.y/R, tx=-sy, ty=sx;
              const m=v=>[-v[0]*sx+v[1]*tx, -v[0]*sy+v[1]*ty, v[2]];
              const f=m(F); let u=m(N); const d=u[0]*f[0]+u[1]*f[1]+u[2]*f[2]; u=u.map((v,k)=>v-d*f[k]); const n=Math.hypot(...u); u=u.map(v=>v/n);
              const r=[u[1]*f[2]-u[2]*f[1], u[2]*f[0]-u[0]*f[2], u[0]*f[1]-u[1]*f[0]];
              const res=[]; for(let i=0;i<sky2.n;i++){ const q=[sky2.r[3*i],sky2.r[3*i+1],sky2.r[3*i+2]]; const d2=(q[0]**2+q[1]**2+q[2]**2)/(PC*PC); const mg=sky2.M[i]+2.5*Math.log10(d2/100);
                if(mg>4) continue; const fw=q[0]*f[0]+q[1]*f[1]+q[2]*f[2]; if(fw<=0) continue; const x=(q[0]*r[0]+q[1]*r[1]+q[2]*r[2])/fw, y=(q[0]*u[0]+q[1]*u[1]+q[2]*u[2])/fw;
                if(Math.abs(x)<0.6&&Math.abs(y)<0.6) res.push([x,y,mg,sky2.real[i]]); } return res }""",[F,N])
            out.append(pts)
        await b.close(); return out
A=asyncio.run(app_xy())
fig,ax=plt.subplots(2,4,figsize=(16,8),facecolor='k')
for k,(name,ra,dec) in enumerate(views):
    # independent: gnomonic projection from RA/Dec, north up, east left (as seen on the sky)
    a0=math.radians(ra*15); d0=math.radians(dec)
    a=np.radians(d.ra.values*15); de=np.radians(d.dec.values)
    c=np.sin(d0)*np.sin(de)+np.cos(d0)*np.cos(de)*np.cos(a-a0)
    x=-(np.cos(de)*np.sin(a-a0))/c; y=(np.cos(d0)*np.sin(de)-np.sin(d0)*np.cos(de)*np.cos(a-a0))/c
    s=(c>0)&(abs(x)<0.6)&(abs(y)<0.6)
    for row,(X,Y,M) in enumerate([(x[s],y[s],d.mag.values[s]), (np.array([p[0] for p in A[k]]),np.array([p[1] for p in A[k]]),np.array([p[2] for p in A[k]]))]):
        axx=ax[row,k]; axx.set_facecolor('k'); axx.scatter(X,Y,s=(4.5-M)**2*6,c='w'); axx.set_xlim(-0.6,0.6); axx.set_ylim(-0.6,0.6); axx.set_aspect(1); axx.set_xticks([]); axx.set_yticks([])
        axx.set_title(('catalogue: ' if row==0 else 'simulator: ')+name, color='w')
plt.tight_layout(); plt.savefig('shots/const_compare.png',dpi=60,facecolor='k')
