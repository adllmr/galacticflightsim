import numpy as np,sys
from dcube import load
from scipy import ndimage as ndi
def bands(r, zsl, half=75):  # r[z,y,x] 20pc; central (2*half+1)^2 cells
    c=r.shape[1]//2
    sub=r[zsl, c-half:c+half, c-half:c+half]
    L=np.log(np.maximum(sub,0.05)).mean(axis=0)  # midplane slab average of ln
    L=L-L.mean(); n=L.shape[0]
    w=np.outer(np.hanning(n),np.hanning(n)); F=np.abs(np.fft.fft2(L*w))**2/ (w**2).sum()
    k=np.hypot(*np.meshgrid(np.fft.fftfreq(n,20),np.fft.fftfreq(n,20)))
    out=[]
    for lo,hi in ((40,80),(80,160),(160,320),(320,640),(640,1500)):
        m=(k>1/hi)&(k<=1/lo); out.append(F[m].sum()/n/n)
    return np.array(out), L.std()
if __name__=='__main__':
  zc=np.arange(41)*20-400
  real=load()['near']['rho']
  b,s=bands(real,np.abs(zc+20)<=40); print('real  var/band',np.round(b,3),'sd',round(s,2))
  for f in sys.argv[1:]:
    r=np.load(f); b2,s2=bands(r,np.abs(zc)<=40); print(f,np.round(b2,3),'sd',round(s2,2),'ratio sd', np.round(np.sqrt(b/b2),2))
