# Pravi ljudski likovi za tribinu: slobodna (CC0) mreža tijela iz projekta MakeHuman, vlastite poze, odjeća i šalovi
import sys,os,json,gzip;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));from zajednicko import *
import numpy as np
MH=os.environ.get('MH','/home/claude/mh/mpfb2/src/mpfb/data')
def ucitaj():
    V=[];F=[];G=[];g='';gv={}
    for l in open(f'{MH}/3dobjs/base.obj'):
        if l[:2]=='v ': V.append([float(x) for x in l.split()[1:4]])
        elif l[:2]=='g ': g=l.split()[1]
        elif l[:2]=='f ':
            q=[int(t.split('/')[0])-1 for t in l.split()[1:]];gv.setdefault(g,set()).update(q)
            if g=='body': F.append(tuple(q))
    return np.array(V),F,{k:np.array(sorted(v)) for k,v in gv.items()}
BV,BF,GV=ucitaj();RIG=json.load(open(f'{MH}/rigs/standard/rig.game_engine.json'));RIG=RIG.get('bones',RIG);WG=json.load(open(f'{MH}/rigs/standard/weights.game_engine.json'))['weights']
def meta(ime):
    I=[];D=[]
    for l in gzip.open(f'{MH}/targets/macrodetails/{ime}.target.gz','rt'):
        p=l.split()
        if len(p)==4 and p[0]!='#': I.append(int(p[0]));D.append([float(x) for x in p[1:]])
    return np.array(I,int),np.array(D,float).reshape(-1,3)
def tijelo(m=.8,star=.2,tez=.5,mis=.5):
    V=BV.copy()
    for sp,a in(('male',m),('female',1-m)):
        for dob,b in(('young',1-star),('old',star)):
            if a*b<.01: continue
            i,d=meta(f'caucasian-{sp}-{dob}');V[i]+=d*a*b
            for te,c in(('averageweight',1-abs(tez*2-1)),('maxweight',max(0,tez*2-1)),('minweight',max(0,1-tez*2))):
                for mu,e in(('averagemuscle',1-abs(mis*2-1)),('maxmuscle',max(0,mis*2-1)),('minmuscle',max(0,1-mis*2))):
                    if c*e>.01: i,d=meta(f'universal-{sp}-{dob}-{mu}-{te}');V[i]+=d*a*b*c*e
    return V
def rot(o,k):
    o=o/np.linalg.norm(o);K=np.array([[0,-o[2],o[1]],[o[2],0,-o[0]],[-o[1],o[0],0]]);return np.eye(3)+math.sin(k)*K+(1-math.cos(k))*K@K
def izmedu(a,b):
    a=a/np.linalg.norm(a);b=np.array(b,float);b/=np.linalg.norm(b);c=np.cross(a,b);s=np.linalg.norm(c)
    return np.eye(3) if s<1e-6 else rot(c,math.atan2(s,a@b))
def kost(V,b,kraj):
    r=RIG[b][kraj];s=r.get('strategy')
    if s=='CUBE': return V[GV[r['cube_name']]].mean(0)
    if s=='VERTEX': return V[r['vertex_index']]
    if s=='MEAN': return V[r['vertex_indices']].mean(0)
    p=r['default_position'];return np.array([p[0],p[2],-p[1]])*10
RED=[];
def _r(b):
    p=RIG[b]['parent']
    if p and p not in RED: _r(p)
    if b not in RED: RED.append(b)
