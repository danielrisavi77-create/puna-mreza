// DATABASE_URL=... node server/migriraj.mjs   (primjenjuje nove migracije i osvježava igrače)
import pg from 'pg';
import { readdir, readFile } from 'node:fs/promises';
const D = new URL('../db/', import.meta.url), c = new pg.Client({ connectionString: process.env.DATABASE_URL }); await c.connect();
await c.query('create table if not exists public._migracije (ime text primary key, kad timestamptz default now()); revoke all on public._migracije from public');
for (const f of (await readdir(new URL('migrations/', D))).sort()) {
  if ((await c.query('select 1 from public._migracije where ime=$1', [f])).rowCount) continue;
  await c.query('begin'); await c.query(await readFile(new URL('migrations/' + f, D), 'utf8'));
  await c.query('insert into public._migracije (ime) values ($1)', [f]); await c.query('commit'); console.log('primijenjeno', f);
}
await c.query(await readFile(new URL('seed.sql', D), 'utf8')); console.log('igrači i mreže osvježeni'); await c.end();
