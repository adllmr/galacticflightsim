import numpy as np
H=np.load('../hyg/H.npy').astype(float); Ms=np.arange(-6,13); N=H.sum(1)
young=np.load('young.npy')
def mn_rho(R,z,M,a,b):
    zb=np.sqrt(z*z+b*b); s=a+zb
    return b*b*M*(a*R*R+(a+3*zb)*s*s)/((R*R+s*s)**2.5*zb**3)
R0=8.2
n0=mn_rho(R0,0,5.5,3.2,0.25)+mn_rho(R0,0,0.65,2.0,0.8)
def rho_old(R,z): return (mn_rho(R,z,5.5,3.2,0.25)+mn_rho(R,z,0.65,2.0,0.8))/n0
def rho_young(R,z): return mn_rho(R,0,5.5,3.2,0.25)/mn_rho(R0,0,5.5,3.2,0.25)*np.exp(-np.abs(z)/0.1)
def ext(r,mu,a0,h):   # mag; r in pc
    z=np.abs(r*mu)+1e-9
    return a0*np.where(z<1e-3*h, r/1000, (r/1000)*(h/z)*(1-np.exp(-z/h)))
# grid
rs=np.geomspace(1,5000,400); dr=np.gradient(rs); mus=np.linspace(-1,1,121)[1:]-1/120; phs=np.linspace(0,2*np.pi,8,endpoint=False)
RR=np.array([[np.mean(np.hypot(R0+(r/1000)*np.sqrt(1-mu*mu)*np.cos(phs),(r/1000)*np.sqrt(1-mu*mu)*np.sin(phs))) for mu in mus] for r in rs])
ZZ=np.array([[r*mu/1000 for mu in mus] for r in rs])
def counts(lp,a0,h=100,mlims=(1,2,3,4,5,6,6.5)):
    A=np.array([[ext(r,mu,a0,h) for mu in mus] for r in rs])
    vol=(4*np.pi*rs**2*dr)[:,None]/len(mus)
    out=np.zeros((len(Ms),len(mlims)))
    for b,M in enumerate(Ms):
        dens=10**lp[b]*(young[b]*rho_young(RR,ZZ)+(1-young[b])*rho_old(RR,ZZ))*vol
        for dm in np.linspace(-0.45,0.45,5):
            m=(M+dm)+5*np.log10(rs/10)[:,None]+A
            for j,ml in enumerate(mlims): out[b,j]+=(dens*(m<ml)).sum()/5
    return out
lp=np.load('lp3.npy').copy()
target=np.array([14,52,185,550,1720,5173,9116])
for a0 in [0.0,0.7,1.0]:
    l=lp.copy()
    for it in range(3):
        c=counts(l,a0)
        for b in range(len(Ms)):
            if N[b]>=5: l[b]+=np.log10(N[b]/max(c[b,6],1e-9))
    # bright-end smoothing as before
    sel=(Ms<=-2); w=np.sqrt(N[sel]); A_=np.vstack([Ms[sel],np.ones(sel.sum())]).T
    co=np.linalg.lstsq(A_*w[:,None],l[sel]*w,rcond=None)[0]; l[sel]=co[0]*Ms[sel]+co[1]
    c=counts(l,a0)
    print('a0',a0,'cum counts',np.round(c.sum(0)).astype(int).tolist(),'target',target.tolist())
    np.save(f'lp_a{a0}.npy',l); print('  logphi',np.round(l,2).tolist())
