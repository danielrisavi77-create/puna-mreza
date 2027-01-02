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
export function columns(clubs){
 return [...bands.map(([lo,hi],i)=>({label:i?lo+'–'+hi:'Do 1979.',test:p=>p.year>=lo&&p.year<=hi})),...clubs.map(([id,label,ids])=>{
  const set=new Set(ids)
  return {id,label,test:p=>set.has(p.id)}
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
