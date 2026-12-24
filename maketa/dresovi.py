# Platneni dresovi (leđa) obješeni na zid: simulacija tkanine, pa isti kroj u bojama svih klubova i u tri razdoblja
import sys,os,json;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));from zajednicko import *
import bmesh
IZ=sys.argv[1];STO=sys.argv[2] if len(sys.argv)>2 else 'sve';UZ=int(sys.argv[3]) if len(sys.argv)>3 else 48
K=json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'../alati/klubovi.json')))
ERE={'s':dict(rukav=.86,sir=.50,duz=1.42,ov='kosulja'),'r':dict(rukav=.44,sir=.45,duz=1.30,ov='kragna'),'n':dict(rukav=.50,sir=.52,duz=1.40,ov='okrugli')}  # stari pamuk, retro sedamdesete i osamdesete, novi
def obris(e):
    s,d,r=e['sir'],e['duz'],e['rukav'];kut=1.02 if e['rukav']>.7 else .62   # kut spuštanja rukava
    ra=(.47,.60);dx,dz=math.sin(math.pi/2-kut+.0),-math.cos(math.pi/2-kut);sm=(math.cos(kut),-math.sin(kut));ok=(-sm[1],sm[0]);vr=(ra[0]+sm[0]*r,ra[1]+sm[1]*r);sir=.17 if r>.7 else .235
    do=(vr[0]-ok[0]*sir*1.0,vr[1]-ok[1]*sir);pz=(s*.93,.60-.47)
    P=[(.15,.735),(.30,.685),ra,vr,do,pz,(s*.95,-.15),(s*1.0,.60-d)]
    return P+[(-x,z) for x,z in reversed(P)]
def unutra(P,x,z):
    c=False;n=len(P)
    for i in range(n):
        (a,b),(q,w)=P[i],P[(i+1)%n]
        if (b>z)!=(w>z) and x<(q-a)*(z-b)/(w-b)+a: c=not c
    return c
def rubne(P,kor):
    o=[]
    for i in range(len(P)):
        a,b=P[i],P[(i+1)%len(P)];n=max(1,round(math.dist(a,b)/kor));o+=[(a[0]+(b[0]-a[0])*j/n,a[1]+(b[1]-a[1])*j/n) for j in range(n)]
    return o
def saij(era):
    """krojenje i vješanje: dva sloja spojena po šavu, prikvačena na ramenima, pa simulacija"""
    import mathutils.geometry as G
    e=ERE[era];P=obris(e);kor=.021;ru=rubne(P,kor);T=list(ru);z=-1.0;red=0;pts=set()
    while z<.8:
        x=-1.4+(kor/2 if red%2 else 0)
        while x<1.4:
            if unutra(P,x,z) and min((x-a)**2+(z-b)**2 for a,b in ru)>(kor*.62)**2: T.append((x,z))
            x+=kor
        z+=kor*.866;red+=1
    v,ed,fc,*_=G.delaunay_2d_cdt([Vector(t) for t in T],[(i,(i+1)%len(ru)) for i in range(len(ru))],[],1,1e-6)
    fc=[f for f in fc if len(f)==3];nr=len(ru);R=random.Random(5);V=[];mapa={};Fz=[]
    for sl,y in((0,-.012),(1,.012)):
        for i,q in enumerate(v):
            if sl and i<nr: mapa[(1,i)]=mapa[(0,i)];continue
            mapa[(sl,i)]=len(V);V.append((q.x*(1.0),0 if i<nr else y+R.uniform(-.004,.004),q.y))
        for f in fc: g=[mapa[(sl,i)] for i in f];Fz.append(g if sl else g[::-1])
    me=bpy.data.meshes.new('dres');me.from_pydata(V,[],Fz);o=bpy.data.objects.new('dres',me);bpy.context.collection.objects.link(o)
    uv=me.uv_layers.new(name='UV');[setattr(uv.data[l.index],'uv',(V[l.vertex_index][0],V[l.vertex_index][2])) for l in me.loops]
    pin=o.vertex_groups.new(name='pin')
    for i,(x,y,zz) in enumerate(V):
        if zz>.735-.30*max(0,abs(x)-.15)/1.0*1.2-.03 and abs(x)<.46: pin.add([i],1,'REPLACE')
    # stisni ramena da platno padne u nabore
    for i,q in enumerate(me.vertices): q.co.x*=.955;q.co.y+=.035*math.sin(q.co.x*21+q.co.z*2.3)*max(0,.55-q.co.z)+.012*math.sin(q.co.x*47)
    bpy.context.view_layer.objects.active=o;c=o.modifiers.new('c','CLOTH');s=c.settings;s.quality=6;s.mass=.22;s.tension_stiffness=18;s.compression_stiffness=12;s.shear_stiffness=6;s.bending_stiffness=.22 if era!='s' else .7;s.tension_damping=8;s.air_damping=2;s.vertex_group_mass='pin';s.use_pressure=True;s.uniform_pressure_force=.55 if era!='s' else .8;c.collision_settings.use_self_collision=False;c.collision_settings.distance_min=.006
    bpy.ops.mesh.primitive_plane_add(size=6,location=(0,.10,0),rotation=(math.pi/2,0,0));w=bpy.context.object;w.modifiers.new('k','COLLISION');sc=bpy.context.scene;sc.frame_start=1;sc.frame_end=60;c.point_cache.frame_end=60
    for f in range(1,61): sc.frame_set(f)
    dg=bpy.context.evaluated_depsgraph_get();ev=o.evaluated_get(dg);M=bpy.data.meshes.new_from_object(ev);ko=[tuple(q.co) for q in M.vertices];ps=[tuple(p.vertices) for p in M.polygons];U=[tuple(d.uv) for d in M.uv_layers[0].data];return ko,ps,U
