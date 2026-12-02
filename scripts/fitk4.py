import numpy as np, json
from scipy.optimize import least_squares
C=np.array(json.load(open('C.json'))); Ms=np.arange(-6,13)
H=np.load('../hyg/H.npy').astype(float)
edges=-0.35+0.15*np.arange(17); cen=0.5*(edges[1:]+edges[:-1])
cls=np.digitize(cen,[-0.02,0.30,0.58,0.81,1.40])        # B A F G K M classes 0..5
F=np.zeros((19,6))
for b in range(19):
    h=H[b]; 
    if h.sum()==0: # faint MS: K/M
        F[b,4 if Ms[b]<9 else 5]=1; continue
    for k in range(16): F[b,cls[k]]+=h[k]/h.sum()
real_mix=np.array([16.9,21.8,13.1,4.4,30.8,13.1])/100
tgt=np.array([14,52,185,550,1720,5173,9116,16064]); cols=[1,2,3,4,5,6,7,8]
def res(p,wc):
    k=10**p; N=k@C[:,cols]; vis=k*C[:,7]; mix=vis@F/vis.sum()
    return np.concatenate([np.log(N/tgt)/0.025, (mix-real_mix)/wc, p/1.0, np.diff(p,2)/0.15, p[Ms>=7]/0.05])
for wc in [0.015]:
    r=least_squares(lambda p:res(p,wc),np.zeros(19),bounds=(-1.5,1.5)); k=10**r.x; vis=k*C[:,7]
    print('wc',wc,'counts',np.round(k@C).astype(int).tolist())
    print('  mix %',np.round(vis@F/vis.sum()*100,1).tolist(),' real',(real_mix*100).tolist())
    print('  visible per bin',np.round(vis).astype(int).tolist()); print('  logk',np.round(r.x,2).tolist())
    json.dump(r.x.tolist(),open(f'logk_mix{wc}.json','w'))
k0=np.ones(19); vis=C[:,7]; print('current mix %',np.round(vis@F/vis.sum()*100,1).tolist())
