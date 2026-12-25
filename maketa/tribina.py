# Početna slika: noćna utakmica gledana s tribine iza gola. python3 tribina.py <izlaz.png> <s|m> [uzorci] [mjerilo]
from ljudi import *
IZ,VR=sys.argv[1:3];UZ=int(sys.argv[3]) if len(sys.argv)>3 else 48;MJ=float(sys.argv[4]) if len(sys.argv)>4 else 1
W,H={'s':(1920,1000),'m':(1080,1300),'t':(1800,300),'r':(1080,1920)}[VR]
s=scena(int(W*MJ),int(H*MJ),UZ,False,.6);R=random.Random(11)
bg=s.world.node_tree;b=bg.nodes['Background'];b.inputs[0].default_value=lin('#16243f');b.inputs[1].default_value=.55
kol=bpy.data.collections.new('izvor');sc=bpy.context.collection
def sakrij(o): o.location=(0,-500,0);return o
SVI=[]
def kopija(o,poz,rz=0,sk=1): c=bpy.data.objects.new('k',o.data);c.location=poz;c.rotation_euler=(R.uniform(-.05,.05),R.uniform(-.05,.05),rz);c.scale=(sk,)*3;sc.objects.link(c);SVI.append(c);return c
# teren: x lijevo-desno, y dubina; gol-crta y=0
g=Mat('trava',hrap=1,Specular_IOR_Level=0);k=g.n('ShaderNodeNewGeometry').outputs['Position']   # stvarne mjere u metrima: pokošene pruge po 5,5 m
sx=g.n('ShaderNodeSeparateXYZ');g.v(k,sx.inputs[0]);w=g.n('ShaderNodeMath',operation='SINE');u=g.n('ShaderNodeMath',operation='MULTIPLY');u.inputs[1].default_value=math.pi/5.5;g.v(sx.outputs[1],u.inputs[0]);g.v(u.outputs[0],w.inputs[0]);o_=g.n('ShaderNodeMath',operation='MULTIPLY_ADD');o_.inputs[1].default_value=.5;o_.inputs[2].default_value=.5;g.v(w.outputs[0],o_.inputs[0])
pr=g.rampa(o_.outputs[0],(.44,lin('#1c4214')),(.56,lin('#386a27')));mr=g.sum(.35,5,.6,k);pr=g.mijesaj(g.rampa(mr,(.40,(0,0,0,1)),(.75,(.55,.55,.55,1))),pr,lin('#56702f'))
sit=g.sum(28,3,.75,k);g.boja(g.mijesaj(.75,pr,g.rampa(sit,(.32,(.25,.27,.22,1)),(.66,(1,1,1,1))),'MULTIPLY'));g.ispup(sit,.5,.05)
bpy.ops.mesh.primitive_plane_add(size=1,location=(0,50,0));p=bpy.context.object;p.scale=(140,150,1);daj(p,g)
kr=Mat('kreda',(.9,.9,.88,1),.9)
def crta(x0,y0,x1,y1,d=.12): bpy.ops.mesh.primitive_plane_add(size=1,location=((x0+x1)/2,(y0+y1)/2,.012));o=bpy.context.object;o.scale=(max(abs(x1-x0),d),max(abs(y1-y0),d),1);daj(o,kr)
for a in((-34,0,34,0),(-34,105,34,105),(-34,0,-34,105),(34,0,34,105),(-34,52.5,34,52.5),(-20.16,16.5,20.16,16.5),(-20.16,0,-20.16,16.5),(20.16,0,20.16,16.5),(-9.16,5.5,9.16,5.5),(-9.16,0,-9.16,5.5),(9.16,0,9.16,5.5)): crta(*a)
def luk(cx,cy,r,a0,a1,z=.012,n=64):
    V=[];
    for i in range(n+1):
        a=a0+(a1-a0)*i/n;V+=[(cx+(r-.06)*math.cos(a),cy+(r-.06)*math.sin(a),z),(cx+(r+.06)*math.cos(a),cy+(r+.06)*math.sin(a),z)]
    me=bpy.data.meshes.new('l');me.from_pydata(V,[],[(2*i,2*i+1,2*i+3,2*i+2) for i in range(n)]);o=bpy.data.objects.new('l',me);sc.objects.link(o);daj(o,kr)
