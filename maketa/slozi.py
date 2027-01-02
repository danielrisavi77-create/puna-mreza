# Slaže rendere u listove i webp slike za stranicu: python3 slozi.py <mapa dresova> <mapa scene> ../docs/m
import sys,os,json,random
from PIL import Image,ImageFilter,ImageDraw,ImageChops
import numpy as np
IG,SC,OUT=sys.argv[1:4];os.makedirs(OUT,exist_ok=True);D=os.path.dirname(os.path.abspath(__file__));K=[int(k) for k in json.load(open(D+'/../alati/klubovi.json'))]
o=lambda m,f:Image.open(f'{m}/{f}.png').convert('RGBA')
def spremi(i,n,q=82): i.save(f'{OUT}/{n}.webp',quality=q,method=6,alpha_quality=88);print(n,i.size,os.path.getsize(f'{OUT}/{n}.webp')//1024,'KB')
def obrezi(i,p=3): b=i.split()[3].point(lambda v:255 if v>24 else 0).getbbox();return i.crop((max(0,b[0]-p),max(0,b[1]-p),b[2]+p,b[3]+p))
for e in 'srn':
    g=Image.new('RGBA',(264*7,290*6))
    for i,k in enumerate(K): g.paste(o(IG,f'd-{e}-{k}').resize((264,290),Image.LANCZOS),(i%7*264,i//7*290))
    spremi(g,'dres-'+e,82)
i=o(SC,'polica');a=i.split()[3].getbbox();spremi(i.crop((0,a[1],1200,a[3])),'polica')
spremi(o(SC,'medalje').resize((960,240),Image.LANCZOS),'medalje',86);pk=o(SC,'paketic');spremi(pk.crop(pk.split()[3].getbbox()),'paketic',84)
z=o(SC,'znacke');spremi(z.resize((z.width*3//5,z.height*3//5),Image.LANCZOS),'znacke',86)
for n in('folija-z','folija-s'): spremi(o(SC,n).convert('RGB').resize((250,326),Image.LANCZOS),n,80)
for n,w,q in(('noc-m',1080,74),('noc-s',1920,76),('noc-t',1800,72)):   # noćna utakmica, uz završnu obradu; m i s su prvi kadar petlje iz film.py
    if not os.path.exists(f'{SC}/{n}.png') and not os.path.isdir(f'{SC}/{n}'): print('nema',n);continue
    os.system(f'{sys.executable} {D}/film.py {SC}/{n} {n[-1]} x 0 0 /tmp/{n}.png' if n!='noc-t' else f'{sys.executable} {D}/zavrsi.py {SC}/{n}.png /tmp/{n}.png');i=Image.open(f'/tmp/{n}.png').convert('RGB');spremi(i.resize((w,round(i.height*w/i.width)),Image.LANCZOS),'tribina' if n=='noc-t' else n,q)
def plocica(i,m):   # pretapanje rubova da se slika može ponavljati
    a=np.asarray(i.convert('RGB')).astype('f4');h,w=a.shape[:2];r=np.roll(a,(h//2,w//2),(0,1));y=np.abs(np.linspace(-1,1,h))[:,None];x=np.abs(np.linspace(-1,1,w))[None];k=np.clip((np.maximum(x,y)-(1-m))/m,0,1);k=(k*k*(3-2*k))[...,None];b=a*(1-k)+r*k;return b
def poravnaj(b,s=90):  # makni velike svjetlosne razlike
    im=Image.fromarray(b.clip(0,255).astype('u1'));bl=np.asarray(im.filter(ImageFilter.GaussianBlur(s))).astype('f4');return Image.fromarray((b-bl+b.mean((0,1))).clip(0,255).astype('u1'))
tr=o(SC,'trava');spremi(poravnaj(plocica(tr,.22)).resize((720,720),Image.LANCZOS),'trava',74)
spremi(poravnaj(plocica(o(SC,'beton'),.25)),'beton',72)
# polje iscrtano kredom: bijele vlati kroz neravnu masku pravokutnika
b=tr.convert('L').resize((640,640),Image.LANCZOS).crop((100,100,420,516));b=Image.merge('RGB',[b.point(lambda v,k=k:min(255,int(120+v*k))) for k in(1.15,1.13,1.0)]);R=np.random.default_rng(3);S=4;m=Image.new('L',(320,416),0);d=ImageDraw.Draw(m);d.rectangle((14,14,305,401),outline=255,width=19);d.rectangle((142,202,178,213),fill=235);d.rectangle((154,190,166,225),fill=235)
sum_=lambda c:np.asarray(Image.fromarray((R.random((416//c+2,320//c+2))*255).astype('u1')).resize((320,416),Image.BICUBIC)).astype('f4')/255
a=np.asarray(m.filter(ImageFilter.GaussianBlur(5))).astype('f4')/255;l=np.asarray(b.convert('L')).astype('f4')/255;a=np.clip((a+(sum_(5)-.5)*.5+(sum_(2)-.5)*.45+(sum_(34)-.5)*.5+(l-.55)*.9-.42)*4.2,0,1)*np.clip(np.asarray(m.filter(ImageFilter.GaussianBlur(9))).astype('f4')/70,0,1)
c=np.asarray(b).astype('f4');c=c*.55+np.array([246,244,232])*.45;spremi(Image.fromarray(np.dstack([c,a*255]).clip(0,255).astype('u1'),'RGBA'),'polje',84)

for n in('svlacionica','vitrina','tunel'):   # zaglavlja ekrana iz mjesta.py
    f=f'{SC}/../mj/{n}.png'
    if os.path.exists(f): Image.open(f).convert('RGB').save(f'{IZ}/{n}.webp',quality=78,method=6)
