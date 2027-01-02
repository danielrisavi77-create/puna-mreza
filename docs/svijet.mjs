export const positions=['Vratar','Obrana','Vezni red','Napad']
export const bands=[[1900,1979],[1980,1984],[1985,1989],[1990,1994],[1995,1999],[2000,2004],[2005,2012]]
export const clean=s=>s.toLowerCase().replaceAll('đ','d').replaceAll('ø','o').replaceAll('ł','l').replaceAll('ß','ss').normalize('NFKD').replace(/\p{M}/gu,'').replace(/[^\p{N}\p{L}]/gu,'')
export function index(data){
 return data.map(([id,name,year,pos,tm])=>({id,name,year,pos,tm,key:clean(name)}))
}
export function lookup(players,s){
 if(/^Q[1-9]\d*$/i.test(s.trim()))return players.filter(p=>p.id===Number(s.trim().slice(1)))
 const key=clean(s)
 if(!key)return []
 // Prvo točna imena, zatim prefiksi. Za prikaz je dovoljno 40 i signal za nastavak.
 const exact=[],prefix=[],part=[]
 for(const p of players){
  if(p.key===key)exact.push(p)
  else if(prefix.length<41&&p.key.startsWith(key))prefix.push(p)
  else if(part.length<41&&p.key.includes(key))part.push(p)
 }
 return exact.concat(prefix,part).slice(0,41)
}
export function columns(clubs,players=[]){
 const byId=new Map(players.map(p=>[p.id,p.pos]))
 return [...bands.map(([lo,hi],i)=>({label:i?lo+'–'+hi:'Do 1979.',test:p=>p.year>=lo&&p.year<=hi})),...clubs.map(([id,label,ids])=>{
  const set=new Set(ids)
  const groups=positions.map(()=>new Set())
  for(const q of ids)groups[byId.get(q)]?.add(q)
  return {id,label,groups,test:p=>set.has(p.id)}
 })]
}
export function judge(p,pos,col,used){
 if(used.has(p.id))return 'ponovljen'
 return p.pos===pos&&col.test(p)?'pogodak':'promašaj'
}
export function draw(items,seed,n=3){
 const a=items.slice()
 for(let i=a.length-1;i>0;i--){
  seed=(Math.imul(seed,1664525)+1013904223)>>>0
  const j=Math.floor(seed/4294967296*(i+1))
  ;[a[i],a[j]]=[a[j],a[i]]
 }
 return a.slice(0,n)
}
export const hnl=[447,419,144,327,11194,2362,999,599,24575,11083]
export function zagreb(date=new Date()){
 return new Intl.DateTimeFormat('sv-SE',{timeZone:'Europe/Zagreb',year:'numeric',month:'2-digit',day:'2-digit'}).format(date)
}
export function validDay(s){
 return /^20\d\d-\d\d-\d\d$/.test(s)&&Number.isFinite(Date.parse(s))&&new Date(s).toISOString().startsWith(s)
}
// Svako polje ima rješenje i nakon bilo koja dva druga pogotka u istom redu.
export function safeRow(heads,pos){
 return heads.every(c=>{
  const group=c.groups[pos]
  if(group.size>=3)return true
  const others=heads.filter(o=>o!==c)
  const shared=others.map(o=>[...group].filter(q=>o.groups[pos].has(q)))
  if(group.size===1)return shared.every(a=>!a.length)
  return group.size===2&&!shared[0].some(q=>shared[1].some(r=>r!==q))
 })
}
export function layout(cols,mode,seed,pin){
 const rows=draw([0,1,2,3],seed^0x83a51,4)
 if(mode==='years')return {heads:draw(cols.filter(c=>!c.id),seed),rows:rows.slice(0,3)}
 const pool=cols.filter(c=>c.id&&(mode==='clubs'||hnl.includes(c.id)))
 const focus=pool.find(c=>c.id===Number(pin))
 const order=draw(pool.filter(c=>c!==focus),seed,pool.length)
 if(focus)order.unshift(focus)
 for(let i=1;i<order.length-1;i++)for(let j=i+1;j<order.length;j++){
  const heads=[order[0],order[i],order[j]]
  const ok=rows.filter(pos=>safeRow(heads,pos))
  if(ok.length>=3)return {heads,rows:ok.slice(0,3)}
 }
 throw Error('Nedovoljno potvrđenih odgovora')
}
