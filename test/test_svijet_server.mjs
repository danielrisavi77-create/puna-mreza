import assert from 'node:assert/strict'
import {spawn} from 'node:child_process'
import {once} from 'node:events'
const port=process.env.TEST_PORT||'18789'
const server=spawn(process.execPath,['server/lokalno.mjs'],{env:{...process.env,PORT:port,SESSION_SECRET:'x'.repeat(40)}})
try{
 await once(server.stdout,'data',{signal:AbortSignal.timeout(10000)})
 const base='http://127.0.0.1:'+port+'/'
 assert.match(await (await fetch(base)).text(),/href="svijet.html"/)
 for(const name of ['svijet.html','svijet.mjs','igra-svijet.mjs','svijet.json','klubovi-svijet.json','dokazi-svijet.json']){
  const r=await fetch(base+name+'?v=1')
  assert.equal(r.status,200)
  const type=name.split('.').pop()
  assert.ok(r.headers.get('content-type').includes(type==='mjs'?'javascript':type))
  if(type==='json')assert.ok(Object.keys(await r.json()).length>=24)
 }
 console.log('OK, naslovnica i svih šest resursa')
}finally{server.kill()}
