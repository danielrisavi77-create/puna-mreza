# Slaže kadrove iz pokret.py u petlju: magla koja klizi, dim, bljeskovi. python3 film.py <mapa> <m|s|r> <izlaz.mp4> [crf] [kadar_za_sliku izlaz.png]
import os,sys,json,subprocess,cv2,numpy as np
from zavrsi import obradi,dubina,sum2
FPS=24;NK=16;T=96
GR={'m':.46,'s':.60,'r':.46}
def ucitaj(M,V):
    I=lambda f:cv2.imread(f'{M}/{f}.png').astype(np.float32)/255;p=I('pod');h,w=p.shape[:2];Z=dubina(M+'/pod.exr');L=json.load(open(M+'/pod.json'))
    g=int(h*(1-GR[V]));m=np.zeros((h,1,1),np.float32);m[g+4:]=1;q=h//40;m[g+4:g+4+q,0,0]=np.linspace(0,1,q);K=[p*(1-m)+I(f'k{i:02d}')*m for i in range(NK)] if os.path.exists(M+'/k15.png') else [p]*NK;return p,K,Z,L
def dodaci(w,h,L,V):
    """bljeskovi i dim samo na dalekoj tribini: između lampi, ispod krova"""
    R=np.random.RandomState(4);x0,x1=L[0][0],L[1][0];yl=1-L[0][1];sz=(x1-x0);y0=yl+sz*w/h*.185;y1=y0+sz*w/h*.085
    B=[(int((x0+sz*R.uniform(.12,.90))*w),int(R.uniform(y0,y1)*h),R.randint(0,T),R.uniform(.5,1)) for _ in range(26)];return x0,sz,y0,y1,B
def kadar(a,Z,L,D,i,magla=1,snop=1,sjaj=1,zrno=0,dod=1):
    h,w=a.shape[:2];a=a.copy();x0,sz,y0,y1,B=D;t=i/T
    if dod:
        q=4;hh,ww=h//q,w//q;Y,X=np.mgrid[0:hh,0:ww].astype(np.float32);far=cv2.resize((Z>60).astype(np.float32),(ww,hh),interpolation=cv2.INTER_AREA)
        for cx,bo,sj in((x0+sz*.30,(.30,.30,.95),1),(x0+sz*.70,(.95,.55,.30),2)):   # dvije baklje s dimom
            by=y1*hh-hh*.004;dy=(by-Y)/(ww*.17);sr=cx*ww+np.maximum(dy,0)**1.4*ww*.05*(1 if sj==1 else -1);sir=ww*(.008+.045*np.clip(dy,0,2));n=np.zeros_like(X)
            for k in range(2):   # dva sloja šuma koji se dižu i pretapaju da petlja nema šava
                u=(t*2+k/2)%1;n+=np.roll(sum2(ww,hh,22,20+sj,0),-int(u*hh*.10),0)*(1-abs(2*u-1))
            d=np.exp(-((X-sr)/sir)**2)*(dy>0)*np.exp(-np.maximum(dy,0)*.8)*np.clip(n*2.4-.55,0,1)*np.maximum(far,Y<by-ww*.03);d=cv2.resize(cv2.GaussianBlur(d.astype(np.float32),(0,0),1.2),(w,h),interpolation=cv2.INTER_CUBIC)[...,None];d=np.clip(d,0,1);a=a*(1-d*.55)+np.array(bo,np.float32)*.62*d
            tr=.8+.2*np.sin(2*np.pi*(t*11+sj*.3));r=np.hypot(X-cx*ww,Y-by);G=cv2.resize(((np.exp(-r/(ww*.006))*1.5+np.exp(-r/(ww*.03))*.35)*far*tr).astype(np.float32),(w,h),interpolation=cv2.INTER_CUBIC)[...,None];a=a+G*np.array(bo,np.float32)
        for x,y,f,j in B:
            k=(i-f)%T
            if k<3: r=w/260*(1+.4*j);s=int(r*7);yy,xx=np.mgrid[-s:s+1,-s:s+1];g=(np.exp(-(xx**2+yy**2)/(2*r*r*.35))*1.6+np.exp(-np.hypot(xx,yy)/(r*1.3))*.4)*j*(1,.55,.2)[k];Y0,X0=y-s,x-s;a[Y0:Y0+2*s+1,X0:X0+2*s+1]+=g[...,None].astype(np.float32)
    return obradi(np.clip(a,0,1.0),Z,L,t,magla,snop,sjaj,zrno)
class Izlaz:
    def __init__(s,f,w,h,crf=25,fps=FPS): s.p=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{w}x{h}','-r',str(fps),'-i','-','-an','-c:v','libx264','-preset','veryslow','-crf',str(crf),'-pix_fmt','yuv420p','-tune','film','-aq-mode','3','-movflags','+faststart',f],stdin=subprocess.PIPE)
    def daj(s,o): s.p.stdin.write(cv2.cvtColor((o*255+.5).astype(np.uint8),cv2.COLOR_BGR2RGB).tobytes())
    def kraj(s): s.p.stdin.close();assert s.p.wait()==0
if __name__=='__main__':
    M,V,O=sys.argv[1:4];p,K,Z,L=ucitaj(M,V);h,w=p.shape[:2];h2,w2=h//2*2,w//2*2;D=dodaci(w,h,L,V)
    if len(sys.argv)>5: cv2.imwrite(sys.argv[6],(kadar(K[int(sys.argv[5])%NK],Z,L,D,int(sys.argv[5]))*255).astype(np.uint8));sys.exit()
    z=Izlaz(O,w2,h2,sys.argv[4] if len(sys.argv)>4 else 25)
    for i in range(T): z.daj(kadar(K[i%NK],Z,L,D,i)[:h2,:w2])
    z.kraj()
