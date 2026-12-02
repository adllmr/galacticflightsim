import numpy as np
M32=np.uint64(0xffffffff)
def imul(a,b): return ((np.asarray(a).astype(np.int64)&0xffffffff)*(b&0xffffffff))&0xffffffff
def mix(h):
    h=h.astype(np.uint64)&0xffffffff
    h^=h>>np.uint64(15); h=(h*np.uint64(0x2c1b3c6d))&M32; h^=h>>np.uint64(12); h=(h*np.uint64(0x297a2d39))&M32; h^=h>>np.uint64(15)
    return h.astype(np.float64)/4294967296.0
def dustHash(x,y,z):
    return mix(imul(x,0x8da6b343)^imul(y,0xd8163841)^imul(z,0xcb1ab31f))
def vnoise(x,y,z):
    xi=np.floor(x);yi=np.floor(y);zi=np.floor(z);xf=x-xi;yf=y-yi;zf=z-zi
    u=xf*xf*(3-2*xf);v=yf*yf*(3-2*yf);w=zf*zf*(3-2*zf)
    xi=xi.astype(np.int64);yi=yi.astype(np.int64);zi=zi.astype(np.int64)
    hx0=imul(xi,0x8da6b343);hx1=imul(xi+1,0x8da6b343);hy0=imul(yi,0xd8163841);hy1=imul(yi+1,0xd8163841);hz0=imul(zi,0xcb1ab31f);hz1=imul(zi+1,0xcb1ab31f)
    c=lambda a,b,d: mix(a^b^d)
    c000=c(hx0,hy0,hz0);c100=c(hx1,hy0,hz0);c010=c(hx0,hy1,hz0);c110=c(hx1,hy1,hz0)
    c001=c(hx0,hy0,hz1);c101=c(hx1,hy0,hz1);c011=c(hx0,hy1,hz1);c111=c(hx1,hy1,hz1)
    x00=c000+u*(c100-c000);x10=c010+u*(c110-c010);x01=c001+u*(c101-c001);x11=c011+u*(c111-c011)
    y0=x00+v*(x10-x00);y1=x01+v*(x11-x01)
    return 2*(y0+w*(y1-y0))-1
N=64
def tile():
    i,j,k=np.meshgrid(np.arange(N),np.arange(N),np.arange(N),indexing='ij')  # i=x
    def lat(P,a,b,c): return dustHash(a%P,b%P,c%P+977*P)*2-1
    def oct(P,x,y,z):
        xi=np.floor(x).astype(np.int64);yi=np.floor(y).astype(np.int64);zi=np.floor(z).astype(np.int64)
        xf=x-xi;yf=y-yi;zf=z-zi;u=xf*xf*(3-2*xf);v=yf*yf*(3-2*yf);w=zf*zf*(3-2*zf); s=0
        for cc in range(8):
            a=cc&1;b=(cc>>1)&1;d=cc>>2
            s=s+(u if a else 1-u)*(v if b else 1-v)*(w if d else 1-w)*lat(P,xi+a,yi+b,zi+d)
        return s
    T=0.7*oct(8,i/8,j/8,k/8)+0.3*oct(16,i/4,j/4,k/4)
    T/=np.abs(T).max()
    return T  # T[x,y,z]
T=tile()
def dnTile(x,y,z):
    xi=np.floor(x).astype(np.int64);yi=np.floor(y).astype(np.int64);zi=np.floor(z).astype(np.int64)
    u=x-xi;v=y-yi;w=z-zi;Mk=N-1
    i0=xi&Mk;i1=(xi+1)&Mk;j0=yi&Mk;j1=(yi+1)&Mk;k0=zi&Mk;k1=(zi+1)&Mk
    a=T[i0,j0,k0]+u*(T[i1,j0,k0]-T[i0,j0,k0]); b=T[i0,j1,k0]+u*(T[i1,j1,k0]-T[i0,j1,k0])
    c=T[i0,j0,k1]+u*(T[i1,j0,k1]-T[i0,j0,k1]); d=T[i0,j1,k1]+u*(T[i1,j1,k1]-T[i0,j1,k1])
    e=a+v*(b-a);f=c+v*(d-c); return e+w*(f-e)
ZF=1.0   # (v160: the vertical flattening of the ridges, 2.2 in v157; 1.0 matches the map's vertical correlation)
def dnRidge(x,y,z,s,o):
    r=1-np.abs(dnTile(x/s+o,y/s-0.6*o,ZF*z/s+0.3*o)); return r**4
def cloudsRaw(x,y,z,fine,b=2.4,c=1.6):
    n=1.3*vnoise(x/15,y/15,z/15)+b*dnRidge(x,y,z,0.62,11.3)
    if fine: n=n+c*(dnRidge(x,y,z,0.25,37.7)-0.2)
    return np.exp(n)
