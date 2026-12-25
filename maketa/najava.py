# Najavni video 1080x1920: isti stadion, sloj po sloj. python3 najava.py <mapa slojeva> <slika prazne mreže> <izlaz.mp4> [sekunda slika.png]
import sys,os,math,wave,subprocess,cv2,numpy as np
from PIL import Image,ImageDraw,ImageFont
from film import ucitaj,kadar,dodaci,Izlaz,NK
M,EK,O=sys.argv[1:4];W,H=1080,1920;F='/home/claude/render/f/';TR=17.0;FPS=24
p,K,Z,L=ucitaj(M,'r');h,w=p.shape[:2];D=dodaci(w,h,L,'r')
v=lambda a:cv2.resize((np.clip(a,0,1)*255).astype(np.uint8),(W,H),interpolation=cv2.INTER_LANCZOS4)
I=lambda n:cv2.resize(cv2.imread(f'{M}/{n}.png'),(W,H),interpolation=cv2.INTER_LANCZOS4)
S=[(0,'Prvo samo oblik.',I('1-glina')),(1.6,'Onda boja i trava.',I('2-boje')),(3.2,'Upalimo reflektore.',I('3-svjetla')),(4.9,'Svjetlo na navijačima.',v(K[0])),(6.4,'Magla.',v(kadar(K[0],Z,L,D,0,dod=0)))]
def tekst(t,vel,font='SofiaXC',boja=(255,255,255),sir=960,red=.98,sjena=.6):
    f=ImageFont.truetype(F+next(q for q in os.listdir(F) if font in q),vel)
    if font=='SofiaXC':
        try: f.set_variation_by_axes([900])
        except Exception: pass
    R=[];l=''
    for r in t.split(' '):
        n=(l+' '+r).strip()
        if f.getlength(n)>sir and l: R.append(l);l=r
        else: l=n
    R.append(l);im=Image.new('RGBA',(W,int(vel*red*len(R)+vel*.5)));d=ImageDraw.Draw(im)
    for i,r in enumerate(R): d.text((W/2,vel*.1+i*vel*red),r,font=f,fill=boja,anchor='ma')
    a=np.asarray(im).astype(np.float32);al=a[...,3:]/255;sj=cv2.GaussianBlur(al,(0,0),14)[...,None]*sjena;return a[...,2::-1].copy(),al,sj
def stavi(o,T,y,k=1.):
    if k<=0: return
    c,al,sj=T;y=int(y);hh=c.shape[0];q=o[y:y+hh].astype(np.float32);q=q*(1-sj*k);o[y:y+hh]=(q*(1-al*k)+c*al*k).astype(np.uint8)
KT=[tekst(s[1],136,boja=(20,30,48) if i<2 else (255,)*3,sjena=0 if i<2 else .6) for i,s in enumerate(S)];NAV=tekst('Pa puna tribina.',136);LOGO=tekst('Puna mreža',232);UP=tekst('Igrao za Hajduk, rođen u Zagrebu. Tko?',122);UP2=tekst('Igrao za Rijeku i u Francuskoj?',122);ZN=tekst('Znaš li svih devet?',168);AD=tekst('puna-mreza.vercel.app',104,boja=(255,214,92))
ek=cv2.imread(EK);ek=cv2.resize(ek,(W,round(ek.shape[0]*W/ek.shape[1])),interpolation=cv2.INTER_AREA)
lag=lambda x:np.clip(x,0,1)**2*(3-2*np.clip(x,0,1));POK,IGRA,KRAJ=8.0,11.4,15.0;kes={}
def zivo(i):
    if i not in kes: kes.clear();kes[i]=v(kadar(K[i%NK],Z,L,D,i%96))
    return kes[i]
