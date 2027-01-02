import {index,lookup,positions,columns,judge,layout,hnl,zagreb,validDay} from './svijet.mjs'
const $=id=>document.getElementById(id)
function el(tag,text){const e=document.createElement(tag);e.textContent=text;return e}
const get=async f=>{const r=await fetch(f);if(!r.ok)throw Error(f);return r.json()}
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
 $('grid').replaceChildren(el('span',''),...heads.map(c=>el('span',c.label)))
 for(const pos of rows){
  $('grid').append(el('span',positions[pos]))
  for(const col of heads){
   const b=el('button','＋'),label=positions[pos]+' · '+col.label
   const cell={pos,col,b,label}
   cells.push(cell);b.setAttribute('aria-label',label)
   b.onclick=()=>{
    selected=cell;$('question').textContent=label;$('query').value=''
    $('list').replaceChildren();$('picker').showModal();$('query').focus()
   }
   $('grid').append(b)
  }
 }
 for(const id of modes){
  $(id).disabled=false;$(id).setAttribute('aria-pressed',String(id===mode))
 }
 $('intro').textContent=mode==='years'?'Spoji poziciju i godinu rođenja.':'Spoji poziciju i klub za koji je igrač nastupio.'
 if(day)$('intro').textContent='Dnevni HNL izazov · '+day+' · Ista mreža za sve. Spoji poziciju i klub.'
 $('score').textContent='0 / 9';$('give').disabled=false;$('next').disabled=false
 $('answers').replaceChildren();$('count').textContent='Rješenja se otkrivaju na kraju.'
 $('msg').textContent='Jedan pokušaj po polju. Isti igrač vrijedi jednom.'
}
function submit(p){
 const c=selected
 if(done||c.b.disabled||used.has(p.id))return
 const hit=judge(p,c.pos,c.col,used)==='pogodak'
 used.add(p.id);attempts++;$('picker').close()
 c.b.disabled=true;c.b.textContent=p.name;c.b.className=hit?'hit':'miss'
 c.b.setAttribute('aria-label',c.label+' · '+p.name+(hit?' ✓':' ✗'))
 if(hit){score++;c.correct=p}
 else dispute(c,p)
 $('score').textContent=score+' / 9'
 $('msg').textContent=(hit?'Pogodak! ':'Promašaj. ')+p.name+' · '+positions[p.pos]+' · '+p.year+'.'
 if(attempts===9)finish()
}
function finish(){
 if(done)return
 done=true;$('give').disabled=true
 $('msg').textContent=score===9?'Puna mreža!':'Kraj runde · '+score+' od 9'
 $('count').textContent='Tvoji pogoci i primjeri za preostala polja'
 const taken=new Set(cells.filter(c=>c.correct).map(c=>c.correct.id))
 for(const c of cells){
  c.b.disabled=true
  const p=c.correct||players.find(p=>judge(p,c.pos,c.col,taken)==='pogodak')
  if(!p)continue
  taken.add(p.id)
  const line=el('p',c.label+' · '),link=el('a',p.name+' ('+p.year+')')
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
$('choose').onchange=()=>{
 if(!done&&attempts&&!confirm('Prekinuti ovu rundu?')){$('choose').value=pinned;return}
 pinned=$('choose').value;board(mode)
}
$('close').onclick=()=>$('picker').close()
$('give').onclick=finish
for(const id of [...modes,'next'])$(id).onclick=()=>{
 if(id===mode)return
 if(done||!attempts||confirm('Prekinuti ovu rundu?')){
  if(id!=='next')pinned=''
  board(id==='next'?(day?'hnl':mode):id)
 }
}
try{
 const [data,clubs]=await Promise.all([get('svijet.json'),get('klubovi-svijet.json')])
 players=index(data);cols=columns(clubs,players)
 $('meta').textContent=players.length.toLocaleString('hr-HR')+' igrača · '+clubs.length+' klubova'
 teams=clubs.sort((a,b)=>a[1].localeCompare(b[1],'hr'))
 const date=new URLSearchParams(location.search).get('dan')
 if(validDay(date))board('daily',date)
 else board(mode)
}catch{
 $('intro').textContent='Nije uspjelo učitavanje mreže. Provjeri vezu i osvježi stranicu.'
}
