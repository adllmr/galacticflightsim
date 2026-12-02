import numpy as np
from scipy.optimize import least_squares
# MW luminous density vertical profile at the Sun (thin + thick MN discs), relative to the midplane
def mn_rho(R,z,M,a,b):
    zb=np.sqrt(z*z+b*b); s=a+zb
    return b*b*M*(a*R*R+(a+3*zb)*s*s)/((R*R+s*s)**2.5*zb**3)
R0=8.2
def rho(Rkpc,zkpc): return mn_rho(Rkpc,zkpc,5.5,3.2,0.25)+mn_rho(Rkpc,zkpc,0.65,2.0,0.8)
r0=rho(R0,0)
# number of stars of bin density phi (per pc^3 at the Sun's midplane) inside distance d (pc), via shells
def Nin(phi,d,ns=200):
    # integrate over sphere using radial shells and cos(theta) for z; include R variation
    r=np.linspace(0,d,ns+1)[1:]-d/ns/2; mu=np.linspace(-1,1,41)[1:]-1/40; ph=np.linspace(0,2*np.pi,12,endpoint=False)
    tot=0
    for ri in r:
        z=ri*mu/1000; s=np.sqrt(1-mu*mu)*ri/1000
        acc=0
        for p in ph:
            R=np.sqrt((R0+s*np.cos(p))**2+(s*np.sin(p))**2)
            acc+=np.mean(rho(R,z))/r0
        tot+=acc/len(ph)*4*np.pi*ri*ri*(d/ns)
    return phi*tot
Ms=np.arange(-6,13)
mlim=np.array([1,2,3,4,5,6,6.5,7])
target=np.array([14,52,185,550,1720,5173,9116,16064])
# precompute geometry factor G[b][m] = Nin(1, d(M_b,m))
G=np.array([[Nin(1,min(10**((m-M+5)/5),5000)) for m in mlim] for M in Ms])
np.save('G.npy',G)
# luminosity function knots (log10 phi per mag) at M = -6,-3,0,2,4,6,9,12; interpolate
knM=np.array([-6,-3,-1,1,3,5,8,12])
faint=np.array([-2.7,-2.2,-2.0])   # fix faint end ~ (M=5,8,12) from RECONS-like densities
def phis(p):
    k=np.concatenate([p,faint]); return 10**np.interp(Ms,knM,k)
def res(p):
    N=phis(p)@G
    return np.log(N/target)
p0=np.array([-7,-5.5,-4.5,-3.6,-3.0])
r=least_squares(res,p0)
print('knots',np.round(r.x,2),'resid %',np.round((np.exp(res(r.x))-1)*100,1))
ph=phis(r.x)
print('log phi by M:',dict(zip(Ms.tolist(),np.round(np.log10(ph),2).tolist())))
print('counts model',np.round(ph@G).astype(int),'target',target)
print('per-bin contribution to N(<6.5):',dict(zip(Ms.tolist(),np.round(ph*G[:,6]).astype(int).tolist())))
print('d(6.5) by M pc:',dict(zip(Ms.tolist(),np.round(10**((6.5-Ms+5)/5)).astype(int).tolist())))
np.save('phi.npy',ph)