for b in RIG: _r(b)
def poziraj(V,smj,saka=0,okr=None):
    """smj: kost -> smjer u koji gleda; okr: kost -> (os, kut) dodatno; saka: 0 otvorena, 1 stisnuta"""
    H={b:kost(V,b,'head') for b in RIG};T={b:kost(V,b,'tail') for b in RIG};M={};okr=okr or {}
    for b in RED:
        p=RIG[b]['parent'];R,t=M[p] if p else (np.eye(3),np.zeros(3));h=R@H[b]+t;d=R@(T[b]-H[b]);X=np.eye(3)
        if b in smj: X=izmedu(d,smj[b])
        if b in okr: X=rot(np.array(okr[b][0],float),okr[b][1])@X
        s=b[-1]
        if saka and b[:-5] in('index','middle','ring','pinky','thumb') and s in 'lr':
            f=R@(T[b]-H[b]);n=R@np.cross(T[f'middle_01_{s}']-H[f'middle_01_{s}'],H[f'pinky_01_{s}']-H[f'index_01_{s}'])*(1 if s=='l' else -1);o=np.cross(f,n);X=rot(o,(1.15 if b[:5]!='thumb' else .45)*saka)
        R2=X@R;M[b]=(R2,h-R2@H[b])
    U=np.zeros_like(V);W=np.zeros(len(V))
    for b,l in WG.items():
        i=np.array([x[0] for x in l],int);w=np.array([x[1] for x in l]);R,t=M[b];np.add.at(U,i,w[:,None]*(V[i]@R.T+t));np.add.at(W,i,w)
    ok=W>.01;U[ok]/=W[ok][:,None];U[~ok]=V[~ok];return U,{b:M[b][0]@H[b]+M[b][1] for b in RIG},{b:M[b][0]@T[b]+M[b][1] for b in RIG}
NB=max(max(f) for f in BF)+1
def tez_(ime): 
    w=np.zeros(len(BV))
    for b in WG:
        if any(b.startswith(q) for q in ime):
            for i,x in WG[b]: w[i]+=x
    return w[:NB]
WGL=tez_(['head']);WVR=tez_(['neck']);WSA=tez_(['hand','index','middle','ring','pinky','thumb']);WNO=tez_(['thigh','calf']);WST=tez_(['foot','ball'])
E=np.array([(f[i],f[(i+1)%len(f)]) for f in BF for i in range(len(f))])
def susjed(U,x):
    S=np.zeros_like(U);n=np.zeros(NB);np.add.at(S,E[:,0],U[E[:,1]]);np.add.at(S,E[:,1],U[E[:,0]]);np.add.at(n,E[:,0],1);np.add.at(n,E[:,1],1);return S/np.maximum(n,1)[:,None]
def normale(U):
    N=np.zeros_like(U);Q=np.array([f if len(f)==4 else (*f,f[0]) for f in BF]);n=np.cross(U[Q[:,2]]-U[Q[:,0]],U[Q[:,3]]-U[Q[:,1]])
    for j in range(4): np.add.at(N,Q[:,j],n)
    return N/np.maximum(np.linalg.norm(N,axis=1),1e-9)[:,None]
def sumv(U,s,sj): # glatki šum
    r=np.random.RandomState(sj);o=0
    for k in range(7): d=r.normal(size=3);o=o+np.sin(U@(d/np.linalg.norm(d))*s*r.uniform(.6,1.6)+r.uniform(0,6.3))
    return o/7
def pletivo(ime,A,B,uz=1,os_i=0,sk=9,sirina=.5):
    """šal ili kapa: pruge klupskih boja i pletena površina"""
    m=Mat(ime,hrap=.95,Sheen_Weight=.5);uv=m.n('ShaderNodeUVMap');s=m.n('ShaderNodeSeparateXYZ');m.v(uv.outputs[0],s.inputs[0]);w=m.n('ShaderNodeMath',operation='MULTIPLY');w.inputs[1].default_value=sk;m.v(s.outputs[os_i],w.inputs[0]);f=m.n('ShaderNodeMath',operation='FRACT');m.v(w.outputs[0],f.inputs[0]);g=m.n('ShaderNodeMath',operation='GREATER_THAN');g.inputs[1].default_value=sirina;m.v(f.outputs[0],g.inputs[0]);m.boja(m.mijesaj(g.outputs[0],lin(A),lin(B)))
    v=m.n('ShaderNodeTexWave');v.inputs['Scale'].default_value=60;m.v(uv.outputs[0],v.inputs[0]);m.ispup(v.outputs[1],.35,.004);return m
def tk(ime,boja,hrap=.75,sj=0,nabor=.5,sk=5):
    m=Mat(ime,hrap=hrap,Sheen_Weight=.15);k=m.koord();c=lin(boja);t=m.sum(3,3,.5,k);m.boja(m.mijesaj(t,tuple(x*.7 for x in c[:3])+(1,),c));m.ispup(m.sum(sk,4,.55,m.koord((1,1,.45)),.9),nabor,.05);return m
