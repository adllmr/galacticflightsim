import mwfit
from mwfit import *
import json
# Hernquist halo in place of NFW
mwfit.nfw=lambda r,M,a: -G*M/(r+a)
mwfit.nfw_rho=lambda r,M,a: M*a/(2*np.pi*r*(r+a)**3)
Model.Mr=lambda s,r: s.Mh*r*r/(r+s.rs)**2
fix=dict(at=2.0,bt=0.8,Lbp=1.0,sbp=0.5,Mlb=0.55e10,a=5.0,slb=0.5,Mb=0)
def mk(p):
    Md,ad,bd,Mt,Mh,rs,Mbp=p; return Model(Mbp=Mbp*1e10,Md=Md*1e10,ad=ad,bd=bd,Mt=Mt*1e10,Mh=Mh*1e12,rs=rs,**fix)
g=np.linspace(-1,1,41); X,Y,Z=np.meshgrid(2.2*g,1.4*g,1.2*g,indexing='ij'); dV=(4.4/40)*(2.8/40)*(2.4/40)
w=np.ones(41); w[0]=w[-1]=0.5; W=w[:,None,None]*w[None,:,None]*w[None,None,:]
def boxmass(m): return np.sum((m.rho_b(X,Y,Z)+mwfit.nfw_rho(np.sqrt(X*X+Y*Y+Z*Z)+1e-3,m.Mh,m.rs))*W)*dV
def res(p):
    m=mk(p); Sb,rb,rdm=m.local(); rdm=mwfit.nfw_rho(R0,m.Mh,m.rs)/1e9
    zz=np.linspace(-3,3,3001); St=np.trapezoid(mn_rho(R0,zz,m.Mt,m.at,m.bt),zz)/1e6
    return [(m.vc(8.2)-232)/2,(m.vc(12)-225.5)/2,(m.vc(20)-212)/3,(Sb-43.8)/2,(rb-0.084)/0.004,(rdm-0.012)/0.0015,(St/(Sb-13.7)-0.12)/0.03,(boxmass(m)/1e10-1.85)/0.1,
            (m.Mr(100)/1e11-5.5)/0.6]
p0=[5,3.6,0.25,0.65,1.0,30,0.55]
r=least_squares(res,p0,bounds=([1,1,0.1,0.1,0.1,5,0.2],[10,9,0.6,3,5,100,2]))
print(np.round(r.x,3), np.round(res(r.x),2))
m=mk(r.x); report(m); print('box %.2e  rhoDM %.4f  M<39.5 %.2e M<100 %.2e M<200 %.2e'%(boxmass(m),mwfit.nfw_rho(R0,m.Mh,m.rs)/1e9,m.Mr(39.5),m.Mr(100),m.Mr(200)))
json.dump(list(r.x),open('p5.json','w'))
