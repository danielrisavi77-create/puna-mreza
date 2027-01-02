import * as T from 'three';
import {OrbitControls} from 'three/addons/controls/OrbitControls.js';
import {LineSegments2} from 'three/addons/lines/LineSegments2.js';
import {LineSegmentsGeometry} from 'three/addons/lines/LineSegmentsGeometry.js';
import {LineMaterial} from 'three/addons/lines/LineMaterial.js';
// bez KARTA_API stranica je proba s izmišljenim navijačima; s njim bodove vodi baza
const API=globalThis.KARTA_API,ZIVO=API!==undefined,M_=globalThis.KARTA_M??'';
const $=i=>document.getElementById(i),R=Math.random,mir=matchMedia('(prefers-reduced-motion:reduce)').matches,cl=(x,a,b)=>Math.max(a,Math.min(b,x));
const pam={g:k=>{try{return localStorage.getItem('oh-'+k)}catch{return null}},s:(k,v)=>{try{localStorage.setItem('oh-'+k,v)}catch{}}};
const D=await fetch(globalThis.KARTA_P??'podaci.json').then(r=>r.json());
// glavna boja, rub i pruge tkanine na karti; gen = genitiv navijača, aku = za koga
const B={'-1':['#a9b39a','#a9b39a'],0:['#f7f5ee','#d8324a'],1:['#1450c8','#1148b8'],2:['#62c0ee','#86d0f3'],3:['#a9c6f5','#d5e3fb'],16:['#16357f','#21479c'],17:['#3f8ff0','#6aa9f5'],18:['#f2c51d','#d9ad12'],23:['#e9edf4','#9db9e6'],28:['#c81e28','#a5161f'],64:['#5a3fc0','#6f55cf']};
const AKU={0:'Hajduk',1:'Dinamo',2:'Rijeku',3:'Osijek',16:'Lokomotivu',17:'Slaven Belupo',18:'Istru',23:'Varaždin',28:'Goricu',64:'Rudeš'},GEN={'-1':'nikoga',0:'Hajduka',1:'Dinama',2:'Rijeke',3:'Osijeka',16:'Lokomotive',17:'Slaven Belupa',18:'Istre',23:'Varaždina',28:'Gorice',64:'Rudeša'};
const IME=k=>k==-1?'Slobodno':D.klubovi[k][0],red=Object.keys(D.klubovi),dre=k=>{const i=D.klubovi[k][1];return `<i class="dre" style="--x:${i%7};--y:${i/7|0}"></i>`};
const mn=(n,a,b,c)=>n%10==1&&n%100!=11?a:n%10>1&&n%10<5&&(n%100<12||n%100>14)?b:c,pog=n=>n+' '+mn(n,'pogodak','pogotka','pogodaka');
const UP=new URLSearchParams(location.search);let ja=pam.g('klub');if(!(ja in D.klubovi))ja=UP.get('klub');if(!(ja in D.klubovi))ja=null;
// stanje: bodovi svakog kluba po županiji
let sj=7;const sl=()=>(sj=sj*16807%2147483647)/2147483647;
const Z=D.zupanije.map((z,i)=>{const h=60+sl()*120|0,udio=.5+sl()*.46,b={[z.drzi]:h,[z.zeli]:h*udio|0};for(const k of red)if(!(k in b))b[k]=h*(.06+sl()*.22)|0;b[-1]=0;if(ZIVO){for(const k of red)b[k]=0;b[-1]=10}return{...z,i,b,dom:''+z.drzi,drzi:ZIVO?'-1':''+z.drzi}});
if(!ZIVO)Z.find(z=>z.ime=='Zadar').b[0]=Z.find(z=>z.ime=='Zadar').b[1]-7;
const drugi=z=>red.filter(k=>k!=z.drzi).sort((a,b)=>z.b[b]-z.b[a])[0],broj=k=>Z.filter(z=>z.drzi==k).length;

/* ---------- scena ---------- */
let I=null,kad=0,sir,vis,pom=0,pomC=0,let_=null,kraj=0,oz=null;const zivo=(s=.8)=>{kraj=Math.max(kraj,performance.now()+s*1000)};
let r;try{r=new T.WebGLRenderer({canvas:$('scena'),antialias:true,alpha:false,stencil:false,powerPreference:'high-performance'})}catch{$('javi').textContent='Ovaj preglednik ne može prikazati 3D kartu. Probaj u Chromeu ili Safariju.';throw 0}
let gus=Math.min(devicePixelRatio,innerWidth<900?1.75:2);r.setPixelRatio(gus);r.shadowMap.enabled=true;r.shadowMap.type=T.PCFShadowMap;r.toneMapping=T.NeutralToneMapping;r.toneMappingExposure=.92;
const S=new T.Scene();S.background=new T.Color('#0a1410');S.fog=new T.Fog('#0a1410',19,42);
const K=new T.PerspectiveCamera(36,1,.1,90),C=new OrbitControls(K,r.domElement);
Object.assign(C,{enableDamping:true,dampingFactor:.09,minPolarAngle:.12,maxPolarAngle:1.12,minDistance:5,maxDistance:30,minAzimuthAngle:-.7,maxAzimuthAngle:.7,screenSpacePanning:false,zoomToCursor:true});C.touches={ONE:T.TOUCH.PAN,TWO:T.TOUCH.DOLLY_ROTATE};C.mouseButtons={LEFT:T.MOUSE.PAN,MIDDLE:T.MOUSE.DOLLY,RIGHT:T.MOUSE.ROTATE};
S.add(new T.HemisphereLight('#cfe2f5','#26401f',.85));
const sun=new T.SpotLight('#fff6e2',900,60,.62,.55,1.75);sun.position.set(-9,15,-8);sun.target.position.set(.3,0,.3);sun.castShadow=true;sun.shadow.mapSize.set(1024,1024);sun.shadow.camera.near=6;sun.shadow.camera.far=34;sun.shadow.bias=-.0006;sun.shadow.normalBias=.03;S.add(sun,sun.target);
const s2=new T.DirectionalLight('#dfeaff',.9);s2.position.set(11,13,9);s2.target.position.set(0,0,0);S.add(s2,s2.target);
const tl=new T.TextureLoader(),an=r.capabilities.getMaxAnisotropy(),uc=u=>new Promise((a,b)=>tl.load(u,t=>{t.colorSpace=T.SRGBColorSpace;t.anisotropy=an;a(t)},0,b));
const [tr,atl]=await Promise.all([uc(M_+'trava.webp'),uc(M_+'dres-n.webp')]);
const plat=(w,h,f)=>{const c=document.createElement('canvas');c.width=w;c.height=h;f(c.getContext('2d'),w,h);const t=new T.CanvasTexture(c);t.colorSpace=T.SRGBColorSpace;t.anisotropy=an;return t};
// travnjak s košnjom i kredom; karta leži u središnjem krugu
tr.wrapS=tr.wrapT=T.RepeatWrapping;tr.repeat.set(22,22);
const trava=new T.Mesh(new T.PlaneGeometry(70,70),new T.MeshLambertMaterial({map:tr,color:'#b9cfae'}));trava.material.onBeforeCompile=q=>{q.vertexShader=q.vertexShader.replace('#include <common>','#include <common>\nvarying float vZ;').replace('#include <begin_vertex>','#include <begin_vertex>\nvZ=position.y;');q.fragmentShader=q.fragmentShader.replace('#include <common>','#include <common>\nvarying float vZ;').replace('#include <map_fragment>','#include <map_fragment>\ndiffuseColor.rgb*=mix(.74,1.,smoothstep(-.02,.02,sin(vZ*1.6535)));')};trava.rotation.x=-Math.PI/2;trava.receiveShadow=true;S.add(trava);
const kreda=new T.MeshLambertMaterial({color:'#eef2ea',transparent:true,opacity:.8,depthWrite:false});
{const a=new T.Mesh(new T.RingGeometry(6.75,6.88,160),kreda),b=new T.Mesh(new T.PlaneGeometry(70,.13),kreda);for(const m of[a,b]){m.rotation.x=-Math.PI/2;m.position.y=.008;m.receiveShadow=true;S.add(m)}}
// tkanina svakog kluba
const tk={};for(const k of['-1',...red]){const[a,b]=B[k];tk[k]=plat(256,256,(g,w)=>{g.fillStyle=a;g.fillRect(0,0,w,w);g.fillStyle=b;
  if(k==0){g.fillRect(120,0,8,w);g.fillStyle='#3f62b8';g.fillRect(128,0,8,w)}else if(k!=-1)for(let i=0;i<4;i++)g.fillRect(i*64,0,k==23?14:32,w);
  g.globalAlpha=1;const d=g.getImageData(0,0,w,w),p=d.data;for(let y=0;y<w;y++)for(let x=0;x<w;x++){const i=(y*w+x)*4,q=1+(((x>>1)+(y>>1))%2?-.045:.03)+(sl()-.5)*.05;p[i]*=q;p[i+1]*=q;p[i+2]*=q}g.putImageData(d,0,0)});tk[k].wrapS=tk[k].wrapT=T.RepeatWrapping}