def tkanina(k,era):
    _,_,a,b,u,c=K[k][:6];m=Mat('t',hrap={'s':.95,'r':.62,'n':.5}[era],Sheen_Weight=.35 if era=='s' else .12,Sheen_Roughness=.4);uv=m.n('ShaderNodeUVMap');sp=m.n('ShaderNodeSeparateXYZ');m.v(uv.outputs[0],sp.inputs[0]);X,Z=sp.outputs[0],sp.outputs[1]
    def S(op,p,q=None):
        n=m.n('ShaderNodeMath',operation=op)
        for i,v in enumerate((p,q)):
            if v is None: continue
            if hasattr(v,'links'): m.v(v,n.inputs[i])
            else: n.inputs[i].default_value=v
        return n.outputs[0]
    iz=lambda t,lo,hi:S('MULTIPLY',S('GREATER_THAN',t,lo),S('LESS_THAN',t,hi));sr=S('LESS_THAN',S('ABSOLUTE',X),.475);f=None
    if u=='pas': f=S('MULTIPLY',iz(Z,-.12,.07),sr)
    if u=='prsa': f=S('MULTIPLY',iz(Z,.12,.36),sr)
    if u=='crta': f=iz(X,-.10,.10)
    if u=='pruge': f=S('GREATER_THAN',S('SINE',S('MULTIPLY',S('ADD',X,.0),23)),.0)
    if u=='obruci': f=S('GREATER_THAN',S('SINE',S('MULTIPLY',Z,24)),0)
    if u=='bok': f=S('GREATER_THAN',S('ABSOLUTE',X),.385)
    if u=='trup': f=S('MULTIPLY',sr,S('LESS_THAN',Z,.66))
    os_=lin(a);iza=m.sum(3,4,.6,uv.outputs[0]);z=lambda c0,j:tuple(min(1,q*j) for q in c0[:3])+(1,)
    st={'s':.72,'r':.88,'n':1}[era];osn=m.mijesaj(iza,z(os_,st*.9),z(os_,st));
    if f is not None: osn=m.mijesaj(f,osn,m.mijesaj(iza,z(lin(c),st*.9),z(lin(c),st)))
    if era=='s': osn=m.mijesaj(.06,osn,lin('#d8c7a0'))
    m.boja(osn);w=m.n('ShaderNodeTexWave');w.inputs['Scale'].default_value=70 if era!='s' else 46;w.inputs['Distortion'].default_value=.4;m.v(uv.outputs[0],w.inputs[0]);w2=m.n('ShaderNodeTexWave',bands_direction='Y');w2.inputs['Scale'].default_value=70 if era!='s' else 46;m.v(uv.outputs[0],w2.inputs[0]);ad=S('ADD',w.outputs[1],w2.outputs[1]);m.ispup(ad,.16 if era!='s' else .3,.004);return m
