# Medalje i paketić sličica: python3 nagrade.py <izlaz> [uzorci]
from zajednicko import *
import sys,os
from PIL import Image,ImageDraw,ImageFont
import numpy as np
IZ=sys.argv[1];UZ=int(sys.argv[2]) if len(sys.argv)>2 else 64;K=os.path.dirname(os.path.abspath(__file__));F=os.environ.get('FONTOVI','/home/claude/render/f')
def svj(j=2.6):
    sunce((.5,.8,-.62),j,(1,.96,.9),6)
    for poz,e,v,b in(((-3,-4,3),160,2.5,(1,.95,.88)),((4,-3,-1),70,3,(.7,.82,1))):
        l=bpy.data.lights.new('F','AREA');l.energy=e;l.size=v;l.color=b;o=bpy.data.objects.new('F',l);bpy.context.collection.objects.link(o);o.location=poz;o.rotation_mode='QUATERNION';o.rotation_quaternion=(-o.location).to_track_quat('-Z','Y')
# četiri medalje u redu: brončana, srebrna, zlatna, zaključana
scena(1200,300,UZ,ton='Standard');kamera((0,-9,0),(0,0,0),orto=8);svj()
for i,(b,h) in enumerate((('#b06a3a',.34),('#c3cad0',.28),('#e3a92c',.26),('#23282d',.55))):
    m=Mat('m',lin(b),h,1);g=m.koord();s=m.sum(3,5,.6,g);m.hrap(m.rampa(s,(.3,(h-.08,)*3+(1,)),(.7,(h+.16,)*3+(1,))));m.ispup(m.sum(60,3,.6,g),.05,.01)
    p=[(0,.055),(.60,.055),(.66,.06),(.69,.115),(.72,.13),(.80,.13),(.84,.11),(.86,.05),(.86,-.05)];d=okretaj(p,m,96,(-3+i*2,0,0));d.rotation_euler=(math.pi/2,0,0)
    for j in range(40): a=2*math.pi*j/40;kugla(.022,(-3+i*2+.76*math.cos(a),-.128,.76*math.sin(a)),m,seg=12)
rendaj(f'{IZ}/medalje.png')
# otisak na foliji
W,H=900,1260;t=Image.open(f'{IZ}/noc-m.png').convert('RGB');t=t.crop((90,250,990,1300)).resize((900,1050),Image.LANCZOS);im=Image.new('RGB',(W,H),'#0b1a33');im.paste(t,(0,210));a=np.asarray(im).astype('f4');y=np.linspace(0,1,H)[:,None,None];a=a*np.clip((y-.10)/.25,0,1)+np.array([11,30,66])*(1-np.clip((y-.10)/.25,0,1));a=a*np.clip((1.06-y)/.2,0,1);im=Image.fromarray(a.clip(0,255).astype('u1'));d=ImageDraw.Draw(im)
f=lambda n,z:ImageFont.truetype(f'{F}/{n}',z)
SF=next(q for q in sorted(os.listdir(F)) if 'SofiaXC' in q)
d.text((W/2,215),'Puna mreža',font=f(SF,215),fill='#fff',anchor='mm');d.text((W/2,360),'sličice',font=f(SF,110),fill='#ffc414',anchor='mm');im.save(f'{IZ}/otisak.png')
# vrećica: jastuk od folije s naborima i nazubljenim zavarenim rubom
scena(600,840,UZ,ton='AgX');kamera((0,-9,0),(0,0,0),orto=3.0);svj(2.2)
R=np.random.RandomState(7);nx,nz=150,220;w,h=1.0,1.36;V=[];U=[]
val=[(R.normal(size=2)*np.array([3.2,2.2]),R.uniform(0,6.3),R.uniform(.4,1)) for _ in range(9)]
for j in range(nz+1):
    for i in range(nx+1):
        u,v=i/nx*2-1,j/nz*2-1;x=u*w;z=v*h;rub=max(0,abs(v)-.90)/.10;nap=(max(0,1-abs(u)**5)*max(0,1-(min(1,abs(v)/.90))**6))**.55
        n=sum(q*math.sin(k[0]*x+k[1]*z+f_) for k,f_,q in val)/9;radij=.05*math.sin(math.atan2(z,x)*22+3*n)*max(0,math.hypot(u,v/.9)-.45)*nap
        yy=-.24*nap-.05*n*nap+radij-(.012*math.sin(z*150) if rub>0 else 0);x*=1-.03*nap*(1-abs(v))
        if j in(0,nz): z+=(.018 if i%4<2 else -.018)
        V.append((x,yy,z));U.append((i/nx,j/nz))
FF=[(j*(nx+1)+i,j*(nx+1)+i+1,(j+1)*(nx+1)+i+1,(j+1)*(nx+1)+i) for j in range(nz) for i in range(nx)]
me=bpy.data.meshes.new('v');me.from_pydata(V,[],FF);l=me.uv_layers.new(name='UVMap');[setattr(l.data[q.index],'uv',U[q.vertex_index]) for q in me.loops];o=bpy.data.objects.new('v',me);bpy.context.collection.objects.link(o);[setattr(q,'use_smooth',True) for q in me.polygons]
m=Mat('folija',hrap=.24,metal=.62,Coat_Weight=.6,Coat_Roughness=.08);x=m.n('ShaderNodeTexImage');x.image=bpy.data.images.load(os.path.abspath(f'{IZ}/otisak.png'));uv=m.n('ShaderNodeUVMap');m.v(uv.outputs[0],x.inputs[0]);m.boja(x.outputs[0]);m.ispup(m.sum(5,4,.55,m.koord(),1.2),.22,.05);daj(o,m)
rendaj(f'{IZ}/paketic.png')
