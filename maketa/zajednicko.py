# Zajedničke stvari za sve rendere makete (Blender 5 kao Python modul: pip install bpy)
import bpy,math,random
from mathutils import Vector
def scena(w,h,uz=96,prozirno=True,jacina=1.0,ton='AgX'):
    bpy.ops.wm.read_factory_settings(use_empty=True);s=bpy.context.scene;s.render.engine='CYCLES';c=s.cycles;c.device='CPU';c.samples=uz;c.use_denoising=True;c.denoiser='OPENIMAGEDENOISE';c.use_adaptive_sampling=True;c.adaptive_threshold=.03;c.max_bounces=6;c.caustics_reflective=c.caustics_refractive=False
    r=s.render;r.resolution_x,r.resolution_y=w,h;r.film_transparent=prozirno;r.threads_mode='AUTO';r.image_settings.file_format='PNG';r.image_settings.color_mode='RGBA' if prozirno else 'RGB'
    s.view_settings.view_transform=ton
    if ton=='AgX': s.view_settings.look='AgX - Medium High Contrast'
    W=bpy.data.worlds.new('W');s.world=W;W.use_nodes=True;W.node_tree.nodes['Background'].inputs[0].default_value=(.62,.74,.92,1);W.node_tree.nodes['Background'].inputs[1].default_value=.55*jacina
    return s
def sunce(smjer=(-.55,.45,-.75),jac=3.6,boja=(1,.88,.7),kut=3):
    l=bpy.data.lights.new('S','SUN');l.energy=jac;l.color=boja;l.angle=math.radians(kut);o=bpy.data.objects.new('S',l);bpy.context.collection.objects.link(o);o.rotation_mode='QUATERNION';o.rotation_quaternion=Vector(smjer).to_track_quat('-Z','Y');return o
def kamera(poz,cilj,fov=None,orto=None):
    c=bpy.data.cameras.new('K');o=bpy.data.objects.new('K',c);bpy.context.collection.objects.link(o);o.location=poz;o.rotation_mode='QUATERNION';o.rotation_quaternion=(Vector(cilj)-Vector(poz)).to_track_quat('-Z','Y')
    if orto: c.type='ORTHO';c.ortho_scale=orto
    elif fov: c.angle=math.radians(fov)
    bpy.context.scene.camera=o;return o
def lin(h):
    h=h.lstrip('#');h=''.join(x*2 for x in h) if len(h)==3 else h;f=lambda v:(v/12.92 if v<=.04045 else ((v+.055)/1.055)**2.4);return tuple(f(int(h[i:i+2],16)/255) for i in(0,2,4))+(1,)
class Mat:
    """mali pomoćnik za čvorove materijala"""
    def __init__(s,ime,boja=(.8,.8,.8,1),hrap=.5,metal=0,**k):
        s.m=bpy.data.materials.new(ime);s.m.use_nodes=True;s.t=s.m.node_tree;s.b=next(n for n in s.t.nodes if n.type=='BSDF_PRINCIPLED');s.b.inputs['Base Color'].default_value=boja;s.b.inputs['Roughness'].default_value=hrap;s.b.inputs['Metallic'].default_value=metal
        for a,v in k.items(): s.b.inputs[a.replace('_',' ')].default_value=v
    def n(s,tip,**k):
        x=s.t.nodes.new(tip)
        for a,v in k.items():
            if a.startswith('i_'): x.inputs[a[2:].replace('_',' ')].default_value=v
            else: setattr(x,a,v)
        return x
    def v(s,a,b): s.t.links.new(a,b)
    def koord(s,skala=(1,1,1),objekt=True):
        c=s.n('ShaderNodeTexCoord');m=s.n('ShaderNodeMapping');m.inputs['Scale'].default_value=skala;s.v(c.outputs['Object' if objekt else 'Generated'],m.inputs[0]);return m.outputs[0]
    def sum(s,sk,det=4,raz=.5,koord=None,dist=0):
        x=s.n('ShaderNodeTexNoise');x.inputs['Scale'].default_value=sk;x.inputs['Detail'].default_value=det;x.inputs['Roughness'].default_value=raz;x.inputs['Distortion'].default_value=dist
        if koord: s.v(koord,x.inputs['Vector'])
        return x.outputs[0]
    def rampa(s,ulaz,*st):
        r=s.n('ShaderNodeValToRGB');e=r.color_ramp.elements
        while len(e)<len(st): e.new(.5)
        for x,(p,c) in zip(e,st): x.position=p;x.color=c if len(c)==4 else (*c,1)
        s.v(ulaz,r.inputs[0]);return r.outputs[0]
    def mijesaj(s,f,a,b,nacin='MIX'):
        x=s.n('ShaderNodeMix',data_type='RGBA',blend_type=nacin);I=[i for i in x.inputs if i.type=='RGBA'];F=x.inputs[0]
        s.v(f,F) if hasattr(f,'links') else setattr(F,'default_value',f)
        for i,c in zip(I,(a,b)): s.v(c,i) if hasattr(c,'links') else setattr(i,'default_value',c)
        return next(o for o in x.outputs if o.type=='RGBA')
    def ispup(s,visina,jac=.3,ud=.02):
        x=s.n('ShaderNodeBump');x.inputs['Strength'].default_value=jac;x.inputs['Distance'].default_value=ud;s.v(visina,x.inputs['Height']);s.v(x.outputs[0],s.b.inputs['Normal']);return x
    def boja(s,o): s.v(o,s.b.inputs['Base Color'])
    def hrap(s,o): s.v(o,s.b.inputs['Roughness'])