// županije
const V=.34,mete=[],grupa=new T.Group();S.add(grupa);
for(const z of Z){
  const sh=z.p.map(q=>new T.Shape(q.map(([x,y])=>new T.Vector2(x,-y)))),g=new T.ExtrudeGeometry(sh,{depth:V-.05,bevelEnabled:true,bevelThickness:.05,bevelSize:.012,bevelOffset:-.018,bevelSegments:1,curveSegments:1});
  const c0=new T.Vector2(z.sred[0],-z.sred[1]),kut=sl()*6.28,n=new T.Vector2(Math.cos(kut),Math.sin(kut)),t=z.p[0].map(([x,y])=>x*n.x-y*n.y).sort((a,b)=>a-b);
  // površina lijevo od svake crte, da 40 % bodova znači 40 % županije
  const uz=[];{const P=z.p[0],poly=s=>{let A=0,o=[];for(let i=0;i<P.length;i++){const a=P[i],b=P[(i+1)%P.length],u=a[0]*n.x-a[1]*n.y-s,v=b[0]*n.x-b[1]*n.y-s;if(u<=0)o.push(a);if(u*v<0){const q=u/(u-v);o.push([a[0]+(b[0]-a[0])*q,a[1]+(b[1]-a[1])*q])}}for(let i=0;i<o.length;i++){const a=o[i],b=o[(i+1)%o.length];A+=a[0]*b[1]-b[0]*a[1]}return Math.abs(A/2)},m=t[0],M=t[t.length-1],U=poly(M+1);for(let i=0;i<=40;i++)uz.push([m+(M-m)*i/40,poly(m+(M-m)*i/40)/U]);z.pov=U}
  z.crta=u=>{if(u<=0)return uz[0][0]-.4;if(u>=1)return uz[40][0]+.4;let i=1;while(uz[i][1]<u)i++;const[a,p]=uz[i-1],[b,q]=uz[i];return a+(b-a)*(u-p)/(q-p||1)};
  z.u={uB:{value:tk[z.drzi]},uN:{value:n},uF:{value:-99},uC:{value:new T.Color()},uS:{value:0},uT:{value:0}};
  const m=new T.MeshLambertMaterial({map:tk[z.drzi]});m.onBeforeCompile=s=>{Object.assign(s.uniforms,z.u);
    s.vertexShader=s.vertexShader.replace('#include <common>','#include <common>\nvarying vec3 vO;varying vec3 vNo;').replace('#include <begin_vertex>','#include <begin_vertex>\nvO=position;vNo=normal;');
    s.fragmentShader=s.fragmentShader.replace('#include <common>','#include <common>\nvarying vec3 vO;varying vec3 vNo;uniform sampler2D uB;uniform vec2 uN;uniform float uF,uS,uT;').replace('#include <map_fragment>',`
      vec2 w=vO.xy;float v=sin(w.x*9.+w.y*5.)*.035+sin(w.y*17.-w.x*8.+uT)*.018;float q=dot(w,uN)+v-uF;
      vec3 a=texture2D(map,w*2.1).rgb,b=texture2D(uB,w*2.1).rgb;diffuseColor.rgb=mix(b,a,smoothstep(-.008,.008,q));
      float cr=(1.-smoothstep(.016,.03,abs(q)));diffuseColor.rgb=mix(diffuseColor.rgb,vec3(1.,.97,.86),cr);
      if(vNo.z<.5)diffuseColor.rgb*=.5;diffuseColor.rgb*=1.+uS*.07;`)};
  const M=new T.Mesh(g,m);M.castShadow=M.receiveShadow=true;const G=new T.Group();G.rotation.x=-Math.PI/2;G.add(M);
  {const L=[];for(const q of z.p)q.forEach(([x,y],i)=>{const[u,v]=q[(i+1)%q.length];L.push(x,-y,V+.008,u,-v,V+.008)});z.rub=new LineMaterial({color:'#07100c',linewidth:3});const l=new LineSegments2(new LineSegmentsGeometry().setPositions(L),z.rub);l.frustumCulled=false;z.crt=l;G.add(l)}
  M.userData.z=z;mete.push(M);z.G=G;grupa.add(G);
  const tx=atl.clone();tx.repeat.set(1/7,1/6);z.maj=new T.Sprite(new T.SpriteMaterial({map:tx,depthTest:false,transparent:true}));z.vm=cl(Math.sqrt(z.pov)*.62,.44,.82);z.maj.scale.set(z.vm,z.vm*1.1,1);z.maj.renderOrder=5;
  z.nat=new T.Sprite(new T.SpriteMaterial({map:plat(420,80,(g,w,h)=>{g.font='900 62px SC,sans-serif';g.textAlign='center';g.lineWidth=12;g.lineJoin='round';g.strokeStyle='#06100bdd';g.fillStyle='#fff';g.strokeText(z.ime,w/2,60);g.fillText(z.ime,w/2,60)}),depthTest:false,transparent:true}));z.nat.scale.set(1.5,.286,1);z.nat.renderOrder=6;
  z.vis=0;z.cv=0;z.mj=1;S.add(z.maj,z.nat);z.sr=new T.Vector3(z.sred[0],0,z.sred[1]);
}
const obuci=(z)=>{z.G.children[0].material.map=tk[z.drzi];z.maj.visible=z.drzi!=-1;if(z.drzi==-1)return;const i=D.klubovi[z.drzi][1];z.maj.material.map.offset.set((i%7)/7,1-((i/7|0)+1)/6);};
// granica: udio izazivača u zbroju s onim tko drži
const udio=(z,k)=>{const a=z.b[k],b=z.b[z.drzi];return a/(a+b||1)};
const front=(z,k=drugi(z),odmah)=>{z.iz=k;z.u.uB.value=tk[k];z.cilj=cl(udio(z,k),0,.5);if(z.cilj<(oz==z||I&&I.z==z?.08:.455))z.cilj=0;if(odmah)z.f=z.cilj;zivo()};
for(const z of Z){obuci(z);front(z,drugi(z),1)}

