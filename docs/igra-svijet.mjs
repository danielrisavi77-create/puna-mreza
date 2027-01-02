import {index,lookup,positions,columns,judge,draw} from './svijet.mjs'
const $=id=>document.getElementById(id)
function el(tag,text){const e=document.createElement(tag);e.textContent=text;return e}
const get=async f=>{const r=await fetch(f);if(!r.ok)throw Error(f);return r.json()}
let pinned='',players,cols,mode='years',cells,used,selected,score,done,attempts
function board(type){
 mode=type
 const seed=Math.floor(Math.random()*4294967296)
 $('chooseLabel').hidden=mode!=='clubs'
 const pool=cols.filter(c=>Boolean(c.id)===(mode==='clubs'))
 const focus=pool.find(c=>c.id===Number(pinned))
 const heads=focus?[focus,...draw(pool.filter(c=>c!==focus),seed,2)]:draw(pool,seed)
 const rows=draw([0,1,2,3],seed^0x83a51)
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
 for(const id of ['years','clubs']){
  $(id).disabled=false;$(id).setAttribute('aria-pressed',String(id===mode))
 }
 $('intro').textContent=mode==='years'?'Spoji poziciju i godinu rođenja.':'Spoji poziciju i klub za koji je igrač nastupio.'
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
 $('score').textContent=score+' / 9'
 $('msg').textContent=(hit?'Pogodak! ':'Promašaj. ')+p.name+' · '+positions[p.pos]+' · '+p.year+'.'
 if(attempts===9)finish()
}
function finish(){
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
  link.href='https://www.transfermarkt.com/-/leistungsdatenverein/spieler/'+p.tm
  link.target='_blank';link.rel='noopener noreferrer';line.append(link);$('answers').append(line)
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
 pinned=$('choose').value;board('clubs')
}
$('close').onclick=()=>$('picker').close()
$('give').onclick=finish
for(const id of ['years','clubs','next'])$(id).onclick=()=>{
 if(id===mode)return
 if(done||!attempts||confirm('Prekinuti ovu rundu?'))board(id==='next'?mode:id)
}
try{
 const [data,clubs]=await Promise.all([get('svijet.json'),get('klubovi-svijet.json')])
 players=index(data);cols=columns(clubs)
 $('meta').textContent=players.length.toLocaleString('hr-HR')+' igrača · '+clubs.length+' klubova'
 for(const [id,label] of clubs.sort((a,b)=>a[1].localeCompare(b[1],'hr'))){
  const option=el('option',label);option.value=id;$('choose').append(option)
 }
 board(mode)
}catch{
 $('intro').textContent='Nije uspjelo učitavanje mreže. Provjeri vezu i osvježi stranicu.'
}