def koza(): m=Mat('koza',lin('#c98f73'),.5,Subsurface_Weight=.15,Subsurface_Scale=.02);m.b.inputs['Subsurface Radius'].default_value=(1,.3,.15);return m
def kosa(b): m=Mat('kosa',hrap=.6);k=m.koord((14,14,2.2));t=m.sum(5,5,.7,k,.6);c=lin(b);m.boja(m.mijesaj(t,tuple(x*.35 for x in c[:3])+(1,),tuple(min(1,x*1.7) for x in c[:3])+(1,)));m.ispup(t,.9,.03);return m
def covjek(ime,V,smj,saka=1,okr=None,jakna='#22262e',hlace='#20283a',glava='kapa',A='#fff',B='#b11',sal=None,kratki=False,sj=1,grubo=0,kosab='#2a1c12'):
    U,Hh,Tt=poziraj(V,smj,saka,okr);U=U[:NB];V0=V[:NB]
    vr=V[:NB];hz=Hh['pelvis'];y=V0[:,1];ylo=V0[GV['joint-pelvis']] if False else None
    hip=kost(V,'thigh_l','head')[1]
    LA=tez_(['lowerarm']) if kratki else 0
    gl=WGL>.5;sa=WSA>.55
    if kratki: sa=(WSA+LA)>.6
    st=WST>.55;no=(y<hip-.55)&~st&~sa&(np.abs(V0[:,0])<2.4);vr_=(WGL+WVR>.62)&~gl;ja=~gl&~sa&~st&~no&~vr_
    # odjeća: zagladi mišiće, napuhni, dodaj nabore
    S=U.copy()
    for _ in range(14): S=np.where(ja[:,None]|no[:,None],susjed(S,None),S)
    N=normale(S);deb=np.where(ja,.36 if not kratki else .13,0)+np.where(no,.24,0)+np.where(st,.12,0);nab=np.where(ja,.13 if not kratki else .05,np.where(no,.05,0));S=S+N*(deb+nab*sumv(S,3.6,sj)+nab*.8*sumv(S,8,sj+9))[:,None]
    # glava: kapa, kapuljača, šilterica ili kratka kosa
    hy=V0[gl];vrh=hy[:,1].max();dno=hy[:,1].min();zc=hy[:,2].mean();rel=(V0[:,1]-dno)/(vrh-dno);nag=(V0[:,2]-zc)/1.0
    N2=normale(U);kap=np.zeros(NB,bool)
    if glava in('kapa','silt'): kap=gl&(rel>.60+.10*nag);S[kap]=(U+N2*(.13+.03*sumv(U,9,sj))[:,None])[kap] if False else (U+N2*(.13+.03*sumv(U,9,sj))[:,None])[kap]
    if glava=='kosa': kap=gl&(rel>.56+.20*np.clip(nag,-1.2,1)+.03*sumv(V0,9,sj))&~((np.abs(V0[:,0])>.62)&(rel<.62));S[kap]=(U+N2*(.11+.05*sumv(U,12,sj))[:,None])[kap]
    if glava=='kapuljaca':
        kap=(gl&(nag<.55)&(rel>.02))|(gl&(rel>.80));T=U.copy()
        for _ in range(10): T=np.where(kap[:,None],susjed(T,None),T)
        S[kap]=(T+N2*(.34+.06*sumv(U,4,sj))[:,None])[kap]
    uho=None
    reg=np.zeros(NB,int);reg[ja]=1;reg[no]=2;reg[st]=3;reg[kap]=4
    P=np.stack([S[:,0],-S[:,2],S[:,1]],1)*.1;me=bpy.data.meshes.new(ime);me.from_pydata(P.tolist(),[],BF);me.polygons.foreach_set('use_smooth',[True]*len(BF))
    rf=reg[np.array([f[:3] for f in BF])];me.polygons.foreach_set('material_index',np.median(rf,axis=1).astype(int).tolist())
    uv=me.uv_layers.new(name='UVMap');li=np.zeros(len(me.loops),int);me.loops.foreach_get('vertex_index',li);h=np.stack([np.arctan2(P[li,0],P[li,1])*.2,(P[li,2]-dno*.1)/((vrh-dno)*.1)],1).ravel();uv.data.foreach_set('uv',h)
    jk=tk(ime+'j',jakna,.72 if not kratki else .85,sj,.55 if not kratki else .35)
    kp={'kapa':lambda:pletivo(ime+'k',A,B,1,1,3.2,.45),'silt':lambda:tk(ime+'k',A,.8,0,.1),'kosa':lambda:kosa(kosab),'kapuljaca':lambda:jk}[glava]()
    for m in(koza(),jk,tk(ime+'h',hlace,.85),Mat('cip',lin('#1a1a1a'),.6),kp): me.materials.append(m.m)
    K=[me]
    def dodaj(Vv,Ff,mat,uvv):
        q=bpy.data.meshes.new(ime+'x');q.from_pydata([tuple(v) for v in Vv],[],Ff);q.polygons.foreach_set('use_smooth',[True]*len(Ff));l=q.uv_layers.new(name='UVMap')
        for lo in q.loops: l.data[lo.index].uv=uvv[lo.vertex_index]
        q.materials.append(mat.m);K.append(q)
    b=lambda p:np.array([p[0],-p[2],p[1]])*.1
    if glava=='kapa': # cof i zavrnuti rub
        c=np.array([0,-(zc-.1),vrh+.32])*.1;c=b(U[gl][np.argmax(V0[gl][:,1])])+np.array([0,.0,.032]);n=14;Vv=[];Ff=[];rr=np.random.RandomState(sj)
        for i in range(9):
            for j in range(n): a=math.pi*i/8;q=2*math.pi*j/n;r=.043*(1+.13*rr.normal()) ;Vv.append(c+r*np.array([math.sin(a)*math.cos(q),math.sin(a)*math.sin(q),math.cos(a)]))
        Ff=[(i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j) for i in range(8) for j in range(n)];dodaj(Vv,Ff,pletivo(ime+'c',B,B),[(0,0)]*len(Vv))
    if sal=='vrat': # omotan oko vrata
        R=[];c=b((Hh['neck_01']*.45+Hh['head']*.55));n,k=40,10;Vv=[];Ff=[];uu=[]
        for i in range(n):
            a=2*math.pi*i/n;rr=.088+.010*math.sin(a*3+sj);
            for j in range(k): q=2*math.pi*j/k;Vv.append(c+np.array([math.cos(a)*(rr+.030*math.cos(q)),math.sin(a)*(rr+.03*math.cos(q))+.004,-.012+.044*math.sin(q)+.012*math.sin(a*2+sj)]));uu.append((i/n*1.0,j/k))
        Ff=[(i*k+j,((i+1)%n)*k+j,((i+1)%n)*k+(j+1)%k,i*k+(j+1)%k) for i in range(n) for j in range(k)];dodaj(Vv,Ff,pletivo(ime+'s',A,B,1,0,8),uu)
    if sal=='gore': # razapet među rukama
        L=b(Tt['hand_l']*.75+Hh['hand_l']*.25);D=b(Tt['hand_r']*.75+Hh['hand_r']*.25);n,k=60,7;Vv=[];uu=[]
        for i in range(n+1):
            t=-.16+1.32*i/n;w=.20
            for j in range(k):
                z=j/(k-1)
                if 0<=t<=1: st_=1-.62*math.exp(-min(t,1-t)*14);p=L+(D-L)*t+np.array([0,0,-.17*4*t*(1-t)*(1-.25*z)])
                else: e=(-t if t<0 else t-1);st_=.55;p=(L if t<0 else D)+np.array([(D-L)[0]*(.10*(-1 if t<0 else 1))*min(1,e*9)*.35,0,-e*1.5])
                Vv.append(p+np.array([0,.022*math.sin(t*19+z*4+sj)+.012*math.sin(t*41),(z-.5)*-w*st_]) if 0<=t<=1 else p+np.array([(z-.5)*w*.7,.02*math.sin(z*7+t*20),0]));uu.append((t,z))
        Ff=[(i*k+j,i*k+j+1,(i+1)*k+j+1,(i+1)*k+j) for i in range(n) for j in range(k-1)];dodaj(Vv,Ff,pletivo(ime+'s',A,B,1,0,9),uu)
    ob=[]
    for q in K: o=bpy.data.objects.new(q.name,q);bpy.context.collection.objects.link(o);ob.append(o)
    bpy.ops.object.select_all(action='DESELECT');[o.select_set(True) for o in ob];bpy.context.view_layer.objects.active=ob[0]
    if len(ob)>1: bpy.ops.object.join()
    o=ob[0];z0=min(v.co.z for v in o.data.vertices)
    for v in o.data.vertices: v.co.z-=z0
    if grubo:
        d=o.modifiers.new('d','DECIMATE');d.ratio=grubo;dg=bpy.context.evaluated_depsgraph_get();q=bpy.data.meshes.new_from_object(o.evaluated_get(dg));o.modifiers.clear();o.data=q
    return o
