import numpy as np, json, sys
from scipy import ndimage as ndi
from newproc import field, P
from band import bands
from bub import cav
P2=json.loads(sys.argv[1]) if len(sys.argv)>1 else {}
Q=dict(P); Q.update(P2)
zc=np.arange(41)*20-400
allr=[]
for k,(x0,y0) in enumerate(((246,0),(300,500),(150,-700))):
    r=field(Q,x0,y0); r=ndi.gaussian_filter(r,1.0,mode='nearest')
    m=r[np.abs(zc)<=60].mean(); r=r/m   # mean 1 in midplane
    b,s=bands(np.pad(r,((0,0),(0,0),(0,0))),np.abs(zc)<=40,half=75)
    allr.append(b)
    if k==0:
        L=np.log(np.maximum(r[np.abs(zc)<=60],0.05/1.0)); print('sdln(|z|<60) %.2f'%L.std(), end=' ')
        cav(r,np.abs(zc)<=100,75,0.1,'p'); cav(r,np.abs(zc)<=100,75,0.2,'p')
print('bands', np.round(np.mean(allr,axis=0),3), ' real [0.01 0.049 0.14 0.243 0.492]')