luk(0,52.5,9.15,0,2*math.pi);luk(0,11,9.15,math.radians(37),math.radians(143))
# gol i puna mreža: lopta je zategnula mrežu prema nama
bi=Mat('stativa',(.95,.95,.95,1),.3)
for x in(-3.66,3.66): valjak(.06,2.44,(x,0,1.22),bi)
valjak(.06,7.44,(0,0,2.44),bi,(0,math.pi/2,0))
LX,LZ=1.25,1.15;mr=Mat('mreza',(.93,.93,.93,1),.6);zi=[]
def tocka(x,v): # v 0..1 gornji dio, 1..2 stražnja strana do tla
    if v<1: P=[x,-1.1*v,2.44-.12*v-.10*math.sin(math.pi*v)*(1-(x/3.66)**2)]
    else: t=v-1;P=[x,-1.1-1.0*t**.8-.10*math.sin(math.pi*t),2.32*(1-t)]
    d2=(P[0]-LX)**2+(P[2]-LZ)**2;P[1]-=.95*math.exp(-d2/.30)+.35*math.exp(-d2/2.2)
    return P
cu=bpy.data.curves.new('m','CURVE');cu.dimensions='3D';cu.bevel_depth=.0085;cu.bevel_resolution=1
def nit(P):
    sp=cu.splines.new('POLY');sp.points.add(len(P)-1)
    for q,a in zip(sp.points,P): q.co=(*a,1)
N=61
for i in range(N): x=-3.66+7.32*i/(N-1);nit([tocka(x,v/30*2) for v in range(61)][::1][::1]) if False else nit([tocka(x,2*j/60) for j in range(61)])
for j in range(1,31): nit([tocka(-3.66+7.32*i/90,2*j/30) for i in range(91)])
o=bpy.data.objects.new('m',cu);sc.objects.link(o);daj(o,mr)
lz=tocka(LX,1+(1-LZ/2.32));bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=5,radius=.125,location=(LX,lz[1]+.13,LZ));l=bpy.context.object;[setattr(q,'use_smooth',True) for q in l.data.polygons];lm=Mat('lopta',hrap=.35);vo=lm.n('ShaderNodeTexVoronoi',feature='F1');vo.inputs['Scale'].default_value=9;lm.v(lm.koord(),vo.inputs[0]);lm.boja(lm.rampa(vo.outputs[0],(.20,(.02,.02,.02,1)),(.26,(.9,.9,.9,1))));daj(l,lm)
# ljudi
BO=[('#f2f2ee','#1746a0'),('#1b4fb0','#f2f2ee'),('#c5201d','#f2f2ee'),('#e6e6e0','#c5201d'),('#1b1b1d','#c5201d'),('#157a3c','#f2f2ee'),('#e8b51e','#1746a0')]
JK=['#1b1f27','#2a2f38','#23344f','#5a1f1f','#3a3f34','#101114','#6b6f75','#1f3b66','#4a3b2e','#8a8d90','#27323c','#17191d']
var=[];pz=['sal','sal','gol','saka','pljesak','glava','gol','mirno','sal','saka','gol','pljesak','sal','mirno','mirno','mirno'];gg=['kapa','kosa','kosa','kapuljaca','kapa','kosa','silt','kapa','kapuljaca','kosa','kapa','kosa','silt','kosa','silt','kosa']
for i,(p,gl) in enumerate(zip(pz,gg)):
    A,B=BO[i%7];zen=i in(4,9,11);o=covjek(f'v{i}',tijelo(0 if zen else 1,[.1,.5,.25,.7][i%4],[.45,.6,.75,.5,.9][i%5],.5),**POZE[p],jakna=JK[i%12] if i!=5 else '#e9e9e6',glava=gl,A=A,B=B,sal='gore' if p=='sal' else ('vrat' if i%3!=2 else None),sj=i+3,kosab=['#241811','#1a120d','#5a3d22','#8a8078'][i%4]);var.append(sakrij(o))
# naša tribina: stube prema golu, gledatelji leđima
KY,KZ=(-14.6,5.05) if VR=='s' else (-15.6,5.35)
bt=Mat('beton',lin('#55565a'),.9)
RD=7;pros=-1
for r in range(RD):
    y=-5.6-r*.86;z=-.1+r*.40;kocka((40,.86,.4),(0,y,z-.2),bt,0)
    n=0;x=-11+R.uniform(0,.5)
    while x<11:
        ga=abs(x-(.75 if VR=='s' else .55))   # prolaz sa stubama: kroz njega se vide gol i lopta
        if R.random()<.96 and ga>(1.05 if r>1 else .0)+(.12*r if VR=='s' else .02*r):
            i=R.randrange(len(var))
            while i==pros or (r<2 and ga<2.4 and pz[i] not in('mirno','pljesak') and not(pz[i]=='glava' and R.random()<.25)) : i=R.randrange(len(var))
            pros=i;kopija(var[i],(x,y+R.uniform(-.1,.1),z),math.pi+R.uniform(-.3,.3),R.uniform(.94,1.05))
        x+=R.uniform(.56,.70)
