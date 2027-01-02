# Zaglavlja ekrana: svlačionica (album), vitrina (nagrade), tunel (dvoboj). python3 mjesta.py <izlaz.png> <svlacionica|vitrina|tunel> [uzorci] [mjerilo]
from zajednicko import *
import sys,os
IZ,DIO=sys.argv[1:3];UZ=int(sys.argv[3]) if len(sys.argv)>3 else 48;MJ=float(sys.argv[4]) if len(sys.argv)>4 else 1
K=os.path.dirname(os.path.abspath(__file__));DRES=os.path.join(K,'../docs/m/dres-n.webp');F=os.environ.get('FONTOVI','/home/claude/render/f')
s=scena(int(1280*MJ),int(560*MJ),UZ,False,ton='AgX');W=bpy.context.scene.world.node_tree.nodes['Background'];W.inputs[0].default_value=(.02,.025,.035,1);W.inputs[1].default_value=.5
def svj(poz,cilj,e,v,b=(1,.93,.82),h=None):
    l=bpy.data.lights.new('F','AREA');l.energy=e;l.size=v;l.color=b
    if h: l.shape='RECTANGLE';l.size_y=h
    o=bpy.data.objects.new('F',l);bpy.context.collection.objects.link(o);o.location=poz;o.rotation_mode='QUATERNION';o.rotation_quaternion=(Vector(cilj)-Vector(poz)).to_track_quat('-Z','Y');o.visible_camera=False;return o
def sjajno(ime,b,j):
    m=bpy.data.materials.new(ime);m.use_nodes=True;n=m.node_tree;n.nodes.clear();e=n.nodes.new('ShaderNodeEmission');e.inputs[0].default_value=(*b,1);e.inputs[1].default_value=j;o=n.nodes.new('ShaderNodeOutputMaterial');n.links.new(e.outputs[0],o.inputs[0]);return m
