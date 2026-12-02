import asyncio, math
from playwright.async_api import async_playwright
stars={'Betelgeuse':(3479,5.919529,7.407063),'Rigel':(2920,5.242298,-8.20164),'Bellatrix':(3045,5.418851,6.349702)}
def real_xy(ra,dec,ra0=5.6,dec0=0):
    return (-(ra-ra0)*15*math.cos(math.radians(dec)), dec-dec0)   # east to the left, north up
P={k:real_xy(v[1],v[2]) for k,v in stars.items()}
def cross(a,b,c): return (b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])
print('real sky orientation sign:', math.copysign(1,cross(P['Betelgeuse'],P['Rigel'],P['Bellatrix'])))
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(); pg=await b.new_page(viewport={'width':600,'height':600})
        await pg.goto('http://localhost:8765/index.html'); await pg.wait_for_timeout(400)
        await pg.click('#launchBtn'); await pg.wait_for_timeout(1500)
        res=await pg.evaluate("""(idx)=>{ const R=realStarData(), S=ship, Rs=Math.hypot(S.x,S.y), sx=S.x/Rs, sy=S.y/Rs, tx=-sy, ty=sx;
          const pos=k=>{ const X=R[8*k]/10, Y=R[8*k+1]/10, Z=R[8*k+2]/10; return [(-X*sx+Y*tx), (-X*sy+Y*ty), ZSIGN*Z]; };
          // aim at Betelgeuse with roof roughly towards the celestial-ish up: use the screen-projection of the ship's camera
          const t=pos(idx[0]); const n=Math.hypot(...t); const f=t.map(v=>v/n); let u=[0,0,1]; const d=f[2]; u=u.map((v,k)=>v-d*f[k]); const un=Math.hypot(...u); u=u.map(v=>v/un);
          const r=[u[1]*f[2]-u[2]*f[1], u[2]*f[0]-u[0]*f[2], u[0]*f[1]-u[1]*f[0]];
          const out={}; for (const k of idx){ const q=pos(k); const fw=q[0]*f[0]+q[1]*f[1]+q[2]*f[2]; out[k]=[ (q[0]*r[0]+q[1]*r[1]+q[2]*r[2])/fw, (q[0]*u[0]+q[1]*u[1]+q[2]*u[2])/fw ]; } return out }""".replace('ZSIGN','ZS'), [3479,2920,3045])
        await b.close(); return res
for zs in ['-1','1']:
    import re
    res=None
async def run(zs):
    async with async_playwright() as p:
        b=await p.chromium.launch(); pg=await b.new_page(viewport={'width':600,'height':600})
        await pg.goto('http://localhost:8765/index.html'); await pg.wait_for_timeout(400)
        await pg.click('#launchBtn'); await pg.wait_for_timeout(1500)
        js=open('/dev/stdin').read() if False else None
        res=await pg.evaluate("""(a)=>{ const [idx,ZS]=a; const R=realStarData(), S=ship, Rs=Math.hypot(S.x,S.y), sx=S.x/Rs, sy=S.y/Rs, tx=-sy, ty=sx;
          const pos=k=>{ const X=R[8*k]/10, Y=R[8*k+1]/10, Z=R[8*k+2]/10; return [(-X*sx+Y*tx), (-X*sy+Y*ty), ZS*Z]; };
          const t=pos(idx[0]); const n=Math.hypot(...t); const f=t.map(v=>v/n); let u=[0,0,ZS]; const d=u[2]*f[2]; u=u.map((v,k)=>v-d*f[k]); const un=Math.hypot(...u); u=u.map(v=>v/un);
          const r=[u[1]*f[2]-u[2]*f[1], u[2]*f[0]-u[0]*f[2], u[0]*f[1]-u[1]*f[0]];   // the ship's convention r = u x f
          const out=[]; for (const k of idx){ const q=pos(k); const fw=q[0]*f[0]+q[1]*f[1]+q[2]*f[2]; out.push([ (q[0]*r[0]+q[1]*r[1]+q[2]*r[2])/fw, (q[0]*u[0]+q[1]*u[1]+q[2]*u[2])/fw ]); } return out }""", [[3479,2920,3045], int(zs)])
        await b.close(); return res
for zs in ['-1','1']:
    r=asyncio.run(run(zs))   # screen x right, y up
    print('north = '+('-z' if zs=='-1' else '+z')+': app orientation sign', math.copysign(1,cross(*r)), [tuple(round(v,3) for v in p) for p in r])