# smjerovi u MakeHuman osima: x lijevo od lika, y gore, z naprijed
POZE={
 'sal':dict(smj={'clavicle_l':(1,.75,0),'clavicle_r':(-1,.75,0),'upperarm_l':(.62,.95,.12),'upperarm_r':(-.62,.95,.12),'lowerarm_l':(.06,1,.10),'lowerarm_r':(-.06,1,.10),'hand_l':(0,1,.1),'hand_r':(0,1,.1)},saka=1),
 'gol':dict(smj={'clavicle_l':(1,.7,0),'clavicle_r':(-1,.7,0),'upperarm_l':(.75,.9,.1),'upperarm_r':(-.7,1,.2),'lowerarm_l':(.35,1,.1),'lowerarm_r':(-.3,1,.05),'hand_l':(.3,1,0),'hand_r':(-.2,1,.1)},saka=.25),
 'saka':dict(smj={'clavicle_r':(-1,.8,0),'upperarm_r':(-.45,1,.3),'lowerarm_r':(-.05,1,.1),'hand_r':(0,1,.1),'upperarm_l':(.35,-1,.15),'lowerarm_l':(.1,-.6,.9),'hand_l':(0,-.3,1)},saka=1),
 'pljesak':dict(smj={'clavicle_l':(1,.6,0),'clavicle_r':(-1,.6,0),'upperarm_l':(.6,.7,.45),'upperarm_r':(-.6,.7,.45),'lowerarm_l':(-.45,1,.2),'lowerarm_r':(.45,1,.2),'hand_l':(-.25,1,.1),'hand_r':(.25,1,.1)},saka=.1),
 'glava':dict(smj={'clavicle_l':(1,.35,0),'clavicle_r':(-1,.35,0),'upperarm_l':(1,.35,-.05),'upperarm_r':(-1,.35,-.05),'lowerarm_l':(-.9,.65,-.12),'lowerarm_r':(.9,.65,-.12),'hand_l':(-1,.3,-.2),'hand_r':(1,.3,-.2)},saka=.25),
 'mirno':dict(smj={'upperarm_l':(.28,-1,.12),'upperarm_r':(-.28,-1,.12),'lowerarm_l':(-.25,-.55,.8),'lowerarm_r':(.25,-.55,.8)},saka=.5),
}
if __name__=='__main__':
    s=scena(1200,620,40,False,.6);kamera((0,-7,1.35),(0,0,1.1),orto=6.4);sunce((-.4,.8,-.6),3);sunce((.6,-.7,-.4),2,(.8,.9,1))
    for i,(p,gl,sa,j) in enumerate((('sal','kapa','gore','#1d222b'),('gol','kosa','vrat','#6b1d1d'),('saka','kapuljaca',None,'#30363f'),('pljesak','silt','vrat','#23406b'),('glava','kosa',None,'#d9d9d6'),('mirno','kapa','vrat','#3b3f33'))):
        o=covjek(f'l{i}',tijelo(.9 if i!=3 else .1,.2 if i%2 else .6,.5+.1*(i%3)),**POZE[p],jakna=j,glava=gl,sal=sa,sj=i+1,A=['#eee','#1746a0','#c21a1a'][i%3],B=['#c21a1a','#eee','#111'][i%3]);o.location=((i-2.5)*1.05,0,0);o.rotation_euler=(0,0,math.pi if len(sys.argv)<3 else 0)
    rendaj(sys.argv[1])
