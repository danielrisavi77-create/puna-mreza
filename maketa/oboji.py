# Boje i uzorci svih klubova na izrenderirani dres: python3 oboji.py <mapa rendera> -> d-<razdoblje>-<klub>.png (330x363)
import sys,os,json,bpy,cv2,numpy as np
def exr(f): i=bpy.data.images.load(os.path.abspath(f));i.colorspace_settings.name='Non-Color';w,h=i.size;a=np.empty(w*h*4,np.float32);i.pixels.foreach_get(a);return a.reshape(h,w,4)[::-1]
M=sys.argv[1];K=json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'../alati/klubovi.json')))
rgb=lambda h:np.array([int(h.lstrip('#')[i:i+2],16) for i in(0,2,4)] if len(h)>4 else [int(c*2,16) for c in h.lstrip('#')],np.float32)/255
for e in 'srn':
    a=cv2.imread(f'{M}/bijeli-{e}.png',-1).astype(np.float32)/255;q=exr(f'{M}/karta-{e}.exr')[...,:3];A=a[...,3:];S=a[...,2::-1]
    # rubni pikseli karte uzimaju vrijednost najbližeg čistog piksela, da rub dresa ne bude nazubljen
    pr=(cv2.erode((q[...,2]>.09).astype(np.uint8),np.ones((3,3),np.uint8))==0).astype(np.uint8);_,la=cv2.distanceTransformWithLabels(pr,cv2.DIST_L2,5,labelType=cv2.DIST_LABEL_PIXEL);yx=np.argwhere(pr==0);L=np.zeros(la.max()+1,int);L[la[pr==0]]=np.arange(len(yx));n=yx[L[la]];d=cv2.distanceTransform(pr,cv2.DIST_L2,5)<4;q2=q[n[...,0],n[...,1]];S2=S[n[...,0],n[...,1]];q=np.where(d[...,None],q2,q);S=np.where((d&(A[...,0]<.98))[...,None],S2,S)
    X=(q[...,0]-.5)*4;Z=(q[...,1]-.5)*4;B=q[...,2];ma=q[...,2]>.05;ov=(B>.3)&(B<.7);ku=B>=.7;tk=ma&~ov&~ku
    r=np.percentile(S[tk].mean(1),88);sj=S/r;gl=cv2.GaussianBlur(sj,(0,0),14);sj=np.clip(np.clip(gl+(sj-gl)*1.7,0,2)**1.75,0,1.08)*.93  # nabori malo izraženiji
    tex=1+(np.random.RandomState(4).normal(0,.018 if e!='s' else .035,X.shape).astype(np.float32))[...,None]
    for k,(im,ra,c1,ovr,u,c2,*_) in K.items():
        sr=np.abs(X)<.475
        f={'pas':(Z>-.12)&(Z<.07)&sr,'prsa':(Z>.12)&(Z<.36)&sr,'crta':np.abs(X)<.10,'pruge':np.sin(X*23)>0,'obruci':np.sin(Z*24)>0,'bok':np.abs(X)>.385,'trup':sr&(Z<.66)}.get(u,np.zeros_like(sr))
        c=np.where(f[...,None],rgb(c2) if c2 else 0,rgb(c1));c=np.where(ov[...,None],rgb(ovr),c)
        if e=='s': c=c*.90+np.array([.80,.72,.55],np.float32)*.07
        if e=='r': c=c*.96+.02
        o=c*sj*tex*.97+.035*sj;o=np.where(ku[...,None],S,o);o=np.where(ma[...,None],o,S*0)
        g=np.dstack([np.clip(o,0,1)*A,A]);g=cv2.resize(g,(330,363),interpolation=cv2.INTER_AREA);al=g[...,3:];g[...,:3]/=np.maximum(al,1e-3)
        cv2.imwrite(f'{M}/d-{e}-{k}.png',(np.clip(np.dstack([g[...,2::-1],al]),0,1)*255+.5).astype(np.uint8))
