# Završna obrada noćne slike: magla po dubini, snopovi reflektora, odsjaj, zrno. python3 zavrsi.py ulaz.png izlaz.png [t]
import sys,os,json,math,cv2,numpy as np
def dubina(f):
    import OpenEXR
    with OpenEXR.File(f) as e:
        for p in e.parts:
            for n,c in p.channels.items():
                if n.split('.')[-1] in('Z','V','X') and ('Depth' in n or n=='Z'): a=c.pixels;return (a[...,0] if a.ndim==3 else a).astype(np.float32)
    raise SystemExit('nema dubine u '+f)
def sum2(w,h,sk,sj,t=0):
    """glatki šum koji se u petlji t 0..1 pomiče vodoravno i vraća na početak"""
    r=np.random.RandomState(sj);o=np.zeros((h,w),np.float32)
    for k,q in((sk,1),(sk*2,.5),(sk*4,.25)):
        a=r.rand(max(2,int(k*h/w)+2),k).astype(np.float32);c=max(2,round(w/k));b=cv2.resize(np.hstack([a[:,-2:],a,a[:,:2]]),(c*(k+4),h),interpolation=cv2.INTER_CUBIC)[:,2*c:(k+2)*c];b=cv2.resize(b,(w,h));d=int(t*w)%w;c=np.roll(b,-d,1);o+=c*q
    return o/1.75
def obradi(a,Z,L,t=0.,magla=1.,snop=1.,sjaj=1.,zrno=1.):
    """a: BGR 0..1, Z: udaljenost u metrima, L: položaji lampi na slici (x,y od dna)"""
    h,w=a.shape[:2];q=4;v=np.clip((a[...,1]-np.maximum(a[...,0],a[...,2]))*2.2,0,1)[...,None]*.26;a=a*(1-v)+(a.mean(2,keepdims=True)*np.array([.80,1.02,.94],np.float32))*v;m=cv2.resize(a,(w//q,h//q),interpolation=cv2.INTER_AREA);hh,ww=m.shape[:2];Zm=cv2.resize(np.minimum(Z,160),(ww,hh),interpolation=cv2.INTER_AREA);G=np.zeros_like(m);Y,X=np.mgrid[0:hh,0:ww].astype(np.float32)
    sj=np.clip(m-.80,0,1)*3.4
    for s,k in((.008,.5),(.03,1.1),(.10,2.4)): G+=cv2.GaussianBlur(sj,(0,0),ww*s)*k*sjaj
    hl=np.array([1.0,.93,.84],np.float32)
    n=sum2(ww,hh,5,3,t);n2=sum2(ww,hh,9,8,-t)
    if magla:
        dal=1-np.exp(-np.maximum(Zm-14,0)/95);vis=np.exp(-((Y/hh-.40)/.26)**2);G+=(dal*(.16+.44*np.clip(n*1.6-.35,0,1))*vis)[...,None]*np.array([.62,.55,.46],np.float32)*.62*magla
    for i,(x,y,_) in enumerate(L):
        lx,ly=x*ww,(1-y)*hh;dx,dy=X-lx,Y-ly;r=np.hypot(dx,dy)+1e-3;G+=(np.exp(-r/(ww*.05))*.55+np.exp(-r/(ww*.20))*.26)[...,None]*hl*sjaj
        if snop:
            cilj=math.atan2(hh*.62-ly,ww*.5-lx);ku=np.arctan2(dy,dx)-cilj;ku=(ku+math.pi)%(2*math.pi)-math.pi
            zr=sum(np.exp(-((ku-c)/s)**2)*k for c,s,k in((-.34,.05,.55),(-.12,.07,.9),(.10,.06,.75),(.33,.05,.5)))+np.exp(-(ku/.55)**2)*.35
            G+=(zr*np.exp(-r/(ww*.42))*np.clip(r/(ww*.03),0,1)*(.35+1.1*np.clip(n2*1.5-.3,0,1))*np.clip((Zm-15)/12,0,1))[...,None]*hl*.30*snop
    G=cv2.resize(np.clip(G,0,None).astype(np.float32),(w,h),interpolation=cv2.INTER_CUBIC);o=1-(1-np.clip(a,0,1))*(1-np.clip(G,0,1))
    x=np.linspace(-1,1,w)[None];y=np.linspace(-1,1,h)[:,None];o*=(1-.30*np.clip(x**2*.8+y**2*.5-.25,0,1))[...,None]
    o=np.clip(o,0,1);o=o+(o*o*(3-2*o)-o)*.22
    if zrno: r=np.random.RandomState(3+int(t*997));o+=cv2.GaussianBlur(r.normal(0,.013,(h,w)).astype(np.float32),(0,0),.6)[...,None]*zrno
    return np.clip(o,0,1)
if __name__=='__main__':
    f=sys.argv[1];a=cv2.imread(f).astype(np.float32)/255;b=f[:-4]
    if os.path.exists(b+'.exr'): Z=dubina(b+'.exr');L=json.load(open(b+'.json'))
    else: Z=np.full(a.shape[:2],10,np.float32);L=[]
    cv2.imwrite(sys.argv[2],(obradi(a,Z,L)*255).astype(np.uint8))
