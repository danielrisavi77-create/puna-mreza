# Lopta-svijet za Svjetsku mrežu: kontinenti od travnjaka na kožnoj lopti.
# python3 maketa/svijet.py teksture ne_50m_land.geojson /tmp/sv ; python3 maketa/svijet.py slika|film /tmp/sv
import sys,json,math,os,pathlib,numpy as np
K=pathlib.Path(__file__).resolve().parent.parent;nacin=sys.argv[1];D=sys.argv[-1]
if nacin=='teksture':
    from PIL import Image,ImageDraw,ImageFilter
    W,H=4096,2048;m=Image.new('L',(W,H),0);d=ImageDraw.Draw(m)
    for f in json.load(open(sys.argv[2]))['features']:
        g=f['geometry']
        for P in(g['coordinates'] if g['type']=='MultiPolygon' else [g['coordinates']]):
            for i,r in enumerate(P):
                if len(r)>3: d.polygon([((x+180)/360*W,(90-y)/180*H) for x,y in r],fill=0 if i else 255)
    d.rectangle((0,int(H*.835),W,H),fill=0)
    kop=np.asarray(m.filter(ImageFilter.GaussianBlur(2.2)),float)/255;kop=np.clip((kop-.35)/.3,0,1)
    lo=(np.arange(W)+.5)/W*2*np.pi-np.pi;la=np.pi/2-(np.arange(H)+.5)/H*np.pi;lo,la=np.meshgrid(lo,la);X=np.stack([np.cos(la)*np.cos(lo),np.cos(la)*np.sin(lo),np.sin(la)],-1).astype(np.float32)
    # ploče krnjeg ikosaedra: 12 peterokuta i 20 šesterokuta
    p=(1+5**.5)/2;V=np.array([v for a in(-1,1) for b in(-p,p) for v in((0,a,b),(a,b,0),(b,0,a))],float);V/=np.linalg.norm(V[0])
    dd=V@V.T;c=sorted(set(np.round(dd.ravel(),4)))[-2];F=[V[i]+V[j]+V[k] for i in range(12) for j in range(i) for k in range(j) if min(dd[i,j],dd[j,k],dd[i,k])>c-.01];F=np.array(F);F/=np.linalg.norm(F,axis=1)[:,None]
    a=.31;R=np.array([[math.cos(a),0,math.sin(a)],[0,1,0],[-math.sin(a),0,math.cos(a)]]);N=np.concatenate([V/2.327,F/2.267])@R.T*2.3
    s=np.full((H,W),-9.,np.float32);s2=s.copy();ix=np.zeros((H,W),int)
    for i,n in enumerate(N):
        q=X@n.astype(np.float32);v=q>s;s2=np.where(v,s,np.maximum(s2,q));ix=np.where(v,i,ix);s=np.where(v,q,s)
    sav=s-s2;zl=np.clip(sav/.02,0,1)**.5;rg=np.random.default_rng(4)
    def sum_(n,z): a=Image.fromarray((rg.random((n//2,n))*255).astype('uint8')).resize((W,H),Image.BICUBIC);return np.asarray(a,float)/255-.5
    zr=sum_(1800,1);mrlj=sum_(70,1)
    # trava bez rastezanja na polovima
    t=np.asarray(Image.open(K/'docs/m/trava.webp').convert('RGB'),float)/255;n=t.shape[0];T=np.zeros((H,W,3));w=np.abs(X)**6;w/=w.sum(-1,keepdims=True);st=1500
    for i,(u,v) in enumerate(((1,2),(0,2),(0,1))): T+=w[...,i:i+1]*t[(X[...,v]*st).astype(int)%n,(X[...,u]*st).astype(int)%n]
    L=T.mean(-1);tr=np.clip((T*[1.08,1.12,.8])*1.2*(1+.35*mrlj[...,None]),0,1)
    koza=np.where((ix<12)[...,None],np.array([.035,.042,.05]),np.array([.9,.9,.87]))*(1+.05*zr[...,None]+.08*mrlj[...,None])*(.35+.65*zl[...,None])
    k=kop[...,None];C=koza*(1-k)+tr*k;obala=np.clip(1-np.abs(kop-.5)*2.4,0,1)[...,None];C=C*(1-.55*obala)
    Image.fromarray((np.clip(C,0,1)*255).astype('uint8')).save(D+'/boja.png')
    vis=(1-kop)*(.30*zl+.02*zr)+kop*(.52+.48*L);Image.fromarray((np.clip(vis,0,1)*65535).astype('uint16')).save(D+'/visina.png');Image.fromarray((kop*255).astype('uint8')).save(D+'/kopno.png');sys.exit()
import bpy
bpy.ops.wm.read_factory_settings(use_empty=True);S=bpy.context.scene;S.render.engine='CYCLES';S.cycles.device='CPU';S.cycles.use_denoising=True;S.render.use_persistent_data=True
V=int(os.getenv('V','900'));S.cycles.samples=int(os.getenv('U','48'));S.render.resolution_x=S.render.resolution_y=V;S.render.film_transparent=True;S.view_settings.view_transform='AgX';S.view_settings.look='AgX - Medium High Contrast'
bpy.ops.mesh.primitive_uv_sphere_add(segments=1024,ring_count=512,radius=1);b=bpy.context.object;bpy.ops.object.shade_smooth()
im=lambda f,boja:(lambda i:(setattr(i.colorspace_settings,'name','sRGB' if boja else 'Non-Color'),i)[1])(bpy.data.images.load(f'{D}/{f}.png'))
tx=bpy.data.textures.new('v','IMAGE');tx.image=im('visina',0);dm=b.modifiers.new('d','DISPLACE');dm.texture=tx;dm.texture_coords='UV';dm.strength=.05;dm.mid_level=.3
M=bpy.data.materials.new('m');M.use_nodes=True;n=M.node_tree.nodes;l=M.node_tree.links;P=n['Principled BSDF']
def sl(f,c): t=n.new('ShaderNodeTexImage');t.image=im(f,c);t.interpolation='Cubic';return t
bo,vi,ko=sl('boja',1),sl('visina',0),sl('kopno',0);l.new(bo.outputs[0],P.inputs['Base Color']);bm=n.new('ShaderNodeBump');bm.inputs['Strength'].default_value=.9;bm.inputs['Distance'].default_value=.02;l.new(vi.outputs[0],bm.inputs['Height']);l.new(bm.outputs[0],P.inputs['Normal'])
mr=n.new('ShaderNodeMapRange');mr.inputs['To Min'].default_value=.34;mr.inputs['To Max'].default_value=.95;l.new(ko.outputs[0],mr.inputs[0]);l.new(mr.outputs[0],P.inputs['Roughness']);b.data.materials.append(M)
def sv(x,e,v,c):
    L=bpy.data.lights.new('l','AREA');L.energy=e;L.size=v;L.color=c;o=bpy.data.objects.new('l',L);S.collection.objects.link(o);o.location=x;t=o.constraints.new('TRACK_TO');t.target=b;t.track_axis='TRACK_NEGATIVE_Z';t.up_axis='UP_Y'
sv((-3.2,-3.4,3.4),330,1.2,(1,.96,.88));sv((3.6,1.8,2.2),420,1,(.72,.85,1));sv((-2.5,2.6,-.6),160,1.2,(1,.78,.4));sv((1.5,-4,-2),25,3,(.6,.9,.7))
w=bpy.data.worlds.new('w');S.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.03,.045,.04,1)
c=bpy.data.objects.new('c',bpy.data.cameras.new('c'));S.collection.objects.link(c);S.camera=c;c.location=(0,-6.6,1.1);c.data.lens=100;t=c.constraints.new('TRACK_TO');t.target=b;t.track_axis='TRACK_NEGATIVE_Z';t.up_axis='UP_Y'
b.rotation_mode='XYZ';kut=lambda st:(math.radians(34),0,math.radians(st))
if nacin=='slika': b.rotation_euler=kut(float(os.getenv('KUT','75')));S.render.filepath=D+'/lopta.png';bpy.ops.render.render(write_still=True)
else:
    N=int(os.getenv('N','240'))
    for i in range(int(os.getenv('OD','0')),N,int(os.getenv('KORAK','1'))):
        f=f'{D}/f/{i:04}.png'
        if os.path.exists(f): continue
        b.rotation_euler=kut(75+360*i/N);S.render.filepath=f;bpy.ops.render.render(write_still=True)