def daj(o,m): o.data.materials.clear();o.data.materials.append(m.m if isinstance(m,Mat) else m);return o
def kocka(dim,poz=(0,0,0),m=None,rub=.01,seg=3,rot=(0,0,0)):
    bpy.ops.mesh.primitive_cube_add(size=1,location=poz,rotation=rot);o=bpy.context.object;o.scale=dim;bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
    if rub: b=o.modifiers.new('b','BEVEL');b.width=rub;b.segments=seg
    for p in o.data.polygons: p.use_smooth=True
    if rub: o.modifiers.new('w','WEIGHTED_NORMAL')
    return daj(o,m) if m else o
def kugla(r,poz,m=None,sk=(1,1,1),seg=48):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r,location=poz,segments=seg,ring_count=seg//2);o=bpy.context.object;o.scale=sk
    for p in o.data.polygons: p.use_smooth=True
    return daj(o,m) if m else o
def valjak(r,h,poz,m=None,rot=(0,0,0),v=48,rub=0):
    bpy.ops.mesh.primitive_cylinder_add(radius=r,depth=h,location=poz,rotation=rot,vertices=v);o=bpy.context.object
    if rub: b=o.modifiers.new('b','BEVEL');b.width=rub;b.segments=3
    for p in o.data.polygons: p.use_smooth=len(p.vertices)<6 or bool(rub)
    return daj(o,m) if m else o
def okretaj(profil,m=None,seg=64,poz=(0,0,0),sk=(1,1,1)):
    """tokareni oblik: profil je lista (r,z)"""
    V=[];Fc=[];n=len(profil)
    for i in range(seg):
        a=2*math.pi*i/seg
        for r,z in profil: V.append((r*math.cos(a),r*math.sin(a),z))
    for i in range(seg):
        for j in range(n-1): a=i*n+j;b=((i+1)%seg)*n+j;Fc.append((a,b,b+1,a+1))
    me=bpy.data.meshes.new('t');me.from_pydata(V,[],Fc);me.update();o=bpy.data.objects.new('t',me);bpy.context.collection.objects.link(o);o.location=poz;o.scale=sk
    for p in me.polygons: p.use_smooth=True
    s=o.modifiers.new('s','SUBSURF');s.levels=s.render_levels=2
    return daj(o,m) if m else o
def drvo(ime='drvo',svijetlo='#dcb98a',tamno='#b98a57',smjer=(1,1,.12),sk=9,lak=.35):
    m=Mat(ime,hrap=.45,Coat_Weight=lak,Coat_Roughness=.18);k=m.koord(smjer);g=m.sum(sk,6,.55,k,1.2);m.boja(m.rampa(g,(.35,lin(tamno)),(.62,lin(svijetlo))));m.ispup(g,.08,.01);return m
def lak(ime,boja,oguljeno=.35,ispod='#caa273',sk=7):
    """ručno nanesena boja s tragovima kista i oguljenim mjestima do drva ili lima"""
    m=Mat(ime,hrap=.38,Coat_Weight=.4,Coat_Roughness=.22);k=m.koord();ob=m.n('ShaderNodeObjectInfo');mu=m.n('ShaderNodeMath',operation='MULTIPLY',i_1=None) if False else m.n('ShaderNodeMath',operation='MULTIPLY');mu.inputs[1].default_value=37;m.v(ob.outputs['Random'],mu.inputs[0]);ko=m.n('ShaderNodeCombineXYZ');[m.v(mu.outputs[0],ko.inputs[i]) for i in range(3)];m.v(ko.outputs[0],k.node.inputs['Location'])
    c=lin(boja);t=m.sum(sk*.7,3,.5,k);varij=m.mijesaj(t,tuple(x*.8 for x in c[:3])+(1,),tuple(min(1,x*1.12) for x in c[:3])+(1,))
    o=m.sum(sk,9,.68,k,.4);f=m.rampa(o,(.70-.16*oguljeno,(0,0,0,1)),(.72-.16*oguljeno,(1,1,1,1)));m.boja(m.mijesaj(f,varij,lin(ispod)));kist=m.sum(26,3,.6,m.koord((1,1,.15)));m.ispup(kist,.12,.006);return m
def rendaj(put): bpy.context.scene.render.filepath=put;bpy.ops.render.render(write_still=True)
