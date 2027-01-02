import {index,lookup,positions,columns,judge,layout,hnl,zagreb,validDay} from './svijet.mjs'
import {klub} from './boje-svijet.mjs'
const $=id=>document.getElementById(id)
function el(tag,text){const e=document.createElement(tag);e.textContent=text;return e}
const get=async f=>{const r=await fetch(f);if(!r.ok)throw Error(f);return r.json()}
// preuzimanje s napretkom; ukupnu veličinu preglednik ne zna kad je datoteka sažeta
async function veliko(f){
 const r=await fetch(f);if(!r.ok)throw Error(f)
 if(!r.body)return r.json()
 const c=r.body.getReader(),d=new TextDecoder();let n=0,t=''
 for(;;){const {done,value}=await c.read();if(done)break;n+=value.length;t+=d.decode(value,{stream:true});$('meta').textContent='Učitavam igrače, '+(n/1e6).toFixed(1).replace('.',',')+' MB';$('ucit').firstChild.style.width=Math.min(97,n/11e4)+'%'}
 return JSON.parse(t+d.decode())
}
const dresovi={447:0,419:1,144:2,327:3,11194:4,2362:5,999:6,599:10,24575:15,11083:17}
const kratko=c=>klub[c.label]?.[0]||c.label.replace(/\s*\(.*\)$/,'').replace(/^(GNK|HNK|NK|FC|FK|SC|AC|AS|CD|CF|SV|KV|PFK|VfL|SK) /,'').replace(/ (FC|CF|BC|FK|AFC|SK|BK|IF|Calcio)$/,'')
const boje=c=>klub[c.label]?.length>1?klub[c.label].slice(1):c.id?['#f2f2ee','#d4d9d6']:['#123d86','#123d86']
function stupac(c){
 const e=el('span',''),f=el('i','')
 if(c.id in dresovi){const i=dresovi[c.id];f.className='dre';f.style.cssText='--x:'+i%7+';--y:'+Math.floor(i/7);e.append(f)}
 else{const z=el('div','');z.className='zas';const [a,b]=boje(c);f.style.cssText='--a:'+a+';--b:'+b;z.append(f);if(!c.id)z.append(el('b',c.label.startsWith('Do')?'79':c.label.slice(2,4)));e.append(z)}
 e.append(c.id?kratko(c):c.label);return e
}
// mali teren s osvijetljenim dijelom u kojem igrač igra
function redak(pos){
 const e=el('span',''),y=[49,35,19,4][pos],h=[7,13,14,13][pos];e.className='red'
 e.innerHTML='<svg class="poz" viewBox="0 0 44 60" aria-hidden="true"><g fill="none" stroke="#fff" stroke-width="1.6"><rect x="2" y="2" width="40" height="56"/><path d="M2 30h40M13 2v8h18V2M13 58v-8h18v8"/><circle cx="22" cy="30" r="6"/></g><rect x="2" y="'+y+'" width="40" height="'+h+'" fill="#ffc414" opacity=".88"/></svg>'
 e.append(positions[pos]);return e
}
// prekid runde pita vlastiti prozor
const pitaj=()=>new Promise(r=>{const d=$('pitaj');d.returnValue='0';d.onclose=()=>r(d.returnValue==='1');d.showModal()})
for(const b of document.querySelectorAll('#pitaj button'))b.onclick=()=>$('pitaj').close(b.value)
let pinned='',players,cols,mode='years',cells,used,selected,score,done,attempts
let day,proofs,teams
const modes=['years','clubs','hnl','daily']
const profile=p=>'https://www.wikidata.org/wiki/Q'+p.id
function board(type,date=zagreb()){
 mode=type
 day=mode==='daily'?date:''
 const url=new URL(location.href)
 if(day)url.searchParams.set('dan',day)
 else url.searchParams.delete('dan')
 history.replaceState(null,'',url)
 const seed=day?Number(day.replaceAll('-','')):Math.floor(Math.random()*4294967296)
 $('chooseLabel').hidden=!['clubs','hnl'].includes(mode)
 if(!$('chooseLabel').hidden){
  $('choose').replaceChildren(new Option('Nasumični klubovi',''))
  for(const [id,label] of teams)if(mode==='clubs'||hnl.includes(id))$('choose').add(new Option(label,id))
  $('choose').value=pinned
 }
 const {heads,rows}=layout(cols,mode,seed,pinned)
 $('review').replaceChildren()
 $('share').hidden=true
 $('next').textContent=day?'Nova HNL mreža':'Nova mreža'
 cells=[];used=new Set();score=attempts=0;done=false
 $('izvj').hidden=true
 $('grid').replaceChildren(el('span',''),...heads.map(stupac))
 for(const pos of rows){
  $('grid').append(redak(pos))
  for(const col of heads){
   const b=el('button','+'),label=positions[pos]+' · '+col.label
   const cell={pos,col,b,label}
   cells.push(cell);b.setAttribute('aria-label',label)
   b.onclick=()=>{
    selected=cell;$('question').textContent=positions[pos]+', '+(col.id?kratko(col):'rođen '+(col.label.startsWith('Do')?'do 1979.':col.label));$('query').value=''
    $('list').replaceChildren(el('p','Upiši nekoliko slova imena ili prezimena.'));$('picker').showModal();$('query').focus()
   }
   $('grid').append(b)
  }
 }
 for(const id of modes){
  $(id).disabled=false;$(id).setAttribute('aria-pressed',String(id===mode))
 }
 $('intro').textContent=mode==='years'?'Tko je rođen tih godina i igra na toj poziciji?':'Tko je igrao na toj poziciji za taj klub?'
 if(day)$('intro').textContent='Dnevni HNL izazov, '+day.split('-').reverse().map(Number).join('. ')+'. Svi danas igraju istu mrežu.'
 $('score').textContent='0 / 9';$('give').disabled=false;$('next').disabled=false
 $('answers').replaceChildren();$('count').textContent=''
 $('msg').textContent='Jedan pokušaj po polju. Isti igrač vrijedi jednom.'
}
function kartica(c,p,hit){
 const k=el('div',p.name);k.className='kar'
 k.style.setProperty('--n',Math.max(p.name.length/1.8,...p.name.split(/[ -]/).map(w=>w.length)))
 if(hit){const [a,b]=c.col.id in dresovi?({447:['#c8102e','#1b3f94'],419:['#1450c8','#fff'],144:['#58b4e8','#fff'],327:['#2456b8','#fff'],11194:['#1f4fb0','#fff'],2362:['#2a62c9','#fff'],999:['#f2c51d','#12743a'],599:['#1d56b5','#fff'],24575:['#d92027','#111'],11083:['#2247c9','#d92027']})[c.col.id]:c.col.id?boje(c.col):['#157a3c','#ffc414'];k.style.setProperty('--a',a);k.style.setProperty('--b',b===a?'#fff':b);k.append(el('small',p.year))}
 return k
}
function submit(p){
 const c=selected
 if(done||c.b.disabled||used.has(p.id))return
 const hit=judge(p,c.pos,c.col,used)==='pogodak'
 used.add(p.id);attempts++;$('picker').close()
 c.b.disabled=true;c.b.replaceChildren(kartica(c,p,hit));c.b.className=hit?'hit':'miss'
 c.b.setAttribute('aria-label',c.label+' · '+p.name+(hit?' ✓':' ✗'))
 if(hit){score++;c.correct=p}
 else dispute(c,p)
 $('score').textContent=score+' / 9'
 $('msg').textContent=(hit?'Pogodak! ':'Promašaj. ')+p.name+', '+positions[p.pos].toLowerCase()+', '+p.year+'.'
 if(attempts===9)finish()
}
function finish(){
 if(done)return
 done=true;$('give').disabled=true;$('izvj').hidden=false;$('izvjN').textContent=score===9?'Puna mreža!':score+' od 9'
 $('msg').textContent=score===9?'Puna mreža!':'Kraj runde. Odgovori su ispod.'
 $('count').textContent='Tvoji pogoci i po jedan primjer za ostala polja.'
 const taken=new Set(cells.filter(c=>c.correct).map(c=>c.correct.id))
 for(const c of cells){
  c.b.disabled=true
  const p=c.correct||players.find(p=>judge(p,c.pos,c.col,taken)==='pogodak')
  if(!p)continue
  taken.add(p.id)
  const line=el('p',c.label),link=el('a',p.name+' ('+p.year+')')
  link.href=p.tm?'https://www.transfermarkt.com/-/leistungsdatenverein/spieler/'+p.tm:profile(p)
  if(c.col.id){
   const evidence=el('button','Dokaz')
   evidence.onclick=()=>check(line,c,p)
   line.append(evidence,' ')
  }
  link.target='_blank';link.rel='noopener noreferrer';line.append(link);$('answers').append(line)
 }
 if(day){
  const grid=cells.map((c,i)=>(c.correct?'🟩':c.b.className==='miss'?'🟥':'⬜')+(i%3===2?'\n':'')).join('')
  const text='Puna mreža · HNL '+day+' · '+score+'/9\n'+grid+'Možeš bolje? '+location.origin+location.pathname+'?dan='+day
  $('share').hidden=false
  $('wa').href='https://api.whatsapp.com/send?text='+encodeURIComponent(text)
  $('copy').textContent='Kopiraj izazov'
  $('copy').onclick=async()=>{
   try{await navigator.clipboard.writeText(text);$('copy').textContent='Kopirano'}
   catch{prompt('Kopiraj izazov',text)}
  }
 }
}
function source(parent,name,url){
 const a=el('a',name);a.href=url;a.target='_blank';a.rel='noopener noreferrer';parent.append(a)
}
function dispute(c,p){
 const box=el('div',''),button=el('button','Ospori odluku')
 button.onclick=()=>check(box,c,p,true)
 box.append(p.name+' · '+c.label+' ',button);$('review').append(box)
}
async function check(box,c,p,appeal=false){
 const result=el('div',p.name+' · '+positions[p.pos]+' · '+p.year+'. · ')
 source(result,'Q'+p.id,profile(p))
 const q=c.label+' · '+p.name+' (Q'+p.id+')'
 box.replaceChildren(el('strong',c.label),result)
 if(p.pos!==c.pos)box.append(el('p','U registru je druga pozicija.'))
 if(c.col.id){
  try{
   proofs??=get('dokazi-svijet.json')
   const records=(await proofs)[c.col.id]?.[p.id]
   if(!records)box.append(el('p','Nema potvrđenog nastupa u našim izvorima. Možeš priložiti dokaz za provjeru.'))
   for(const [src,season,competition,n] of records||[]){
    const wiki=src.startsWith('https://en.wikipedia.org/')
    const line=el('p',season+' · '+(wiki?n+' nastupa':competition+' · '+n+' min')+' · ')
    if(wiki)source(line,'Wikipedija',src)
    else source(line,src,src==='salimt'?'https://github.com/salimt/football-datasets':'https://github.com/dcaribou/transfermarkt-datasets')
    box.append(line)
   }
  }catch{proofs=null;box.append(el('p','Dokaze nije moguće učitati.'));const retry=el('button','Pokušaj ponovno');retry.onclick=()=>check(box,c,p,appeal);box.append(retry)}
 }else if(!c.col.test(p))box.append(el('p','Godina rođenja je izvan raspona.'))
 if(appeal){
  const params=new URLSearchParams({title:'Provjera odgovora · '+q,body:q+'\nJavni izvor i prijedlog ispravka: '})
  source(box,'Otvori prijedlog za javnu provjeru na GitHubu','https://github.com/danielrisavi77-create/puna-mreza/issues/new?'+params)
 }
}
$('query').oninput=()=>{
 const matches=lookup(players,$('query').value),list=$('list')
 list.replaceChildren()
 for(const p of matches.slice(0,40)){
  const peers=matches.filter(m=>m.key===p.key)
  const b=el('button',p.name+(peers.length>1?' · '+p.year+' · Q'+p.id:'')+(used.has(p.id)?' · već odabran':''))
  b.disabled=used.has(p.id);b.onclick=()=>submit(p);list.append(b)
 }
 if(matches.length>40)list.append(el('p','Suzi pretragu za ostale rezultate.'))
 if(!matches.length)list.append(el('p','Nema rezultata za ovaj upit.'))
}
$('choose').onchange=async()=>{
 if(!done&&attempts&&!await pitaj()){$('choose').value=pinned;return}
 pinned=$('choose').value;board(mode)
}
$('close').onclick=()=>$('picker').close()
$('give').onclick=finish
for(const id of [...modes,'next'])$(id).onclick=async()=>{
 if(id===mode)return
 if(done||!attempts||await pitaj()){
  if(id!=='next')pinned=''
  board(id==='next'?(day?'hnl':mode):id)
 }
}
try{
 const [data,clubs]=await Promise.all([veliko('svijet.json'),get('klubovi-svijet.json')])
 players=index(data);cols=columns(clubs,players)
 $('meta').textContent=players.length.toLocaleString('hr-HR')+' igrača iz '+clubs.length+' klubova';$('ucit').hidden=true
 teams=clubs.sort((a,b)=>a[1].localeCompare(b[1],'hr'))
 const date=new URLSearchParams(location.search).get('dan')
 if(validDay(date))board('daily',date)
 else board(mode)
}catch(e){
 console.error(e);$('ucit').hidden=true;$('meta').textContent=''
 $('intro').textContent='Nije uspjelo učitavanje mreže. Provjeri vezu i osvježi stranicu.'
}
