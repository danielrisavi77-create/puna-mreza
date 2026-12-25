# Kadrovi navijača koji skaču, u petlji: python3 pokret.py <mapa> <s|m|r> <uzorci> <mjerilo> [sloj|slika]
# Mirni dio (nebo, daleka tribina) renderira se jednom; dalje samo donji dio slike s našim redovima.
import os,sys,math,random
os.environ['SAMO_SCENA']='1'
from tribina import *
N=16;os.makedirs(IZ,exist_ok=True);r=s.render;r.use_persistent_data=True;s.cycles.use_animated_seed=False;P=random.Random(5);F=[]
for o in SVI[:NAS]:
    vrsta=P.random();F.append((o,o.location.copy(),o.rotation_euler.copy(),o.scale.copy(),P.gauss(0,.09)+(0 if o.location.x<0 else .5),.24*P.uniform(.7,1.1) if vrsta<.68 else .02,P.uniform(.03,.07)))
def poza(t):
    for o,l,e,k,f,v,n in F:
        a=2*math.pi*(t+f);u=(t+f)%1;h=4*u*(1-u) if v>.1 else .5+.5*math.sin(a)
        c=max(0,1-h*7)*(.045 if v>.1 else 0);o.location=(l.x+n*.6*math.sin(a),l.y,l.z+v*h);o.rotation_euler=(e.x+.04*math.cos(a)*(v>.1),e.y+n*math.sin(a),e.z);o.scale=(k.x*(1+c*.5),k.y*(1+c*.5),k.z*(1-c))
def slika(f):
    if os.path.exists(f): return
    r.image_settings.file_format='PNG';r.filepath=f;bpy.ops.render.render(write_still=True)
b=s.world.node_tree.nodes['Background']
if sys.argv[5:]==['sloj']:   # slojevi za najavni video
    v=bpy.context.view_layer;gl=bpy.data.materials.new('glina');gl.use_nodes=True;gl.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(.42,.42,.43,1);gl.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value=.9
    L=[o for o in bpy.data.objects if o.type=='LIGHT'];st=b.inputs[1].default_value;bo=tuple(b.inputs[0].default_value)
    poza(0)
    for o in L:o.hide_render=True
    b.inputs[0].default_value=(.5,.53,.58,1);b.inputs[1].default_value=.9;v.material_override=gl;slika(IZ+'/1-glina.png');v.material_override=None;slika(IZ+'/2-boje.png')
    b.inputs[0].default_value=bo;b.inputs[1].default_value=st
    for o in L:o.hide_render=o.name.startswith('rub')
    slika(IZ+'/3-svjetla.png')
    for o in L:o.hide_render=False
poza(0);slika(IZ+'/pod.png')
if not os.path.exists(IZ+'/pod.exr'): dubina(IZ+'/pod.exr');json.dump(lampe(),open(IZ+'/pod.json','w'))
if sys.argv[5:]==['slika']: sys.exit()
r.use_border=True;r.use_crop_to_border=False;r.border_min_x=0;r.border_max_x=1;r.border_min_y=0;r.border_max_y={'m':.46,'s':.60,'r':.46}[VR]
for i in range(N): poza(i/N);slika(f'{IZ}/k{i:02d}.png')