# protivnička i bočne tribine s tisućama ljudi
NAS=len(SVI);mali=[]
for i in range(10):
    A,B=BO[i%7];o=covjek(f'm{i}',tijelo(1,.3,.6,.5),**POZE[['mirno','gol','mirno','saka','pljesak','mirno','sal','mirno','gol','mirno'][i]],jakna=(JK+['#e9e9e6','#1746a0','#c5201d'])[(i*4+1)%15],glava='kosa' if i%2 else 'kapa',A=A,B=B,sal='gore' if i==6 else None,sj=i+40,grubo=.3 if VR=='t' else .09);mali.append(sakrij(o))
kro=Mat('krov',lin('#1a1d22'),.5,.6);bij=Mat('rubkrova',lin('#c9ccd0'),.4)
def trib(cx,cy,duz,kut,red=20,gust=.9):
    ca,sa=math.cos(kut),math.sin(kut);T=lambda x,y,z:(cx+x*ca-y*sa,cy+x*sa+y*ca,z)
    for r in range(red):
        y=r*.85;z=1.2+r*.48;o=kocka((duz,.85,1.2),T(0,y,z-.6),bt,0,rot=(0,0,kut));x=-duz/2+.4
        while x<duz/2-.4:
            if R.random()<gust and abs((x+duz/2)%21-10.5)>.6: kopija(R.choice(mali),T(x+R.uniform(-.1,.1),y,z),kut+R.uniform(-.4,.4),R.uniform(.92,1.05))
            x+=.62
    D=red*.85;kocka((duz,1.2,9),T(0,D+1,5.5),bt,0,rot=(0,0,kut));kocka((duz+4,D+5,.35),T(0,D/2+.5,red*.48+8.2),kro,.05,rot=(0,0,kut));kocka((duz+4,.3,.8),T(0,-2.1,red*.48+8.1),bij,.03,rot=(0,0,kut))
trib(0,113,84,0,22);trib(-43,52,96,math.pi/2,20,.8);trib(43,52,96,-math.pi/2,20,.8)
# reklame uz rub terena: samo boje i ime igre
f=bpy.data.fonts.load('/home/claude/render/f/'+next(q for q in os.listdir('/home/claude/render/f') if 'Paytone' in q))
def natpis(t,poz,vel,rz,boja,jac=2.2):
    c=bpy.data.curves.new('n','FONT');c.body=t;c.font=f;c.size=vel;c.align_x='CENTER';c.align_y='CENTER';o=bpy.data.objects.new('n',c);sc.objects.link(o);o.location=poz;o.rotation_euler=(math.pi/2,0,rz);daj(o,Mat('n',(0,0,0,1),1,Emission_Color=lin(boja),Emission_Strength=jac))
led=lambda c,j=.5:Mat('led',(0,0,0,1),.4,Emission_Color=lin(c),Emission_Strength=j)
for i in range(7):
    kocka((11.4,.2,1),((i-3)*11.6,108.5,.55),led(['#123a8c','#b3161a'][i%2]),.02);natpis('PUNA MREŽA',((i-3)*11.6,108.35,.5),1.05,0,'#ffffff')
for sgn in(-1,1):
    for i in range(9): y=4+i*11.6;kocka((.2,11.4,1),(sgn*38,y,.55),led(['#b3161a','#123a8c'][i%2]),.02);natpis('PUNA MREŽA',(sgn*37.85,y,.5),1.05,-sgn*math.pi/2,'#ffffff')
# igrači u daljini slave, sudac i vratar
IG=[]
for i,(p,b,hl,x,y,rz) in enumerate((('gol','#f1f1ee','#f1f1ee',-2.2,13.5,2.6),('gol','#f1f1ee','#f1f1ee',-3.4,14.6,2.0),('saka','#f1f1ee','#f1f1ee',-4.4,13.2,3.6),('mirno','#1746a0','#1746a0',3.4,8.0,.4),('glava','#1746a0','#1746a0',-.6,7.2,-.2),('glava','#d7df23','#2b2b2b',.5,2.6,.2),('mirno','#1746a0','#1746a0',7.5,15,.9),('saka','#141414','#141414',9.5,19,.4),('gol','#f1f1ee','#f1f1ee',-7.5,21,2.9),('mirno','#1746a0','#1746a0',-10,17,1.2))):
    o=covjek(f'i{i}',tijelo(1,.05,.42,.8),**POZE[p],jakna=b,hlace=hl,glava='kosa',kratki=True,sj=i+70,kosab=['#1a120d','#5a3d22'][i%2]);o.location=(x,y,0);o.rotation_euler=(0,0,rz)