const DB=k=>({0:'#d3152f',2:'#58b4e8',3:'#2456b8',23:'#1d56b5'})[k]||B[k][0];
/* ---------- dim, konfeti, lopte ---------- */
const dimT=plat(128,128,(g)=>{const q=g.createRadialGradient(64,64,2,64,64,62);q.addColorStop(0,'#ffffffb0');q.addColorStop(.5,'#ffffff44');q.addColorStop(1,'#ffffff00');g.fillStyle=q;g.fillRect(0,0,128,128);for(let i=0;i<14;i++){const x=30+sl()*68,y=30+sl()*68,a=g.createRadialGradient(x,y,1,x,y,20);a.addColorStop(0,'#ffffff30');a.addColorStop(1,'#ffffff00');g.fillStyle=a;g.fillRect(0,0,128,128)}});
const dimi=[],dim=(p,b,n=1,v=1)=>{if(mir)return;for(let i=0;i<n&&dimi.length<150;i++){const s=new T.Sprite(new T.SpriteMaterial({map:dimT,color:b,transparent:true,depthWrite:false,opacity:0,rotation:R()*6}));s.position.set(p.x+(R()-.5)*.25*v,V+.05,p.z+(R()-.5)*.25*v);s.userData={t:-R()*.5*(n>1),z:1.3+R()*.9,v:new T.Vector3((R()-.35)*.3,.45+R()*.35,(R()-.5)*.2),s:(.35+R()*.3)*v};s.renderOrder=7;S.add(s);dimi.push(s)}};
const KN=220,kon=new T.InstancedMesh(new T.PlaneGeometry(.09,.055),new T.MeshBasicMaterial({side:T.DoubleSide}),KN),kp=[];kon.frustumCulled=false;kon.count=0;S.add(kon);const O3=new T.Object3D();
const konfeti=(p,bs)=>{if(mir)return;kp.length=0;for(let i=0;i<KN;i++){const a=R()*6.28,v=.5+R()*1.5;kp.push({p:new T.Vector3(p.x,V+.1,p.z),v:new T.Vector3(Math.cos(a)*v,3+R()*3.2,Math.sin(a)*v),r:R()*6,w:4+R()*9});kon.setColorAt(i,new T.Color(bs[i%bs.length]))}kon.count=KN;kon.instanceColor.needsUpdate=true;zivo(4)};
const lopT=plat(256,128,(g,w,h)=>{g.fillStyle='#f6f6f2';g.fillRect(0,0,w,h);g.fillStyle='#16181a';for(const[x,y]of[[20,64],[72,30],[72,98],[124,64],[176,30],[176,98],[228,64]]){g.beginPath();for(let i=0;i<5;i++)g.lineTo(x+13*Math.cos(i*1.257),y+13*Math.sin(i*1.257));g.fill()}g.fillRect(0,0,w,7);g.fillRect(0,h-7,w,7)});
const lopG=new T.SphereGeometry(.09,14,10),lopM=new T.MeshLambertMaterial({map:lopT}),lopte=[];
const puc=(z,kad)=>{if(mir){kad();return}const m=new T.Mesh(lopG,lopM),a=new T.Vector3(z.sr.x+(R()-.5)*2.4,.2,z.sr.z+3.4),b=tocka(z);S.add(m);lopte.push({m,a,b,t:0,kad});zivo(1)};
const tocka=z=>{const n=z.u.uN.value,d=z.u.uF.value-(z.sred[0]*n.x-z.sred[1]*n.y);return new T.Vector3(z.sr.x+n.x*cl(d,-.6,.6),V,z.sr.z-n.y*cl(d,-.6,.6))};

/* ---------- veza s bazom ---------- */
let PM='',ST=null,zadnji=0,bPoc=0,bKr=0;try{PM=localStorage.getItem('mreza-pm')||''}catch{}
const zovi=async(fn,a={},ostani)=>{const q=await fetch(API+'/api/'+fn,{method:'POST',keepalive:!!ostani,headers:{'content-type':'application/json',...(PM?{'x-pm':PM}:{})},body:JSON.stringify(a)}).catch(()=>{throw Error('mreza')}),o=await q.json().catch(()=>({error:'greska'}));if(o.pm){PM=o.pm;try{localStorage.setItem('mreza-pm',PM)}catch{}}if(o.error)throw Error(o.error);return o.data};
const GR={dosta_danas:'Potrošio si današnjih pet napada. Novi stižu u ponoć, a u 21:00 napadaš bez ograničenja.',vjeran_klubu:'Klub možeš promijeniti tek tjedan dana nakon izbora.',prebrzo:'Prebrzo. Pričekaj pet sekundi pa probaj opet.',previse_zahtjeva:'Previše napada s iste mreže danas. Probaj sutra.',mreza:'Nema veze. Provjeri internet pa probaj opet.'};
const greska=e=>{$('javi').style.visibility='';$('javi').textContent=GR[e.message]||'Nešto je zapelo. Probaj opet.'};
const dohvati=async()=>PM?await zovi('run_lov',{p_kod:950}):(await zovi('utrka')).karta;
const primijeni=(st,prvi)=>{ST=st;if(st.ja){ja=''+st.ja.klub;pam.s('klub',ja)}const t=Date.now();bPoc=t+st.bitka.za*1e3;bKr=st.bitka.do?t+st.bitka.do*1e3:0;
  for(const q of st.zup){const z=Z.find(z=>+z.id==q.z),d=''+q.d,tu=I&&I.z==z;for(const k of['-1',...red])z.b[k]=q.b[k]||0;if(tu){z.b[ja]+=I.bod;continue}if(z.drzi!=d){if(prvi){z.drzi=d;obuci(z);front(z,drugi(z),1)}else osvoji(z,d,1)}else front(z,oz==z&&z.drzi!=ja?ja:drugi(z),prvi)}
  const n=st.zadnji.filter(x=>x.id>zadnji);if(n.length){zadnji=n[0].id;const x=n[0],z=Z.find(z=>+z.id==x.z);if(mod!='igra'){$('javi').textContent=`${x.n||'Navijač '+GEN[x.k]}: +${x.b} za ${AKU[x.k]}, ${z.ime}`;if(!prvi)z.skok=.12;zivo()}}stanje()};