def obuci(k,era,kroj):
    ko,ps,U=kroj;me=bpy.data.meshes.new('d');me.from_pydata(ko,[],ps);uv=me.uv_layers.new(name='UVMap')
    for i,q in enumerate(U): uv.data[i].uv=q
    [setattr(p,'use_smooth',True) for p in me.polygons];o=bpy.data.objects.new('d',me);bpy.context.collection.objects.link(o);daj(o,tkanina(k,era));s=o.modifiers.new('s','SUBSURF');s.levels=s.render_levels=1;so=o.modifiers.new('d','SOLIDIFY');so.thickness=.007
    mo=Mat('ov',lin(K[k][3]),.7,Sheen_Weight=.2);y0=min(q[1] for q in ko if abs(q[0])<.16 and q[2]>.6)
    def cijev(P,r,m=mo,sk=(1,1,1)):
        c=bpy.data.curves.new('c','CURVE');c.dimensions='3D';c.bevel_depth=r;c.bevel_resolution=4;sp=c.splines.new('BEZIER');sp.bezier_points.add(len(P)-1)
        for b,q in zip(sp.bezier_points,P): b.co=q;b.handle_left_type=b.handle_right_type='AUTO'
        ob=bpy.data.objects.new('c',c);bpy.context.collection.objects.link(ob);return daj(ob,m)
    if era=='n': cijev([(-.155,-.0,.735),(-.09,y0-.02,.705),(0,y0-.028,.695),(.09,y0-.02,.705),(.155,0,.735)],.021)
    else:
        n=17;V=[];h=.115 if era=='r' else .085
        for j in range(4):
            for i in range(n): u=i/(n-1)*2-1;q=j/3;V.append((u*(.165+.05*q),y0-.012-.045*(1-u*u)-.022*q,.755-.03*(1-u*u)-h*q-(.05*abs(u)**3*q)))
        F_=[(j*n+i,j*n+i+1,(j+1)*n+i+1,(j+1)*n+i) for j in range(3) for i in range(n-1)];mm=bpy.data.meshes.new('k');mm.from_pydata(V,[],F_);kr=bpy.data.objects.new('k',mm);bpy.context.collection.objects.link(kr);[setattr(p,'use_smooth',True) for p in mm.polygons];daj(kr,mo);s=kr.modifiers.new('s','SUBSURF');s.levels=s.render_levels=2;so=kr.modifiers.new('d','SOLIDIFY');so.thickness=.012
    # manžete: rub rukava
    kv=Mat('kuka',lin('#3a3a3a'),.3,1);cijev([(0,.06,.80),(0,-.03,.79),(0,-.05,.75)],.013,kv)
def svj():
    sunce((.62,.75,-.62),3.1,(1,.93,.82),6);l=bpy.data.lights.new('F','AREA');l.energy=26;l.size=3;l.color=(.7,.82,1);o=bpy.data.objects.new('F',l);bpy.context.collection.objects.link(o);o.location=(2.5,-3,.5);o.rotation_mode='QUATERNION';o.rotation_quaternion=(-o.location).to_track_quat('-Z','Y')
# Render jednom po razdoblju: bijeli dres (osvjetljenje i nabori) i karta kroja; boje klubova dodaje oboji.py
def kroj(e):
    f=f'{IZ}/kroj-{e}.json'
    if not os.path.exists(f): scena(100,100,1);json.dump(saij(e),open(f,'w'))
    return json.load(open(f))
for e in ERE:
    kr=kroj(e)
    for dio in('bijeli','karta'):
        s=scena(660,726,UZ if dio=='bijeli' else 8,jacina=.8);kamera((0,-9,.04),(0,0,.04),orto=2.02);bpy.context.scene.camera.data.sensor_fit='VERTICAL';svj()
        bpy.ops.mesh.primitive_plane_add(size=8,location=(0,.10,0),rotation=(math.pi/2,0,0));p=bpy.context.object;p.is_shadow_catcher=True
        K['X']=['x',1,'#e9e9e9','#e9e9e9','','#fff'];obuci('X',e,kr)
        if dio=='karta':
            p.hide_render=True;s.cycles.use_denoising=False;s.view_settings.view_transform='Raw';s.view_settings.look='None';s.render.image_settings.file_format='OPEN_EXR';s.render.image_settings.color_depth='32'
            for m in bpy.data.materials:
                if not m.use_nodes: continue
                n=m.node_tree;em=n.nodes.new('ShaderNodeEmission');iz=next(q for q in n.nodes if q.type=='OUTPUT_MATERIAL')
                if m.name.startswith('t'):
                    uv=n.nodes.new('ShaderNodeUVMap');v=n.nodes.new('ShaderNodeVectorMath');v.operation='MULTIPLY_ADD';v.inputs[1].default_value=(.25,.25,0);v.inputs[2].default_value=(.5,.5,.1);n.links.new(uv.outputs[0],v.inputs[0]);n.links.new(v.outputs[0],em.inputs[0])
                else: em.inputs[0].default_value=(0,0,.5 if m.name.startswith('ov') else .9,1)
                n.links.new(em.outputs[0],iz.inputs[0])
        rendaj(f'{IZ}/{dio}-{e}.'+('png' if dio=='bijeli' else 'exr'))
