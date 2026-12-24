# Stadion, semafor, table, trava i ostali dijelovi makete: python3 scena.py <izlaz> <dio> [uzoraka] [mjerilo]
import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));from zajednicko import *
IZ,DIO=sys.argv[1:3];UZ=int(sys.argv[3]) if len(sys.argv)>3 else 64;MJ=float(sys.argv[4]) if len(sys.argv)>4 else 1
F=os.environ.get('FONTOVI','/home/claude/render/f');q=lambda n:int(n*MJ)
def tekst(t,font,vel,poz,m,rot=(math.pi/2,0,0),deb=.01,sr='CENTER',nagib=0):
    c=bpy.data.curves.new('t','FONT');c.body=t;c.font=bpy.data.fonts.load(f'{F}/{font}.ttf');c.size=vel;c.align_x=sr;c.align_y='CENTER';c.extrude=deb;c.bevel_depth=0
    o=bpy.data.objects.new('t',c);bpy.context.collection.objects.link(o);o.location=poz;o.rotation_euler=rot;return daj(o,m)
def beton(sk=2.2,tamno='#77797a',svijetlo='#b9b7ae'):
    m=Mat('beton',hrap=.92);k=m.koord();a=m.sum(sk,8,.62,k,.3);b=m.sum(38,4,.7,k);c=m.mijesaj(.35,m.rampa(a,(.3,lin(tamno)),(.7,lin(svijetlo))),m.rampa(b,(.35,lin('#6c6b66')),(.62,lin('#cfccc2'))),'MULTIPLY')
    p=m.sum(1.1,6,.7,m.koord((1,1,.25)));c=m.mijesaj(m.rampa(p,(.5,(0,0,0,1)),(.75,(.75,.75,.75,1))),c,lin('#4c4f47'));m.boja(c);m.ispup(b,.35,.02);return m
def trava_mat(kreda=False,pruge=False):
    m=Mat('vlat',hrap=.62,Subsurface_Weight=0);
    if kreda: m.boja(m.rampa(m.n('ShaderNodeHairInfo').outputs['Random'],(0,lin('#cfd2c2')),(1,lin('#fbfaf2'))));return m
    h=m.n('ShaderNodeHairInfo');dno=m.rampa(h.outputs['Intercept'],(0,lin('#16300f')),(.55,lin('#3c7a26')),(1,lin('#7fa748')));m.boja(m.mijesaj(m.rampa(h.outputs['Random'],(.3,(0,0,0,1)),(1,(.4,.4,.4,1))),dno,lin('#98a655')));return m
def travnjak(w,d,poz=(0,0,0),n=60000,duz=.11,kreda=None,sjeme=3,pod='#23401a'):
    """ploha s dlakama-vlatima; kreda je funkcija (x,y) koja kaže gdje je linija"""
    R=random.Random(sjeme);bpy.ops.mesh.primitive_plane_add(size=1,location=poz);o=bpy.context.object;o.scale=(w,d,1);z=Mat('zemlja',hrap=1);k=z.koord();z.boja(z.rampa(z.sum(9,6,.7,k),(.35,lin('#1b2a12')),(.7,lin(pod))));daj(o,z)
    for sl in((False,True) if kreda else (False,)):
        P=[]
        while len(P)<n:
            x,y=(R.random()-.5)*w,(R.random()-.5)*d
            if kreda and bool(kreda(x,y,R))!=sl:
                if sl: n-=0
                else: continue
                if sl:
                    if R.random()<.02: P.append(None)
                    continue
            P.append((x,y))
        P=[p for p in P if p]
        c=bpy.data.curves.new('v','CURVE');c.dimensions='3D';c.bevel_depth=0
        cu=bpy.data.hair_curves.new('v');cu.add_curves([4]*len(P));pt=cu.points;ko=[];rr=[]
        for x,y in P:
            a=R.uniform(0,6.283);na=R.uniform(.1,.75)*duz;v=duz*R.uniform(.55,1.15)
            for t in(0,.4,.75,1): ko+=[poz[0]+x+math.cos(a)*na*t*t,poz[1]+y+math.sin(a)*na*t*t,poz[2]+v*t*(1-.18*t)];rr.append(.0062*(1-t*.86)*(duz/.11)**.6)
        cu.position_data.foreach_set('vector',ko)
        ra=cu.attributes.get('radius') or cu.attributes.new('radius','FLOAT','POINT');ra.data.foreach_set('value',rr)
        ob=bpy.data.objects.new('v',cu);bpy.context.collection.objects.link(ob);cu.materials.append(trava_mat(sl).m)
def okvir(img): rendaj(f'{IZ}/{img}.png')
def svj_ploce(j=2.1): sunce((.45,.75,-.62),j);l=bpy.data.lights.new('F','AREA');l.energy=70;l.size=5;l.color=(.78,.87,1);o=bpy.data.objects.new('F',l);bpy.context.collection.objects.link(o);o.location=(3,-4,2);o.rotation_mode='QUATERNION';o.rotation_quaternion=(-o.location).to_track_quat('-Z','Y')
def lim(ime,boja,rupa='#7a4a2b',og=.35,sk=2.4):
    m=lak(ime,boja,og,rupa,sk);return m
