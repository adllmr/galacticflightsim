import numpy as np
from scipy.optimize import least_squares
G=np.load('G.npy'); Ms=np.arange(-6,13)
mlim=np.array([1,2,3,4,5,6,6.5,7]); target=np.array([14,52,185,550,1720,5173,9116,16064])
prior=np.interp(Ms,[-6,-5,-4,-3,-2,-1,0,1,2,3,4,5,8,12],[-7.5,-7.0,-6.4,-5.8,-5.2,-4.6,-4.0,-3.6,-3.3,-3.0,-2.8,-2.7,-2.2,-2.0])
def res(p):
    lp=prior+p
    N=(10**lp)@G
    return np.concatenate([np.log(N/target)/0.03, p/0.25, np.diff(p,2)/0.1])
r=least_squares(res,np.zeros(len(Ms)))
lp=prior+r.x; ph=10**lp
print('log phi:',dict(zip(Ms.tolist(),np.round(lp,2).tolist())))
print('counts',np.round(ph@G).astype(int),'target',target)
print('bins N(<6.5):',dict(zip(Ms.tolist(),np.round(ph*G[:,6]).astype(int).tolist())), 'total', int(round(ph@G[:,6])))
print('total stellar number density per pc3 (M<=12):', ph.sum().round(4))