def na(o,m): o.data.materials.clear();o.data.materials.append(m);return o
def ploha(w,h,poz,rot,m): bpy.ops.mesh.primitive_plane_add(size=1,location=poz,rotation=rot);o=bpy.context.object;o.scale=(w,h,1);return na(o,m.m if hasattr(m,'m') else m)
def dres(i,poz,v=1.5,rz=0):
    """dres iz atlasa (7x6) na plohi s prozirnošću"""
    m=bpy.data.materials.new('dres');m.use_nodes=True;n=m.node_tree;p=n.nodes['Principled BSDF'];p.inputs['Roughness'].default_value=.75;t=n.nodes.new('ShaderNodeTexImage');t.image=bpy.data.images.load(os.path.abspath(DRES),check_existing=True);n.links.new(t.outputs[0],p.inputs['Base Color']);n.links.new(t.outputs[1],p.inputs['Alpha'])
    bpy.ops.mesh.primitive_plane_add(size=1,location=poz,rotation=(math.pi/2,0,rz));o=bpy.context.object;o.scale=(v*264/290,v,1);u=o.data.uv_layers.active.data
    for q in u: q.uv=((i%7+q.uv[0])/7,1-(i//7+1-q.uv[1])/6)
    return na(o,m)
if DIO=='svlacionica':
    kamera((0,-7.2,1.75),(0,0,1.62),fov=52);zid=Mat('zid',hrap=.55);k=zid.koord();zid.boja(zid.mijesaj(zid.rampa(zid.sum(1.3,6,.6,k),(.35,(0,0,0,1)),(.7,(.5,.5,.5,1))),lin('#1c3d33'),lin('#27503f')));zid.ispup(zid.sum(60,3,.6,k),.08,.01)
    kocka((16,.2,5),(0,.55,2),zid,0);pod=Mat('pod',hrap=.22);pod.boja(pod.mijesaj(pod.rampa(pod.sum(1,5,.6,pod.koord()),(.3,(0,0,0,1)),(.8,(.6,.6,.6,1))),lin('#3c4142'),lin('#565c5b')));kocka((16,9,.1),(0,-3.6,-.05),pod,0)
    dv=drvo('dv','#a06f3f','#5d3a1f',(1,.12,1),5,.25);dt=drvo('dt','#7b5330','#43290f',(1,1,.12),5,.3);me=Mat('me',lin('#8b8f92'),.28,1);N=7
    for i in range(N+1): kocka((.07,.62,2.75),(-4.55+i*1.3,.15,1.38),dt,.01)
    kocka((9.2,.66,.07),(0,.15,2.78),dv,.01);kocka((9.2,.72,.09),(0,.08,.52),dv,.015);kocka((9.2,.1,.22),(0,.42,2.36),dv,.01)
    for i,d in enumerate((0,1,2,3,4,5,6)):
        x=-3.9+i*1.3;valjak(.018,.2,(x,.3,2.36),me,(math.pi/2,0,0),12);kugla(.03,(x,.19,2.36),me,seg=12);dres(d,(x,.12+.02*(i%2),1.72),1.28,(-.05,.04,0,.05,-.04,.03,-.02)[i])
        kocka((1.05,.03,.02),(x,-.1,2.72),sjajno('led',(1,.86,.62),9),0)
    for x in(-3,0,3): svj((x,-2.2,4.2),(x,0,1),170,1.6)
    svj((0,-6,3.5),(0,0,1),60,4,(.75,.85,1))
if DIO=='vitrina':
    kamera((0,-6.6,1.55),(0,0,1.45),fov=48);dt=drvo('dt','#5b3820','#2a170b',(1,1,.15),4,.3);dv=drvo('dv','#6e4526','#341d0d',(1,.15,1),4,.3);fl=Mat('filc',lin('#123a2c'),.95)
    kocka((12,.1,5),(0,.75,1.7),fl,0)
    for z in(.35,1.9,3.3): kocka((11,1.3,.09),(0,.15,z),dv,.012)
    for x in(-4.1,-1.37,1.37,4.1): kocka((.1,1.3,3.2),(x,.15,1.85),dt,.012)
    zl,sr,br=Mat('zl',lin('#e6a82c'),.16,1),Mat('sr',lin('#cfd6dc'),.14,1),Mat('br',lin('#b0683a'),.22,1);ml=Mat('mr',lin('#15171a'),.18)
    def pehar(x,z,v,m,uho=True):
        kocka((.52*v,.52*v,.16*v),(x,.1,z+.08*v),ml,.02);p=[(0,.16),(.20,.16),(.21,.19),(.10,.23),(.055,.30),(.05,.40),(.085,.44),(.05,.48),(.10,.53),(.22,.62),(.285,.78),(.30,.98),(.315,1.0),(.30,1.01),(.27,.97),(.25,.80),(.17,.66),(0,.60)];okretaj([(a*v,b*v) for a,b in p],m,72,(x,.1,z))
        if uho:
            for sgn in(-1,1): bpy.ops.mesh.primitive_torus_add(major_radius=.14*v,minor_radius=.018*v,location=(x+sgn*.34*v,.1,z+.82*v),rotation=(math.pi/2,0,0),major_segments=40);o=bpy.context.object;na(o,m.m);[setattr(q,'use_smooth',True) for q in o.data.polygons]
    for x,z,v,m in((-3.3,.4,.95,sr),(-2.35,.4,1.15,br),(0,.4,1.42,zl),(-.85,.4,.85,sr),(.9,.4,.85,br),(2.4,.4,1.15,sr),(3.3,.4,.95,zl),(-3.05,1.95,1.0,zl),(-2.1,1.95,.8,br),(0,1.95,1.05,sr),(2.25,1.95,.95,zl),(3.25,1.95,.8,sr)): pehar(x,z,v,m)
    for x in(-.75,.75):
        o=okretaj([(0,.05),(.24,.05),(.28,.07),(.30,.05),(.30,0)],zl,64,(x,.2,2.33));o.rotation_euler=(math.pi/2-.15,0,0);kocka((.16,.02,.42),(x,.27,2.78),Mat('traka',lin('#c8161b'),.7),0)
    for x in(-2.73,0,2.73):
        for z in(1.82,3.2): kocka((2.3,.05,.03),(x,-.35,z),sjajno('led',(1,.84,.58),11),0);svj((x,-.2,z-.05),(x,.15,z-1.4),34,1.9,(1,.86,.64),.2)
    svj((-4,-5,4),(0,0,1.5),260,2.5,(.85,.9,1));svj((4,-5,2),(0,0,1.5),170,2,(1,.92,.84));svj((0,-6.5,3.4),(0,0,1.5),120,3,(1,.95,.88))
if DIO=='tunel':
    kamera((0,-9.5,1.5),(0,0,1.62),fov=58);b=Mat('bet',hrap=.8);k=b.koord();b.boja(b.mijesaj(b.rampa(b.sum(1.4,7,.65,k),(.3,(0,0,0,1)),(.75,(.7,.7,.7,1))),lin('#3a3f44'),lin('#6b7074')));b.ispup(b.sum(30,4,.7,k),.2,.02)
    pod=Mat('pod',hrap=.3);pod.boja(pod.mijesaj(pod.rampa(pod.sum(2,5,.6,pod.koord()),(.35,(0,0,0,1)),(.7,(.8,.8,.8,1))),lin('#14181b'),lin('#2c3135')));kocka((7,16,.1),(0,-2,-.05),pod,0)
    for x,c in((-3.05,'#c3161b'),(3.05,'#1550d6')):
        kocka((.2,16,3.6),(x,-2,1.8),b,0);kocka((.05,15,.75),(x*.962,-2,1.15),Mat('tr',lin(c),.3,Coat_Weight=.5),.01);kocka((.03,15,.05),(x*.955,-2,1.62),sjajno('led',((1,.16,.1) if x<0 else (.16,.42,1)),7),0)
    kocka((6.3,16,.2),(0,-2,3.55),b,0)
    for y in(-7,-4.6,-2.2,.2,2.6): kocka((1.5,.16,.05),(0,y,3.42),sjajno('l',(1,.96,.88),9),0);svj((0,y,3.35),(0,y,0),38,1.5,(1,.95,.86),.2)
    i=bpy.data.images.load(os.path.join(K,'../docs/m/noc-s.webp'));m=sjajno('teren',(1,1,1),2.2);n=m.node_tree;t=n.nodes.new('ShaderNodeTexImage');t.image=i;n.links.new(t.outputs[0],[q for q in n.nodes if q.type=='EMISSION'][0].inputs[0]);o=ploha(15,6.6,(0,11,2.6),(math.pi/2,0,0),m);[setattr(q,'uv',(.08+q.uv[0]*.84,.47+q.uv[1]*.53)) for q in o.data.uv_layers.active.data]
    kocka((9,5,.08),(0,8.5,-.03),Mat('tr',lin('#2f6a2a'),.9),0);svj((0,8.5,3.4),(0,0,1),900,5,(.86,.93,1))
rendaj(IZ)
