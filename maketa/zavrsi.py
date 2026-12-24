# Završna obrada noćne slike: izmaglica oko reflektora, odsjaj, zrno. python3 zavrsi.py ulaz.png izlaz.png
import sys,cv2,numpy as np
a=cv2.imread(sys.argv[1]).astype(np.float32)/255;h,w=a.shape[:2];m=cv2.resize(a,(w//4,h//4),interpolation=cv2.INTER_AREA)
sj=np.clip(m-.82,0,1)*3.2;gl=sum(cv2.GaussianBlur(sj,(0,0),w/4*k)*q for k,q in((.008,.5),(.03,1.1),(.10,2.2)))
yy=np.linspace(0,1,h)[:,None];L=m.mean(2);ob=cv2.GaussianBlur(np.where(L[...,None]>.9,m,0).astype(np.float32),(0,0),w/4*.22)
r=np.random.RandomState(3);n=np.zeros((h//4,w//4),np.float32)
for k in(5,11,23): n+=cv2.resize(r.rand(k,k*2).astype(np.float32),(w//4,h//4),interpolation=cv2.INTER_CUBIC)/3
dim=(np.exp(-((np.linspace(0,1,h//4)[:,None]-.30)/.17)**2)*(.18+.7*n))[...,None]*np.array([.115,.095,.075],np.float32)
G=cv2.resize(np.float32(gl*np.array([1.0,.95,.9])+ob*2.0+dim),(w,h),interpolation=cv2.INTER_CUBIC);G=np.clip(G,0,None)
o=1-(1-np.clip(a,0,1))*(1-np.clip(G,0,1));x=np.linspace(-1,1,w)[None];o*=(1-.28*np.clip(x**2*.8+((yy-.5)*2)**2*.5-.25,0,1))[...,None]
o+=cv2.GaussianBlur(r.normal(0,.017,(h,w,1)).astype(np.float32),(0,0),.6)[...,None]*1.3;cv2.imwrite(sys.argv[2],np.clip(o*255,0,255).astype(np.uint8))