def slika(t):
    i=int(round(t*FPS))
    if t<IGRA:
        if t>=POK: o=zivo(i-int(POK*FPS)).copy()
        else:
            j=max(k for k,s in enumerate(S) if s[0]<=t+1e-6);o=S[j][2].copy();d=t-S[j][0]
            if j==2:
                if d<.42: o=cv2.addWeighted(o,(.15,.9,.25,.6,1)[min(4,int(d/.085))],S[1][2],.10,0)   # reflektori se pale uz treptaj
            elif j and d<.45:
                x=int(lag(d/.45)*W);q=S[j-1][2];o[:,x:]=q[:,x:];a,c=max(0,x-60),min(W,x+8);o[:,a:c]=cv2.add(o[:,a:c],(np.linspace(0,150,60+8)[-(c-a):][None,:,None]*np.ones((H,1,3))).astype(np.uint8))
        z=1+.055*t/IGRA;o=cv2.warpAffine(o,np.float32([[z,0,W/2*(1-z)],[0,z,H*.62*(1-z)]]),(W,H),flags=cv2.INTER_LINEAR)
        if t<POK: stavi(o,KT[j],250,1 if t<.05 else lag((t-S[j][0])/.18+.0)*(1 if j==0 else 1))
        elif t<9.3: stavi(o,NAV,250,lag((t-POK)/.18))
        else: stavi(o,LOGO,235,lag((t-9.3)/.2))
        return o
    d=t-IGRA;o=np.zeros((H,W,3),np.uint8);o[:]=(17,14,12);y0=430;e=ek[330:330+1490];o[y0:y0+e.shape[0]]=e[:H-y0]
    if t<KRAJ:
        T,(cx,cy)=((UP,(0,0)) if d<1.8 else (UP2,(1,2)));A=d if d<1.8 else d-1.8;x=237+cx*277;y=y0+(618-330)+cy*358;j=.5+.5*math.sin(A*2*math.pi*1.5);cv2.rectangle(o,(x,y),(x+250,y+330),(92,214,255),int(8+6*j),cv2.LINE_AA);stavi(o,T,95,lag(A/.2))
    else: o=cv2.addWeighted(o,.20,np.zeros_like(o),0,0);A=t-KRAJ;stavi(o,ZN,760,lag(A/.2));stavi(o,AD,1130,lag((A-.35)/.25))
    return o
def zvuk(f):
    sr=44100;n=int(TR*sr);t=np.arange(n)/sr;R=np.random.RandomState(1);a=np.zeros(n)
    def pojas(x,lo,hi): X=np.fft.rfft(x);q=np.fft.rfftfreq(len(x),1/sr);return np.fft.irfft(X*np.exp(-(np.maximum(0,lo-q)/(lo*.3))**2)*np.exp(-(np.maximum(0,q-hi)/(hi*.4))**2),len(x))
    pub=pojas(R.randn(n),280,1500);pub/=np.abs(pub).max();gl=np.interp(t,[0,3,3.4,7.8,8.2,11.2,11.8,15,15.3,16.2,TR],[.03,.06,.16,.22,.85,.75,.30,.30,.7,.5,0]);a+=pub*gl*(1+.25*np.sin(2*np.pi*1.5*t))*.55
    def dod(x,u,j): k=int(u*sr);m=min(len(x),n-k);a[k:k+m]+=x[:m]*j
    q=np.arange(int(.35*sr))/sr;bub=np.sin(2*np.pi*(52*q+22*(1-np.exp(-q*28))/28*4))*np.exp(-q*11);plj=pojas(R.randn(int(.2*sr)),900,3800);plj=plj/np.abs(plj).max()*np.exp(-np.arange(len(plj))/sr*26)
    u=POK
    while u<TR-1.2: dod(bub,u,.75);dod(plj,u+1/3,.42);u+=2/3
    for s,_,_ in S: dod(bub,s,.55)
    sk=np.sin(2*np.pi*np.arange(int(.05*sr))/sr*100)*np.exp(-np.arange(int(.05*sr))/sr*60);[dod(sk,3.2+k*.085,.5) for k in range(4)]
    for s in(1.6,4.9,6.4): x=R.randn(int(.45*sr));x=pojas(x,600,5000);x/=np.abs(x).max();dod(x*np.sin(np.linspace(0,np.pi,len(x)))**2,s,.16)
    a=np.tanh(a*1.15)*.85;w_=wave.open(f,'wb');w_.setnchannels(1);w_.setsampwidth(2);w_.setframerate(sr);w_.writeframes((a*32767).astype('<i2').tobytes());w_.close()
if len(sys.argv)>5:
    for t,f in zip(sys.argv[4::2],sys.argv[5::2]): cv2.imwrite(f,slika(float(t)))
    sys.exit()
z=Izlaz('/tmp/nijemo.mp4',W,H,20)
for i in range(int(TR*FPS)): z.p.stdin.write(cv2.cvtColor(slika(i/FPS),cv2.COLOR_BGR2RGB).tobytes())
z.kraj();zvuk('/tmp/zvuk.wav');subprocess.check_call(['ffmpeg','-y','-loglevel','error','-i','/tmp/nijemo.mp4','-i','/tmp/zvuk.wav','-c:v','copy','-c:a','aac','-b:a','160k','-shortest','-movflags','+faststart',O])
