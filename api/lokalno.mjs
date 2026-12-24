// Lokalni server: DATABASE_URL=... SESSION_SECRET=... node api/lokalno.mjs
import http from 'node:http';
import { readFile } from 'node:fs/promises';
import { obradi } from './jezgra.mjs';
const page = new URL('../javno/index.html', import.meta.url), port = process.env.PORT || 8788;
http.createServer(async (q, s) => {
  if (!q.url.startsWith('/api/')) { s.writeHead(200, { 'content-type': 'text/html; charset=utf-8' }); return s.end(await readFile(page)); }
  const b = []; for await (const x of q) b.push(x);
  const r = await obradi(new Request(`http://${q.headers.host}${q.url}`, { method: q.method, headers: q.headers, body: q.method === 'POST' ? Buffer.concat(b) : undefined }), q.socket.remoteAddress);
  s.writeHead(r.status, Object.fromEntries(r.headers)); s.end(await r.text());
}).listen(port, () => console.log('http://localhost:' + port));