def vijak(x,z,y=-.06,r=.032): m=Mat('v',lin('#8d8a82'),.35,1);kugla(r,(x,y,z),m,(1,.5,1),20)
if DIO=='trava':             # pločica koja se ponavlja
    s=scena(q(1024),q(1024),UZ,False);kamera((0,0,8),(0,0,0),orto=4);bpy.context.scene.camera.rotation_mode='XYZ';bpy.context.scene.camera.rotation_euler=(0,0,0);sunce((-.5,.35,-.8),4.2);travnjak(4.6,4.6,n=int(230000),duz=.1);okvir('trava')
if DIO=='beton':
    scena(q(900),q(420),UZ,False);kamera((0,0,8),(0,0,0),orto=5);bpy.context.scene.camera.rotation_mode='XYZ';bpy.context.scene.camera.rotation_euler=(0,0,0);sunce((-.7,.4,-.45),3.4,(1,.92,.8));bpy.ops.mesh.primitive_plane_add(size=9);daj(bpy.context.object,beton(1.6));okvir('beton')
if DIO.startswith('folija'): # folija-z zlatna, folija-s srebrna
    scena(q(330),q(430),UZ,False);W=bpy.context.scene.world.node_tree;W.nodes['Background'].inputs[1].default_value=.9;kamera((0,-9,0),(0,0,0),orto=2.6);sunce((.5,.8,-.5),2.6)
    for x,z,b in((-3,2,(1,.9,.7)),(3,-1,(.6,.8,1)),(0,4,(1,1,1))): l=bpy.data.lights.new('F','AREA');l.energy=260;l.size=2;l.color=b;o=bpy.data.objects.new('F',l);bpy.context.collection.objects.link(o);o.location=(x,-3.5,z);o.rotation_mode='QUATERNION';o.rotation_quaternion=(-o.location).to_track_quat('-Z','Y')
    m=Mat('f',lin('#eda72c' if DIO[-1]=='z' else '#c9d0d6'),.2,1);k=m.koord();v=m.n('ShaderNodeTexVoronoi');v.inputs['Scale'].default_value=4.5;v.feature='F1';m.v(k,v.inputs[0]);a=m.sum(3.2,5,.6,k,1.6);x=m.n('ShaderNodeMath',operation='ADD');m.v(v.outputs[0],x.inputs[0]);m.v(a,x.inputs[1]);m.ispup(x.outputs[0],.55,.12);kocka((4,.05,4),(0,0,0),m,0);okvir(DIO)
if DIO=='polica':            # drvena letva s kukama u svlačionici
    scena(q(1200),q(150),UZ);kamera((0,-9,0),(0,0,0),orto=6);svj_ploce(3);kocka((6.4,.12,.4),(0,0,.1),drvo('l','#a8794a','#6b4627',(.1,1,1),5,.25),.02);me=Mat('m',lin('#4c4843'),.3,1)
    for i in range(6): x=-2.5+i; valjak(.05,.05,(x,-.08,.04),me,(math.pi/2,0,0),24);valjak(.018,.26,(x,-.16,-.06),me,(.5,0,0),12);kugla(.034,(x,-.22,-.17),me,seg=16)
    okvir('polica')
if DIO=='znacke':            # emajlirane značke od slika u mapi Z (ime.png, 256x256), po 6 u redu
    Z=os.environ['ZNACKE'];I=sorted(f[:-4] for f in os.listdir(Z) if f.endswith('.png'));rd=math.ceil(len(I)/6);scena(q(1200),q(200*rd),UZ,ton='Standard');kamera((0,-9,0),(0,0,0),orto=max(6,rd));svj_ploce(2.0);zl=Mat('rub',lin('#c9a455'),.22,1)
    for i,n in enumerate(I):
        x,z=-2.5+i%6,(rd-1)/2-i//6;m=Mat('z',hrap=.12,Coat_Weight=1,Coat_Roughness=.05);t=m.n('ShaderNodeTexImage');t.image=bpy.data.images.load(f'{Z}/{n}.png');uv=m.n('ShaderNodeTexCoord');mp=m.n('ShaderNodeMapping');mp.inputs['Rotation'].default_value=(math.pi/2*0,0,0);sp=m.n('ShaderNodeSeparateXYZ');cb=m.n('ShaderNodeCombineXYZ');m.v(uv.outputs['Object'],sp.inputs[0])
        for a,b in((0,0),(1,1)): u=m.n('ShaderNodeMath',operation='MULTIPLY_ADD');u.inputs[1].default_value=1/.82 if a==0 else 1/.82;u.inputs[2].default_value=.5;m.v(sp.outputs[a],u.inputs[0]);m.v(u.outputs[0],cb.inputs[b])
        m.v(cb.outputs[0],t.inputs[0]);m.boja(t.outputs[0]);d=okretaj([(0,.05),(.2,.045),(.36,.03),(.4,.0)],m,64,(x,-.03,z));d.rotation_euler=(math.pi/2,0,0);bpy.ops.mesh.primitive_torus_add(major_radius=.405,minor_radius=.032,location=(x,-.02,z),rotation=(math.pi/2,0,0),major_segments=96);[setattr(p,'use_smooth',True) for p in bpy.context.object.data.polygons];daj(bpy.context.object,zl)
    print('RED',','.join(I));okvir('znacke')