# reflektori
for x,y,z,j in((-47,-2,31,1),(47,-2,31,1),(-50,118,33,1.0),(50,118,33,1.0)):
    n=(Vector((x*.05,52,0))-Vector((x,y,z))).normalized();l=bpy.data.lights.new('r','AREA');l.energy=104000*j*(1.5 if y>50 else .75);l.size=6;l.color=(1,.97,.90);o=bpy.data.objects.new('r',l);sc.objects.link(o);o.location=(x,y,z);o.rotation_mode='QUATERNION';o.rotation_quaternion=n.to_track_quat('-Z','Y')
    if y>50:
        valjak(.5,z,(x,y+1.6,z/2),kro);kocka((8,.4,5.2),(x,y+.5,z),kro,.05)
        for a in range(6):
            for c in range(4): kugla(.44,(x-3.2+a*1.28,y+.15,z-1.9+c*1.25),led('#fff6e0',38),(1,.4,1),16)
# svjetlo s krova odostraga da se vide boje jakni
l=bpy.data.lights.new('k','AREA');l.energy=330 if VR=='s' else 360;l.size=14;l.color=(1,.86,.68);o=bpy.data.objects.new('k',l);sc.objects.link(o);o.location=(-5,KY-6,11);o.rotation_mode='QUATERNION';o.rotation_quaternion=(Vector((0,-8,2))-o.location).to_track_quat('-Z','Y')
for x,e in((-16,1.0),(16,.8)):
    l=bpy.data.lights.new('rub','AREA');l.energy=5200*e*float(os.environ.get('RUB','2.2'));l.size=5;l.color=(.86,.93,1);o=bpy.data.objects.new('rub',l);sc.objects.link(o);o.location=(x,16,15);o.rotation_mode='QUATERNION';o.rotation_quaternion=(Vector((0,-9,2.4))-o.location).to_track_quat('-Z','Y');o.visible_camera=False
c=kamera((.4,KY,KZ),{'s':(.4,0,3.1),'m':(.55,0,4.6),'r':(.55,0,5.1),'t':(0,0,0)}[VR],fov={'s':66,'m':58,'r':68,'t':58}[VR]);c.data.dof.use_dof=VR!='t';c.data.dof.focus_distance=abs(KY)+4;c.data.dof.aperture_fstop=.7;c.data.lens;c.data.sensor_fit='AUTO'
s.view_settings.exposure=.15
if VR=='t': s.camera=kamera((0,40,9),(0,113,7.6),fov=38)
def lampe():
    from bpy_extras.object_utils import world_to_camera_view as w
    bpy.context.view_layer.update();return [tuple(w(s,s.camera,Vector(p))) for p in((-50,118,33),(50,118,33))]
def dubina(put,uz=1):
    """udaljenost svakog piksela od kamere, za maglu"""
    v=bpy.context.view_layer;v.use_pass_z=True;r=s.render;st=(s.cycles.samples,s.cycles.use_denoising,s.camera.data.dof.use_dof);s.cycles.samples=uz;s.cycles.use_denoising=False;s.camera.data.dof.use_dof=False
    try: r.image_settings.media_type='MULTI_LAYER_IMAGE'
    except Exception: pass
    r.image_settings.file_format='OPEN_EXR_MULTILAYER';r.image_settings.color_depth='32';r.filepath=put;bpy.ops.render.render(write_still=True)
    try: r.image_settings.media_type='IMAGE'
    except Exception: pass
    r.image_settings.file_format='PNG';r.image_settings.color_mode='RGB';r.image_settings.color_depth='8';s.cycles.samples,s.cycles.use_denoising,s.camera.data.dof.use_dof=st;v.use_pass_z=False
if __name__=='__main__' and not os.environ.get('SAMO_SCENA'):
    rendaj(IZ);dubina(IZ[:-4]+'.exr');json.dump(lampe(),open(IZ[:-4]+'.json','w'))