/* ---------- kamera i petlja ---------- */
const povrh=()=>$('gore').getBoundingClientRect().bottom-26,slob=()=>{const d=[...$('dolje').children].filter(e=>!e.hidden);return d.length?Math.min(...d.map(e=>e.getBoundingClientRect().top)):vis};
const uDalj=(s,v)=>{const f=K.fov*Math.PI/360,sa=sir>=900?sir-470:sir,dno=sir>=900?vis-20:slob(),ha=Math.max(180,dno-povrh());pomC=(povrh()+dno)/2-vis/2;return Math.max(s*vis/sa,v*(sir>=900?1.16:1)*vis/ha)/(2*Math.tan(f))};
const leti=(p,s,v,ny=.62)=>{const d=uDalj(s,v),x=sir>=900?d*Math.tan(K.fov*Math.PI/360)*K.aspect*470/sir:0;const c=new T.Vector3(p.x+x,0,p.z),k=c.clone().add(new T.Vector3(0,Math.cos(ny)*d,Math.sin(ny)*d));C.maxDistance=Math.max(30,d*1.15);if(mir||!sir){C.target.copy(c);K.position.copy(k)}else let_={t:0,a:C.target.clone(),b:c,c:K.position.clone(),d:k};zivo(1.4)};
const cijela=()=>{oz=null;leti({x:.05,z:.1},10.6,8.6,.5)},kZ=z=>{oz=z;const q=Math.max(1.9,Math.sqrt(z.pov)*1.75);leti(z.sr,q*1.25,q,.72)};
const velicina=()=>{sir=innerWidth;vis=innerHeight;r.setSize(sir,vis,false);K.aspect=sir/vis;K.updateProjectionMatrix();zivo()};
addEventListener('resize',()=>{velicina();oz?kZ(oz):cijela()});C.addEventListener('change',()=>zivo(.5));C.addEventListener('start',()=>{let_=null;zivo(2)});
const lag=t=>t<.5?4*t*t*t:1-(-2*t+2)**3/2;let pr=performance.now(),prK=pr,sjena=1;
let brK=0,zbK=0;const mjeri=d=>{if(d>250)return;zbK+=d;if(++brK<30)return;const m=zbK/brK;brK=zbK=0;if(m>21&&gus>1){gus=Math.max(1,gus-.25);r.setPixelRatio(gus);r.setSize(sir,vis,false)}else if(m>34&&sun.castShadow&&gus<=1){sun.castShadow=false;zivo()}};
function korak(t){requestAnimationFrame(korak);if(t<=kraj)mjeri(t-prK);prK=t;const dt=Math.min(.05,(t-pr)/1000);if(t>kraj&&!dimi.length&&C.state<0){if(t-pr>50)pr=t;return}pr=t;
  if(let_){let_.t=Math.min(1,let_.t+dt/1.05);const e=lag(let_.t);C.target.lerpVectors(let_.a,let_.b,e);K.position.lerpVectors(let_.c,let_.d,e);if(let_.t==1)let_=null}
  C.target.x=cl(C.target.x,-6,9);C.target.z=cl(C.target.z,-5,6);C.update(dt);{const d=K.position.distanceTo(C.target);S.fog.near=d+5;S.fog.far=d+26}pom+=(pomC-pom)*Math.min(1,dt*6);K.setViewOffset(sir,vis,0,-pom,sir,vis);
  const bl=cl((17-K.position.distanceTo(C.target))/5,0,1);
  for(const z of Z){const c=z.cilj;if(Math.abs(c-z.f)>.0005){z.f+=(c-z.f)*Math.min(1,dt*(z.brz||5));zivo(.3)}z.u.uF.value=z.crta(z.f);z.u.uT.value=mir?0:t/900*(oz==z);
    const o=(oz==z?.16:0)+(z.skok||0);if(z.skok)z.skok=Math.max(0,z.skok-dt*.9);if(Math.abs(o-z.vis)>.002){z.vis+=(o-z.vis)*Math.min(1,dt*9);z.G.position.y=z.vis;sjena=1;zivo(.3)}
    z.u.uS.value=oz==z?1:0;z.rub.color.set(oz==z?'#ffc414':'#07100c');z.rub.linewidth=oz==z?4.5:2+bl*1.2;z.crt.renderOrder=oz==z?3:1;const y=V+z.vis+.02,f=oz==z?.72:1;z.maj.position.set(z.sr.x,y+.05,z.sr.z-.05);z.maj.scale.set(z.vm*f,z.vm*f*1.1,1);z.nat.position.set(z.sr.x,y,z.sr.z+z.vm*.55*f+.06);z.nat.material.opacity=oz==z?1:bl;z.nat.visible=z.nat.material.opacity>.02}
  for(let i=dimi.length;i--;){const s=dimi[i],u=s.userData;u.t+=dt;if(u.t<0)continue;const q=u.t/u.z;if(q>=1){S.remove(s);s.material.dispose();dimi.splice(i,1);continue}s.position.addScaledVector(u.v,dt*(1-q*.6));const w=u.s*(1+q*3.6);s.scale.set(w,w,1);s.material.opacity=.5*Math.min(1,q*7)*(1-q);s.material.rotation+=dt*.25}
  if(kon.count){let ziv=0;kp.forEach((c,i)=>{c.v.y-=dt*5.2;c.v.multiplyScalar(1-dt*1.1);if(c.p.y>.03||c.v.y>0){c.p.addScaledVector(c.v,dt);c.r+=dt*c.w;ziv=1}O3.position.copy(c.p);O3.rotation.set(c.r,c.r*.7,c.r*.4);O3.updateMatrix();kon.setMatrixAt(i,O3.matrix)});kon.instanceMatrix.needsUpdate=true;if(ziv)zivo(.3);else if(R()<.02)kon.count=0}
  for(let i=lopte.length;i--;){const l=lopte[i];l.t+=dt/.55;const q=Math.min(1,l.t);l.m.position.lerpVectors(l.a,l.b,q);l.m.position.y+=Math.sin(q*Math.PI)*1.5+.12;l.m.rotation.x-=dt*14;l.m.rotation.z+=dt*5;zivo(.3);if(q==1){S.remove(l.m);lopte.splice(i,1);l.kad()}}
  r.shadowMap.autoUpdate=false;if(sjena){r.shadowMap.needsUpdate=true;sjena=0}r.render(S,K)}

