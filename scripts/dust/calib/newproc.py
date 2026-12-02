import numpy as np
from proc import vnoise, dnRidge, dustHash, imul, mix
PCU=1000/30
def hash2(i,j,salt):
    return mix(imul(i,0x8da6b343)^imul(j,0xd8163841)^imul(np.full_like(i,salt),0xcb1ab31f))
def bubbles(x,y,z,S,Rlo,Rhi,p,salt,c=0.04,w=0.16,zs=1.8,flat=1.0):
    # S cell size (units); bubble radius uniform in log between Rlo,Rhi (<= S/2); present with prob p
    gx=x/S; gy=y/S; ix=np.floor(gx).astype(np.int64); iy=np.floor(gy).astype(np.int64)
    fx=gx-ix; fy=gy-iy; nx=np.where(fx<0.5,-1,1); ny=np.where(fy<0.5,-1,1)
    B=np.ones_like(x)
    for (ox,oy) in ((0,0),(1,0),(0,1),(1,1)):
        cx=ix+ox*nx; cy=iy+oy*ny
        h1=hash2(cx,cy,salt); h2=hash2(cx,cy,salt+1); h3=hash2(cx,cy,salt+2); h4=hash2(cx,cy,salt+3)
        R=Rlo*(Rhi/Rlo)**h1
        # centre jittered so the bubble stays within S/2 + R of the cell centre
        bx=(cx+0.5+(h2-0.5)*(1-2*R/S))*S; by=(cy+0.5+(h3-0.5)*(1-2*R/S))*S; bz=(h4-0.5)*2*zs
        u=np.sqrt((x-bx)**2+(y-by)**2+((z-bz)*flat)**2)/R
        on=hash2(cx,cy,salt+4)<p
        t=np.clip((u-0.7)/0.3,0,1); s=t*t*(3-2*t)
        A=(1-c)/(3*w*np.sqrt(np.pi))
        f=c+(1-c)*s+A*np.exp(-((u-1)/w)**2)
        B=B*np.where(on,f,1.0)
    return B
P=dict(av=1.3, av2=0.0, b=2.4, c=1.6, big=dict(S=24,Rlo=3.6,Rhi=10.5,p=0.75), small=dict(S=9,Rlo=1.2,Rhi=4.2,p=0.6))
def clouds(x,y,z,P=P,fine=True):
    n=P['av']*vnoise(x/15,y/15,z/15)+P['b']*dnRidge(x,y,z,0.62,11.3)
    if P.get('av2'): n=n+P['av2']*vnoise(x/40+7.1,y/40-3.3,z/40)
    if fine: n=n+P['c']*(dnRidge(x,y,z,0.25,37.7)-0.2)
    C=np.exp(n)
    if P.get('big'): C=C*bubbles(x,y,z,salt=101,**P['big'])
    if P.get('small'): C=C*bubbles(x,y,z,salt=211,**P['small'])
    return C
def field(P, x0=246, y0=0, hz=115/PCU, half=75):
    xs=(np.arange(-half,half)*20)/PCU; zs=np.arange(-400,401,20)/PCU
    Z,Y,X=np.meshgrid(zs, xs+y0, xs+x0, indexing='ij')
    C=clouds(X,Y,Z,P); 
    rho=C*np.exp(-np.abs(Z)/hz)
    return rho
