import numpy as np,sys
from scipy import ndimage as ndi
from dcube import load
def cav(r, zsel, half, thr, label=''):
    c=r.shape[1]//2; sub=r[zsel, c-half:c+half, c-half:c+half]
    mean=sub[np.abs(np.arange(sub.shape[0])-sub.shape[0]//2)<=3].mean()
    m=sub<thr*mean
    lab,n=ndi.label(m)
    sizes=ndi.sum(m,lab,range(1,n+1))
    vol=sizes*20**3; d=(6*vol/np.pi)**(1/3)
    big=np.argsort(-sizes)
    vf=m.mean()
    # walls: shell within 2 cells outside cavities of d>=80
    keep=np.isin(lab, 1+np.where(d>=80)[0])
    sh=ndi.binary_dilation(keep,iterations=2)&~keep
    sh2=ndi.binary_dilation(keep,iterations=5)&~ndi.binary_dilation(keep,iterations=3)
    print(label,'thr',thr,'mean %.2f'%mean,'n',n,'volfrac %.3f'%vf,'d>=80:',(d>=80).sum(),'d>=150:',(d>=150).sum(),'d>=300:',(d>=300).sum(),
          'largest d', np.round(np.sort(d)[::-1][:6]).astype(int), 'wall/mean %.2f'%(sub[sh].mean()/mean), 'beyond %.2f'%(sub[sh2].mean()/mean), 'vf(d>=80) %.3f'%(keep.mean()))
if __name__=='__main__':
    zc=np.arange(41)*20-400
    r=load()['near']['rho']
    for thr in (0.1,0.2,0.3):
        cav(r,np.abs(zc+20)<=100,75,thr,'real')
    for f in sys.argv[1:]:
        p=np.load(f)
        for thr in (0.1,0.2,0.3): cav(p,np.abs(zc)<=100,75,thr,f)