/* ---------- sučelje ---------- */
const PL=['odabir','dom','zup','igra','kraj'];let mod='';
const pokazi=i=>{mod=i;for(const p of PL)$(p).hidden=p!=i;document.body.dataset.m=i;$('javi').style.visibility=i=='igra'?'hidden':''};
const stanje=()=>{const L=red.map(k=>[k,broj(k)]).filter(x=>x[1]).sort((a,b)=>b[1]-a[1]);$('stanje').innerHTML=L.map(([k,n])=>`<span class="${k==ja?'ja':''}" title="${IME(k)}">${dre(k)}${n}</span>`).join('');
  if(ja)$('pod').textContent=broj(ja)?`${IME(ja)} drži ${broj(ja)} ${mn(broj(ja),'županiju','županije','županija')}.${ZIVO?'':' Navijači su izmišljeni.'}`:`${IME(ja)} još nema županiju.${ZIVO?'':' Navijači su izmišljeni.'}`};
const naslov=t=>{const n=$('naslov');n.textContent=t;n.classList.remove('ide');void n.offsetWidth;n.classList.add('ide')};
const meta=()=>{const L=Z.filter(z=>z.drzi!=ja).sort((a,b)=>(a.b[a.drzi]-a.b[ja]-(a.dom==ja)/2)-(b.b[b.drzi]-b.b[ja]-(b.dom==ja)/2));return L[0]||Z.slice().sort((a,b)=>udio(b,drugi(b))-udio(a,drugi(a)))[0]};
let bz;const biraj=()=>{const L=Z.filter(z=>z.drzi!=ja).sort((a,b)=>udio(b,ja)-udio(a,ja));bz=L[1]||Z[0]};
const sat21=()=>{const d=new Date(),k=new Date(d);k.setHours(21,0,0,0);if(k<d)k.setDate(k.getDate()+1);const m=Math.ceil((k-d)/6e4);return `za ${m>59?(m/60|0)+' h ':''}${m%60} min`};
const bitkaTxt=()=>{if(ZIVO){bz=Z.find(z=>+z.id==ST.bitka.zup);const sad=bKr>Date.now(),m=Math.max(1,Math.ceil((bPoc-Date.now())/6e4)),h=bz.drzi==-1?'Slobodna je':`Drži ${IME(bz.drzi)}`;$('bitka').innerHTML=sad?`Bitka za ${bz.aku} traje!<small>Bodovi vrijede duplo, napadaj bez ograničenja</small>`:`Večeras u 21:00 bitka za ${bz.aku}<small>${h}. Pet minuta, dupli bodovi. Počinje za ${m>59?(m/60|0)+' h ':''}${m%60} min.</small>`}
  else{if(!bz||bz.drzi==ja)biraj();$('bitka').innerHTML=`Večeras u 21:00 pada ${bz.ime}?<small>${IME(bz.drzi)} brani, ${IME(ja)} napada. Počinje ${sat21()}. Dodirni za probu.</small>`}};
const dom=()=>{const z=meta(),f=z.b[z.drzi]-z.b[ja]+1;bitkaTxt();if(z.drzi==ja){$('d-n').textContent='Cijela Hrvatska je vaša!';$('d-t').textContent=`Najtanje je ovdje: ${z.ime}. Obranite je.`}else if(z.drzi==-1){$('d-n').textContent=`${z.ime} još nema gazdu`;$('d-t').textContent=`${pog(f)} i ${IME(ja)} uzima ${z.aku}. Dodirni županiju i napadni.`}else{$('d-n').textContent=`${z.ime} je nadohvat ruke`;$('d-t').textContent=`Fali ${pog(f)} da ${IME(ja)} uzme ${z.aku}. Dodirni županiju i napadni.`}
  $('mijenjaj').hidden=!!(ZIVO&&ST.ja&&new Date(ST.ja.mijenja)>new Date());$('mijenjaj').textContent=`Nije ${IME(ja)}? Promijeni klub`;$('film').hidden=ZIVO&&!ST.povijest.length;pokazi('dom');stanje();cijela()};
$('mijenjaj').onclick=()=>{pokazi('odabir');cijela()};
$('klubovi').innerHTML=red.map(k=>`<button data-k="${k}">${dre(k)}${IME(k)}</button>`).join('');
$('klubovi').onclick=e=>{const b=e.target.closest('[data-k]');if(!b)return;ja=b.dataset.k;pam.s('klub',ja);dom();const m=Z.filter(z=>z.drzi==ja);m.forEach(z=>{z.skok=.35;dim(z.sr,DB(ja),4)});naslov(IME(ja)+'!')};
let tz;const zup=z=>{tz=z;const L=red.slice().sort((a,b)=>z.b[b]-z.b[a]).filter(k=>!ZIVO||z.b[k]||k==ja).slice(0,3);if(!L.includes(ja))L[Math.min(2,L.length)]=ja;const M=z.b[z.drzi],moj=z.drzi==ja,f=M-z.b[ja]+1;$('z-n').textContent=z.ime;
  $('z-t').textContent=moj?z.b[drugi(z)]?`Drži ${IME(ja)}. ${IME(drugi(z))} zaostaje ${pog(M-z.b[drugi(z)])}.`:`Drži ${IME(ja)}. Još nitko ne napada.`:z.drzi==-1?`Slobodna županija. Za ${AKU[ja]} fali ${pog(f)}.`:`Drži ${IME(z.drzi)}. Za ${AKU[ja]} fali ${pog(f)}.`;
  $('z-o').innerHTML=L.map(k=>`<div>${dre(k)}<i class="tr" style="--w:${z.b[k]/M*100}%;--c:${DB(k)}"></i><b>${z.b[k]}</b></div>`).join('');
  const ub=ZIVO&&bKr>Date.now()&&z==bz,op=!ZIVO?(moj?'svaki pogodak jača obranu':'svaki pogodak gura granicu'):ub?'bodovi vrijede duplo':ST.ostalo?`danas još ${mn(ST.ostalo,ST.ostalo+' napad',ST.ostalo+' napada',ST.ostalo+' napada')}`:'danas nemaš više napada';$('napad').disabled=ZIVO&&!ub&&!ST.ostalo;$('napad').innerHTML=`${moj?'Obrani':'Napadni'} ${z.aku}<small>45 sekundi, ${op}</small>`;pokazi('zup');oz=z;front(z,moj?drugi(z):z.b[ja]>z.b[z.drzi]*.14?ja:drugi(z));kZ(z)};
