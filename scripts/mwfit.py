import numpy as np
from scipy.optimize import least_squares
G=4.30091e-6  # kpc (km/s)^2 / Msun
R0=8.2
def mn(R,z,M,a,b): return -G*M/np.sqrt(R*R+(a+np.sqrt(z*z+b*b))**2)
def mn_rho(R,z,M,a,b):
    zb=np.sqrt(z*z+b*b); s=a+zb
    return b*b*M/(4*np.pi)*(a*R*R+(a+3*zb)*s*s)/((R*R+s*s)**2.5*zb**3)
def nfw(r,M,rs): return -G*M*np.log1p(r/rs)/r
def nfw_rho(r,M,rs): x=r/rs; return M/(4*np.pi*rs**3)/(x*(1+x)**2)
def hern(r,M,a): return -G*M/(r+a)
def needle(x,y,z,M,L,s):
    C=y*y+z*z+s*s; Tp=np.sqrt((x+L)**2+C); Tm=np.sqrt((x-L)**2+C)
    lp=np.where(x+L>=0,x+L+Tp,C/(Tp-(x+L))); lm=np.where(x-L>=0,x-L+Tm,C/(Tm-(x-L)))
    return -G*M/(2*L)*(np.log(lp)-np.log(lm))
def needle_rho(x,y,z,M,L,s):
    C=y*y+z*z+s*s; F=lambda u: u*(2*u*u+3*C)/(3*C*C*(u*u+C)**1.5)
    return M/(2*L)*3*s*s/(4*np.pi)*(F(x+L)-F(x-L))
class Model:
    def __init__(s,**k):
        d=dict(Md=4.0e10,ad=2.5,bd=0.3,Mt=0.6e10,at=2.0,bt=0.9,Mh=6e11,rs=16.,
               Mbp=1.34e10,Lbp=1.2,sbp=0.9,Mlb=0.54e10,a=5.0,slb=0.4,Mb=0.,ab=0.7,Mbh=4.3e6,ebh=0.1)
        d.update(k); s.__dict__.update(d)
    def phi(s,x,y,z,bh=True):
        R=np.hypot(x,y); r=np.sqrt(R*R+z*z)+1e-12
        p=mn(R,z,s.Md,s.ad,s.bd)+mn(R,z,s.Mt,s.at,s.bt)+nfw(r,s.Mh,s.rs)
        if s.Mb>0: p=p+hern(r,s.Mb,s.ab)
        if s.Mbp>0: p=p+needle(x,y,z,s.Mbp,s.Lbp,s.sbp)
        if s.Mlb>0: p=p+needle(x,y,z,s.Mlb,s.a,s.slb)
        if bh: p=p-G*s.Mbh/np.sqrt(r*r+s.ebh**2)
        return p
    def rho_b(s,x,y,z):  # baryons
        R=np.hypot(x,y); r=np.sqrt(R*R+z*z)+1e-12
        o=mn_rho(R,z,s.Md,s.ad,s.bd)+mn_rho(R,z,s.Mt,s.at,s.bt)
        if s.Mb>0: o=o+s.Mb*s.ab/(2*np.pi*r*(r+s.ab)**3)
        o=o+needle_rho(x,y,z,s.Mbp,s.Lbp,s.sbp)+needle_rho(x,y,z,s.Mlb,s.a,s.slb)
        return o
    def vc(s,R,n=64):
        p=(np.arange(n)+.5)*2*np.pi/n; h=1e-4
        x=R*np.cos(p); y=R*np.sin(p)
        dR=(s.phi((R+h)*np.cos(p),(R+h)*np.sin(p),0*p)-s.phi((R-h)*np.cos(p),(R-h)*np.sin(p),0*p))/(2*h)
        return np.sqrt(max(0,np.mean(dR)*R))
    def QT(s,R,n=180):
        p=np.linspace(0,np.pi,n); h=1e-4; x=R*np.cos(p); y=R*np.sin(p); z=0*p
        fR=-(s.phi((R+h)*np.cos(p),(R+h)*np.sin(p),z)-s.phi((R-h)*np.cos(p),(R-h)*np.sin(p),z))/(2*h)
        ft=-(s.phi(R*np.cos(p+h/R),R*np.sin(p+h/R),z)-s.phi(R*np.cos(p-h/R),R*np.sin(p-h/R),z))/(2*h)
        return np.max(np.abs(ft))/np.abs(np.mean(fR))
    def local(s):
        zz=np.linspace(-1.1,1.1,2201); n=16; p=(np.arange(n)+.5)*2*np.pi/n
        Sb=np.mean([np.trapezoid(s.rho_b(R0*np.cos(q),R0*np.sin(q),zz),zz) for q in p])/1e6
        rb=np.mean([s.rho_b(R0*np.cos(q),R0*np.sin(q),0.) for q in p])/1e9
        rdm=nfw_rho(R0,s.Mh,s.rs)/1e9
        return Sb, rb, rdm
    def Mr(s,r): x=r/s.rs; return s.Mh*(np.log1p(x)-x/(1+x))
def report(m):
    print('vc 1,2,4,6,8.2,12,20,30,50:',[round(m.vc(R)) for R in [1,2,4,6,8.2,12,20,30,50]])
    Sb,rb,rdm=m.local(); print(f'Sigma_b(1.1)={Sb:.1f} (43.8)  rho_b0={rb:.4f} (0.084)  rho_DM={rdm:.4f} (0.013) ={rdm*38:.2f} GeV; Sigma_tot1.1={Sb+rdm*2200:.1f} (~70)')
    print('QT 2,4,6,8.2:',[round(m.QT(R),3) for R in [2,4,6,8.2]],' M_halo(<200)=%.2e'%m.Mr(200), 'thick frac at R0: %.2f'%(mn_rho(R0,0,m.Mt,m.at,m.bt)/(mn_rho(R0,0,m.Md,m.ad,m.bd)+mn_rho(R0,0,m.Mt,m.at,m.bt))))
if __name__=='__main__':
    old=Model(Md=5e10,ad=3,bd=0.28,Mt=0,Mb=5e9,ab=0.6,Mbp=0,Mlb=1e10,slb=1.0,Mh=6.453e11)
    print('OLD'); report(old)
