import assert from 'node:assert/strict'
import {readFileSync} from 'node:fs'
import {index,lookup,positions,columns,judge,layout,hnl,zagreb,validDay,safeRow} from '../docs/svijet.mjs'
const read=f=>JSON.parse(readFileSync(new URL('../docs/'+f,import.meta.url)))
const players=index(read('svijet.json')), clubs=read('klubovi-svijet.json'), cols=columns(clubs,players)
const ids=new Set(players.map(p=>p.id)), keys=new Map(),reachable=new Set()
assert.equal(ids.size,players.length)
assert.ok(clubs.length>=500)
assert.equal(new Set(clubs.map(c=>c[0])).size,clubs.length)
const marks=new Set()
const evidence=read('dokazi-svijet.json')
assert.equal(Object.keys(evidence).length,clubs.length)
assert.equal(zagreb(new Date('2027-01-01T23:30:00Z')),'2027-01-02')
assert.equal(zagreb(new Date('2027-06-30T22:15:00Z')),'2027-07-01')
assert.equal(validDay('2027-02-29'),false)
assert.ok(validDay('2028-02-29'))
assert.equal(hnl.length,10)
assert.equal(new Set(hnl).size,10)
function play(mode,seed,pin){
 const {heads,rows}=layout(cols,mode,seed,pin)
 assert.equal(new Set(heads).size,3)
 assert.equal(new Set(rows).size,3)
 if(pin)assert.equal(heads[0].id,pin)
 if(mode==='hnl'||mode==='daily')assert.ok(heads.every(c=>hnl.includes(c.id)))
 const used=new Set()
 for(const pos of rows){
  if(mode!=='years')assert.ok(safeRow(heads,pos))
  for(const c of heads){
   marks.add(pos+'|'+c.label)
   if(mode==='years')continue
   const q=[...c.groups[pos]].find(id=>!used.has(id))
   assert.ok(q,c.label)
   used.add(q)
  }
 }
 if(mode!=='years')assert.equal(used.size,9)
}
for(let seed=0;seed<5000;seed++){
 play('years',seed)
 play('clubs',seed)
 play('daily',20270101+seed)
}
for(const [id] of clubs)for(let s=0;s<12;s++)play('clubs',s,id)
for(const id of hnl)for(let s=0;s<100;s++)play('hnl',s,id)
for(const p of players){
 assert.ok(p.key,p.name)
 keys.set(p.key,1+(keys.get(p.key)||0))
 const col=cols.find(c=>!c.id&&c.test(p))
 assert.ok(col&&marks.has(p.pos+'|'+col.label))
 assert.equal(judge(p,p.pos,col,new Set()),'pogodak')
 assert.equal(judge(p,p.pos,col,new Set([p.id])),'ponovljen')
 assert.equal(judge(p,(p.pos+1)%4,col,new Set()),'promašaj')
 reachable.add(p.id)
}
assert.ok(Array.from(keys.values()).reduce((a,b)=>Math.max(a,b),0)<=40)
assert.ok(reachable.size>=250000)
for(const [id,name,qs] of clubs){
 assert.equal(Object.keys(evidence[id]).length,qs.length)
 for(const q of qs){
  const records=evidence[id][q]
  assert.ok(records?.length)
  for(const [src,season,competition,n] of records){
   assert.ok(season&&competition&&Number.isInteger(n)&&n>0,name)
   assert.ok(['salimt','dcaribou'].includes(src)||src.startsWith('https://en.wikipedia.org/'),src)
  }
 }
 assert.equal(new Set(qs).size,qs.length)
 assert.ok(qs.every(id=>ids.has(id)),name)
}
for(const col of cols)for(let pos=0;pos<positions.length;pos++){
 assert.ok(marks.has(pos+'|'+col.label))
 const minimum=col.id&&!hnl.includes(col.id)&&clubs.findIndex(c=>c[0]===col.id)>=200?1:5
 const count=col.id?col.groups[pos].size:players.filter(p=>p.pos===pos&&col.test(p)).length
 assert.ok(count>=minimum,col.label)
}
const luka=lookup(players,'luka modric')[0]
assert.equal(luka.id,483837)
assert.equal(judge(luka,2,cols.find(c=>c.label==='Real Madrid'),new Set()),'pogodak')
assert.equal(judge(luka,2,cols.find(c=>c.label==='Barcelona'),new Set()),'promašaj')
assert.equal(judge(luka,2,cols.find(c=>c.label==='Tottenham'),new Set()),'pogodak')
console.log(reachable.size,'igrivih,',marks.size,'dostupna presjeka')

assert.equal(lookup(players,'Q483837')[0].name,'Luka Modrić')
assert.equal(lookup(players,'Luka Modrić')[0].id,483837)
assert.equal(clubs.find(c=>c[0]===419)[1],'GNK Dinamo Zagreb')
assert.ok(clubs.reduce((s,c)=>s+c[2].length,0)>=45793)
const linked=players.map(p=>p.tm).filter(t=>t!==null)
assert.equal(new Set(linked).size,linked.length)
assert.ok(linked.length>=158089)
const fake=(...ids)=>({groups:[new Set(ids)]})
assert.ok(!safeRow([fake(1),fake(1,2),fake(3,4)],0))
assert.ok(!safeRow([fake(1,2),fake(1,3),fake(2,4)],0))
assert.ok(safeRow([fake(1,2),fake(1,3),fake(1,4)],0))