$('zatvori').onclick=()=>{oz=null;front(tz);dom()};
// dodir županije
let d0;r.domElement.addEventListener('pointerdown',e=>d0=e.isPrimary?[e.clientX,e.clientY,performance.now()]:null);
r.domElement.addEventListener('pointerup',e=>{if(!d0||Math.hypot(e.clientX-d0[0],e.clientY-d0[1])>9||performance.now()-d0[2]>600||!(mod=='dom'||mod=='zup'))return;const q=new T.Raycaster();q.setFromCamera(new T.Vector2(e.clientX/sir*2-1,1-e.clientY/vis*2),K);const h=q.intersectObjects(mete)[0];if(h){if(mod=='zup'&&tz!=h.object.userData.z){oz=null;front(tz)}zup(h.object.userData.z)}else if(mod=='zup'){oz=null;front(tz);dom()}});

/* ---------- napad i bitka ---------- */
const spil=()=>D.igraci.map(x=>[R()/(x[4]>9?2.2:1),x]).sort((a,b)=>a[0]-b[0]).map(x=>x[1]);
const pitanje=()=>{if(I.pit){const p=I.pit[I.ip++];if(!p){I.do=0;return}I.q={je:!!p[2],x:[p[0],p[3]]};$('pit').innerHTML=`${dre(p[1])}<div><b></b><span>Igra li ove sezone za ${AKU[p[1]]}?</span></div>`;$('pit').querySelector('b').textContent=p[0];return}if(!I.sp.length)I.sp=spil();const x=I.sp.pop?I.sp.shift():0,je=R()<.5;let k=x[1];if(!je){const o=x[2].map(String).filter(c=>c in D.klubovi&&c!=x[1]);const veliki=['0','1','2','3'].filter(c=>c!=x[1]);k=o.length&&R()<.6?o[R()*o.length|0]:R()<.55?veliki[R()*veliki.length|0]:red.filter(c=>c!=x[1])[R()*(red.length-1)|0]}
  I.q={je:k==x[1],x};$('pit').innerHTML=`${dre(k)}<div><b></b><span>Igra li ove sezone za ${AKU[k]}?</span></div>`;$('pit').querySelector('b').textContent=x[0]};
const uze=()=>{const{z,a,b}=I,A=I.bitka?I.A:z.b[a],P=I.bitka?I.P:z.b[b],s=A/(A+P)*100,e=$('uze').children,bo=DB;e[0].style.cssText=`width:${s}%;background:${bo(a)}`;e[1].style.cssText=`width:${100-s}%;background:${bo(b)};filter:brightness(${bo(a)==bo(b)?.6:1})`;const t=$('uzet').children;t[0].textContent=`${IME(a)} ${A}`;t[1].textContent=`${P} ${IME(b)}`};
const kreni=async(z,bitka)=>{let N=null;if(ZIVO){if(kreni.c)return;kreni.c=1;try{N=await zovi('run_lov',{p_kod:10000+ja*100+ +z.id})}catch(e){kreni.c=0;greska(e);if(e.message=='vjeran_klubu'){primijeni(await dohvati());dom()}return}kreni.c=0}const moj=z.drzi==ja,b=moj?drugi(z):z.drzi;tz=z;I={z,a:ja,b,moj,bitka,bod:0,niz:0,sp:spil(),t:bitka?60:45,zav:0,toc:0,uk:0,ip:0,odg:'',pit:N?.pit,nid:N?.id,x:N?.bitka?2:1};if(bitka){I.A=100;I.P=100;I.na=380+R()*80|0;I.nb=380+R()*80|0;z.iz=ja;z.u.uB.value=tk[ja];z.cilj=.5}else front(z,moj?b:ja);
  pokazi('igra');$('bod').textContent=0;$('sat').textContent=I.t;$('sat').className='';uze();pitanje();kZ(z);naslov(bitka?'Bitka!':moj?'Brani!':'Napad!');I.do=performance.now()+I.t*1000;I.sat=setInterval(otk,200)};
function otk(){if(!I)return;const l=Math.max(0,Math.ceil((I.do-performance.now())/1000));if(l!=I.pl){I.pl=l;$('sat').textContent=l;$('sat').className=l<=10?'hitno':'';
    if(I.bitka){I.A+=R()*5|0;I.P+=R()*5.2|0;uze();I.z.cilj=cl(.5+(I.A-I.P)/110,.04,.96);zivo();if(l%2)dim(tocka(I.z),DB(l%4==1?I.a:I.b),1,.6)}
    else if(!ZIVO&&l&&l%9==0){I.z.b[I.b]++;uze();gran()}}
  if(!l)gotovo()}
const gran=()=>{const z=I.z;z.cilj=cl(udio(z,I.moj?I.b:I.a),0,.5)};
const odg=v=>{if(!I||I.zak)return;I.zak=1;I.odg+=v?1:0;const d=v==I.q.je,e=$('igra');I.uk++;e.classList.add(d?'dobro':'krivo');if(!d)$('pit').querySelector('span').textContent=`Ne. Igra za ${AKU[I.q.x[1]]}.`;
  if(d){I.niz++;I.toc++;const n=(I.niz>=4?2:1)*I.x;I.bod+=n;const z=I.z,J=I;puc(z,()=>{if(I!=J)return;const p=tocka(z).project(K),s=document.createElement('div');s.className='plus';s.textContent='+'+n;s.style.cssText=`left:${(p.x+1)/2*sir}px;top:${(1-p.y)/2*vis}px`;document.body.append(s);setTimeout(()=>s.remove(),900);dim(tocka(z),DB(ja),1,.5);
      if(I.bitka)I.A+=n*3;else z.b[ja]+=n;uze();if(!I.bitka){gran();if(!I.moj&&!I.zav&&z.b[ja]>z.b[z.drzi]){I.zav=1;osvoji(z,ja)}}})}
  else{I.niz=0;const pr=I.bod;I.bod=Math.max(0,I.bod-I.x);if(!I.bitka&&(ZIVO||!I.zav)){I.z.b[ja]-=ZIVO?pr-I.bod:Math.min(1,I.z.b[ja]);gran()}else if(I.bitka)I.A=Math.max(1,I.A-2);uze();navigator.vibrate?.(60)}
  $('bod').textContent=I.bod;setTimeout(()=>{e.classList.remove('dobro','krivo');if(I){I.zak=0;pitanje()}},d?190:950)};
