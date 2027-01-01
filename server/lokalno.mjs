// Lokalni server: DATABASE_URL=... SESSION_SECRET=... node server/lokalno.mjs
import http from 'node:http';
import { readFile } from 'node:fs/promises';
import pg from 'pg';
import { napravi } from './jezgra.mjs';
const pool = new pg.Pool({ connectionString: process.env.DATABASE_URL }), obradi = napravi(async (q, p) => Object.values((await pool.query(q, p)).rows[0])[0]);
const page = new URL('../docs/index.html', import.meta.url), port = process.env.PORT || 8788;
http.createServer(async (q, s) => {
  const m = q.url.match(/^\/m\/([\w-]+\.(webp|woff2|mp4))$/); if (m) { s.writeHead(200, { 'content-type': { webp: 'image/webp', woff2: 'font/woff2', mp4: 'video/mp4' }[m[2]] }); return s.end(await readFile(new URL('../docs/m/' + m[1], import.meta.url))); }
  if (q.url.startsWith('/pregled')) { s.writeHead(200, { 'content-type': 'text/html; charset=utf-8' }); return s.end(await readFile(new URL('../docs/pregled.html', import.meta.url))); }
  if (!q.url.startsWith('/api/')) { s.writeHead(200, { 'content-type': 'text/html; charset=utf-8' }); return s.end(await readFile(page)); }
  const b = []; for await (const x of q) b.push(x);
  const r = await obradi(new Request(`http://${q.headers.host}${q.url}`, { method: q.method, headers: q.headers, body: q.method === 'POST' ? Buffer.concat(b) : undefined }), q.socket.remoteAddress);
  s.writeHead(r.status, Object.fromEntries(r.headers)); s.end(await r.text());
}).listen(port, () => console.log('http://localhost:' + port));
