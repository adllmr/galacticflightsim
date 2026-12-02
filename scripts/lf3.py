import numpy as np
H=np.load('../hyg/H.npy').astype(float)       # 19 bins (M=-6..12) x 16 colour classes, V<6.5 naked-eye stars
Ms=np.arange(-6,13)
def mn_rho(R,z,M,a,b):
    zb=np.sqrt(z*z+b*b); s=a+zb
    return b*b*M*(a*R*R+(a+3*zb)*s*s)/((R*R+s*s)**2.5*zb**3)
R0=8.2
def rho_old(R,z): return (mn_rho(R,z,5.5,3.2,0.25)+mn_rho(R,z,0.65,2.0,0.8))/(mn_rho(R0,0,5.5,3.2,0.25)+mn_rho(R0,0,0.65,2.0,0.8))
def rho_young(R,z): return mn_rho(R,0,5.5,3.2,0.25)/mn_rho(R0,0,5.5,3.2,0.25)*np.exp(-np.abs(z)/0.1)
def G(rho,d,ns=160):
    r=(np.arange(ns)+0.5)*d/ns; mu=np.linspace(-1,1,81)[1:]-1/80; ph=np.linspace(0,2*np.pi,16,endpoint=False)
    tot=0
    for ri in r:
        z=ri*mu/1000; s=np.sqrt(1-mu*mu)*ri/1000
        acc=np.mean([np.mean(rho(np.hypot(R0+s*np.cos(p),s*np.sin(p)),z)) for p in ph])
        tot+=acc*4*np.pi*ri*ri*(d/ns)
    return tot
# young = blue classes (B-V <= 0.4, k <= 4) of bins M < 3
young=np.array([H[b,:5].sum()/max(H[b].sum(),1) if Ms[b]<3 else 0 for b in range(19)])
N=H.sum(1)
old_logphi=np.array([-6.93,-6.72,-6.38,-6.01,-5.58,-5.09,-4.52,-4.08,-3.69,-3.28,-2.98,-2.8,-2.57,-2.38,-2.19,-2.14,-2.09,-2.04,-2.0])
phi=[]
for b,M in enumerate(Ms):
    # integrate the counts over the bin: stars uniform in M within +-0.5
    g=0
    for dm in np.linspace(-0.45,0.45,5):
        d=min(10**((6.5-(M+dm)+5)/5),4000)
        g+=(young[b]*G(rho_young,d)+(1-young[b])*G(rho_old,d))/5
    phi.append(N[b]/g if N[b]>=5 else np.nan)
phi=np.array(phi)
lp=np.log10(phi)
# faint end (few naked-eye stars): keep the local luminosity function
for b,M in enumerate(Ms):
    if not np.isfinite(lp[b]) or M>=6: lp[b]=old_logphi[b]
print('young fraction:',np.round(young,2).tolist())
print('log phi new:',np.round(lp,2).tolist())
print('log phi old:',old_logphi.tolist())
print('N HYG per bin:',N.astype(int).tolist())
np.save('lp3.npy',lp); np.save('young.npy',young)
# smoothed colour histograms for the app (counts), M>=7: none (use MS relation)
print('H rows:')
for b in range(19): print(Ms[b], H[b].astype(int).tolist())
# smooth the sparse bright end: weighted straight line in log phi over M = -6..-2
sel=(Ms<=-2); w=np.sqrt(N[sel]); A=np.vstack([Ms[sel],np.ones(sel.sum())]).T
coef=np.linalg.lstsq(A*w[:,None],lp[sel]*w,rcond=None)[0]
lp[sel]=coef[0]*Ms[sel]+coef[1]
print('smoothed log phi:',np.round(lp,2).tolist())
np.save('lp3.npy',lp)