$('je').onclick=()=>odg(true);$('ne').onclick=()=>odg(false);addEventListener('keydown',e=>{if(mod=='igra'){if(e.key=='ArrowRight')odg(true);if(e.key=='ArrowLeft')odg(false)}});
// preuzimanje: boja poplavi cijelu županiju, pa se granica vrati na stvarni omjer
function osvoji(z,k,tiho){const st=z.drzi;z.u.uB.value=tk[k];z.cilj=1;z.brz=7;zivo(2);if(!tiho){z.skok=.9;konfeti(z.sr,[B[k][0],B[k][1],'#fff']);dim(z.sr,DB(k),15,1.15);naslov(`${z.ime} je ${k==ja?'tvoj':'pao'}!`.replace(/(a|ga) je tvoj/,'$1 je tvoja').replace(/(a|ga) je pao/,'$1 je pala').replace(/(je) je tvoj/,'$1 je tvoje').replace(/(je) je pao/,'$1 je palo'));navigator.vibrate?.([60,40,120])}
  z.drzi=k;stanje();setTimeout(()=>{obuci(z);z.u.uB.value=tk[st];z.f=0;z.brz=0;if(I&&I.z==z){I.b=st;I.moj=1}front(z,I&&I.z==z?st:drugi(z));z.f=0},tiho?420:900)}
const posalji=(J,o)=>zovi('run_guess',{p_cell:-1,p_player:J.nid+':'+J.odg},o);addEventListener('pagehide',()=>{if(ZIVO&&I)posalji(I,1).catch(()=>{})});
const gotovo=()=>{const J=I,z=J.z;kad=Date.now();clearInterval(J.sat);if(ZIVO){const pok=n=>posalji(J).then(s=>{primijeni(s);if(mod=='kraj'&&tz==z)kTxt()},e=>{if(n&&e.message=='mreza')setTimeout(pok,2500,n-1);else greska(e)});setTimeout(pok,J.zav?1000:0,2);ST.ostalo=Math.max(0,ST.ostalo-(J.x==1))}let uz=J.zav;if(J.bitka){uz=J.A>J.P;if(uz){z.b[ja]=Math.max(z.b[ja],z.b[z.drzi]+J.bod+4)}}I=null;$('igra').classList.remove('dobro','krivo');
  if(J.bitka){if(uz)osvoji(z,ja);else{naslov('Obranili su!');front(z,ja)}}
  const kTxt=()=>{const f=z.b[z.drzi]-z.b[ja]+1;if(ZIVO)uz=z.drzi==ja;$('k-n').textContent=uz?`${IME(ja)} drži ${z.aku}`:J.moj?`${IME(ja)} brani ${z.aku}`:J.bitka?`${IME(J.b)} je zadržao ${z.aku}`.replace(/(Rijeka|Istra|Lokomotiva|Gorica) je zadržao/,'$1 je zadržala'):`Fali još ${f}`;
  $('k-t').textContent=J.bitka?`${J.A} : ${J.P}. Igralo je ${J.na} navijača ${GEN[ja]} i ${J.nb} ${GEN[J.b]} (izmišljeno). Tvoji odgovori: ${J.toc} od ${J.uk} točno.`:`Pogođeno ${J.toc} od ${J.uk}, tvoj učinak je ${J.bod>0?'+':''}${J.bod}.${uz||J.moj?'':' Jedan navijač to neće sam, zovi ekipu.'}`};kTxt();
  $('k-j').hidden=J.bitka||ZIVO&&!ST.ostalo&&!(bKr>Date.now()&&z==bz);$('k-j').textContent=z.drzi==ja?'Brani opet':'Napadni opet';if(!ZIVO)biraj();pokazi('kraj');$('javi').textContent='';setTimeout(()=>{if(mod=='kraj')kZ(z)},uz?1500:0);$('k-z').dataset.i=z.i;stanje()};
$('napad').onclick=()=>kreni(tz);$('bitka').onclick=()=>ZIVO?bKr>Date.now()?kreni(bz):zup(bz):kreni(bz,true);$('k-j').onclick=()=>kreni(tz);$('k-k').onclick=()=>{oz=null;front(tz);dom()};

/* ---------- poziv sa slikom ---------- */
let dat=null;const poziv=z=>{const moj=z.drzi==ja,d=drugi(z),f=z.b[z.drzi]-(moj?z.b[d]:z.b[ja])+1,t=moj&&z.b[d]<z.b[ja]*.4?`${IME(ja)} drži ${z.aku}! Dođi čuvati naše.`:moj?`${IME(d)} nam uzima ${z.aku}, dijeli nas samo ${pog(f)}. Upadaj i brani!`:`Uzimamo ${z.aku}! Fali ${pog(f)} da ${z.ime} ${/a$/.test(z.ime)?'bude naša':/je$/.test(z.ime)?'bude naše':'bude naš'}. Upadaj!`;
  const P=[K.position.clone(),C.target.clone(),K.aspect],W=1080,H=1350,c=document.createElement('canvas');c.width=W;c.height=H;const g=c.getContext('2d');
  const pr0=r.getPixelRatio();r.setPixelRatio(1);r.setSize(W,H,false);K.clearViewOffset();K.aspect=W/H;K.updateProjectionMatrix();C.target.set(.05,0,.1);K.position.set(.05,17.6,9.6);K.lookAt(.05,0,.55);const sf=S.fog;S.fog=null;dimi.forEach(d=>d.visible=false);for(const q of Z)q.nat.visible=false;r.shadowMap.needsUpdate=true;r.render(S,K);g.drawImage(r.domElement,0,0);S.fog=sf;dimi.forEach(d=>d.visible=true);
  r.setPixelRatio(pr0);K.position.copy(P[0]);C.target.copy(P[1]);K.lookAt(P[1]);velicina();
  let q=g.createLinearGradient(0,0,0,330);q.addColorStop(0,'#050b08f0');q.addColorStop(1,'#050b0800');g.fillStyle=q;g.fillRect(0,0,W,330);q=g.createLinearGradient(0,1010,0,H);q.addColorStop(0,'#050b0800');q.addColorStop(.45,'#050b08f5');g.fillStyle=q;g.fillRect(0,1010,W,340);
  g.textAlign='center';g.fillStyle='#fff';g.font='900 128px SC';g.fillText(moj?`Branimo ${z.aku}`:`Uzimamo ${z.aku}`,W/2,150,W-80);g.font='800 42px SS';g.fillText(moj?z.b[d]?`${IME(d)} je na ${pog(f)}`:'Nitko nam ga ne uzima':`Fali još ${pog(f)}`,W/2,215);
  const L=red.map(k=>[k,broj(k)]).filter(x=>x[1]).sort((a,b)=>b[1]-a[1]).slice(0,7),w=150;L.forEach(([k,n],i)=>{const o=D.klubovi[k][1],x=W/2+(i-L.length/2)*w;g.drawImage(atl.image,o%7*264,(o/7|0)*290,264,290,x+4,1165,84,92);g.font='900 66px SC';g.textAlign='left';g.fillStyle=k==ja?'#ffc414':'#fff';g.fillText(n,x+90,1236)});g.textAlign='center';g.fillStyle='#fff';g.font='800 34px SS';g.fillText(ZIVO?'Osvoji Hrvatsku, '+location.host+'/karta':'Osvoji Hrvatsku. Proba, navijači su izmišljeni.',W/2,1315);
  $('slika').src=c.toDataURL('image/jpeg',.9);$('tekst').textContent=ZIVO?`${t} ${location.origin}${location.pathname}?klub=${ja}&z=${+z.id}`:t;dat=null;if(ZIVO&&navigator.canShare)c.toBlob(b=>{const f=new File([b],'osvoji-hrvatsku.jpg',{type:'image/jpeg'});if(navigator.canShare({files:[f]})){dat=f;$('kop').textContent='Pošalji ekipi'}},'image/jpeg',.9);$('kop').textContent='Kopiraj poruku';$('dij').showModal();zivo(1)};
