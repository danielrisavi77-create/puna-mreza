import assert from 'node:assert/strict'
import {readFileSync} from 'node:fs'
import {index,lookup,positions,columns,judge,draw,bands} from '../docs/svijet.mjs'
const read=f=>JSON.parse(readFileSync(new URL('../docs/'+f,import.meta.url)))
const players=index(read('svijet.json')), clubs=read('klubovi-svijet.json'), cols=columns(clubs)
const ids=new Set(players.map(p=>p.id)), keys=new Map(),reachable=new Set()
assert.equal(ids.size,players.length)
assert.ok(clubs.length>=200)
assert.equal(new Set(clubs.map(c=>c[0])).size,clubs.length)
const marks=new Set()
for(let seed=0;seed<5000;seed++){
 for(const pos of draw([0,1,2,3],seed^0x83a51)){
  for(const type of [false,true]){
   for(const c of draw(cols.filter(c=>!!c.id===type),seed))marks.add(pos+'|'+c.label)
  }
 }
}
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
assert.ok(reachable.size>=100000)
for(const [,name,qs] of clubs){
 assert.equal(new Set(qs).size,qs.length)
 assert.ok(qs.every(id=>ids.has(id)),name)
}
for(const col of cols)for(let pos=0;pos<positions.length;pos++){
 assert.ok(marks.has(pos+'|'+col.label))
 assert.ok(players.filter(p=>p.pos===pos&&col.test(p)).length>=5,col.label)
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
assert.ok(clubs.reduce((s,c)=>s+c[2].length,0)>=29688)
assert.equal(new Set(players.map(p=>p.tm)).size,players.length)