$('zovi').onclick=()=>poziv(meta());$('k-z').onclick=()=>poziv(Z[$('k-z').dataset.i]);$('dij-x').onclick=()=>$('dij').close();$('kop').onclick=()=>dat?navigator.share({files:[dat],text:$('tekst').textContent}).catch(()=>{}):navigator.clipboard.writeText($('tekst').textContent).then(()=>$('kop').textContent='Kopirano. Sliku spremi dugim dodirom',()=>$('kop').textContent='Označi tekst i kopiraj ga');

/* ---------- zadnjih 14 dana ---------- */
$('film').onclick=()=>{const sad=Z.map(z=>z.drzi),dani=[],s=sad.slice();let N=14;sj=99;if(ZIVO){const P=ST.povijest,dan=x=>Math.round((new Date(x+'T12:00')-new Date(P[0][3]+'T12:00'))/864e5);N=Math.max(1,dan(new Date().toLocaleDateString('sv'))+1);const ix=q=>Z.findIndex(z=>+z.id==q);let j=P.length;for(let d=N-1;d>=0;d--){dani.unshift(s.slice());while(j&&dan(P[j-1][3])>=d){j--;s[ix(P[j][0])]=''+P[j][2]}}}else for(let d=0;d<14;d++){dani.unshift(s.slice());for(let n=sl()<.35?2:1;n--;){const i=sl()*21|0,a=drugi(Z[i]);s[i]=s[i]==a?''+D.zupanije[i].drzi:a}}
  const po=s.slice();Z.forEach((z,i)=>{z.drzi=po[i];obuci(z);z.cilj=z.f=0});pokazi('');$('javi').textContent='';cijela();stanje();$('datum').hidden=false;let d=0;const pis=()=>{const t=new Date();t.setDate(t.getDate()-N+d);$('datum').textContent=t.toLocaleDateString('hr-HR',{day:'numeric',month:'long'})};pis();
  const ide=setInterval(()=>{if(d==N){clearInterval(ide);$('datum').hidden=true;Z.forEach((z,i)=>{z.drzi=sad[i];obuci(z);front(z)});const r0=broj(ja)-po.filter(k=>k==ja).length;dom();naslov(r0>0?`${IME(ja)} +${r0}`:r0<0?`${IME(ja)} −${-r0}`:`${IME(ja)} drži svoje`);return}
    dani[d].forEach((k,i)=>{if(Z[i].drzi!=k){const z=Z[i];osvoji(z,k,1);z.skok=.55;dim(z.sr,DB(k),5,1);setTimeout(()=>{z.cilj=z.f=0},430)}});d++;pis()},720)};

/* ---------- izmišljeni navijači ---------- */
const LJ=['Ivan iz Solina','Marko iz Sesveta','Ana iz Vinkovaca','Tin iz Pule','Luka iz Kaštela','Petra iz Opatije','Josip iz Imotskog','Filip iz Dubrave','Nika iz Đakova','Dino iz Labina','Roko iz Sinja','Matej iz Čakovca','Lana iz Koprivnice','Karlo iz Samobora','Toni s Brača','Dora iz Karlovca'];
if(!ZIVO)setInterval(()=>{if(document.hidden||!(mod=='dom'||mod=='zup'))return;const z=Z[R()*21|0],k=R()<.45?z.drzi:R()<.7?drugi(z):red[R()*10|0],n=3+R()*9|0;if(z==tz&&mod=='zup')return;z.b[k]+=n;if(k!=z.drzi&&z.b[k]>z.b[z.drzi]){const s=z.drzi;$('javi').textContent=`${IME(k)} je uzeo ${z.aku} od ${GEN[s]}!`.replace(/(Rijeka|Istra|Lokomotiva|Gorica) je uzeo/,'$1 je uzela');osvoji(z,k,1);z.skok=.5;dim(z.sr,DB(k),8,1.1)}else{$('javi').textContent=`${LJ[R()*LJ.length|0]}: +${n} za ${AKU[k]}, ${z.ime}`;front(z);z.skok=.12}stanje()},3800);

await document.fonts.load('900 60px SC','ŽŠČĆĐžščćđ A').catch(()=>{});for(const z of Z)z.nat.material.map.needsUpdate=true;
velicina();for(const k in tk)r.initTexture(tk[k]);r.initTexture(atl);
if(ZIVO){const kreniVezu=async()=>{for(;;)try{const s=await dohvati();$('javi').textContent='';primijeni(s,1);return}catch(e){greska(e);await new Promise(a=>setTimeout(a,4000))}};await kreniVezu();let t0=Date.now(),b0=0;
  setInterval(async()=>{if(document.hidden||!mod||mod=='odabir')return;const t=Date.now(),b=bKr>t;if(mod=='dom'&&(t/1e3|0)%20==0||b!=b0){b0=b;if(mod=='dom')bitkaTxt()}if(t-t0<(b||bPoc-t<3e3&&!b?4e3:25e3))return;t0=t;try{const s=await dohvati();if(mod&&!(mod=='kraj'&&t-kad<4000))primijeni(s)}catch{}},1000)}
if(ja){dom();const q=UP.get('z'),c=q&&Z.find(z=>+z.id==q);if(c)setTimeout(()=>mod=='dom'&&zup(c),1300)}else{pokazi('odabir');stanje();cijela()}if(!ZIVO)$('javi').textContent='';let_=null;
{const a=C.target,b=oz;cijela();if(let_){C.target.copy(let_.b);K.position.copy(let_.b).add(new T.Vector3(0,26,4));let_.a=C.target.clone();let_.c=K.position.clone()}}pom=pomC;requestAnimationFrame(korak);
globalThis.PROBA={S,r,slika:()=>{pom=pomC=0;let_=null;C.maxDistance=60;C.target.set(.1,0,.1);K.position.set(.1,15.2,8.6);zivo(3)},Z,K,C,kreni,zup,get I(){return I},odg,zavrsi:()=>{if(I)I.do=0},osvoji};
