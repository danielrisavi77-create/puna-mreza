// Jedini put do baze: popis dopuštenih funkcija, anonimna prijava u potpisanom kolačiću.
import pg from 'pg';
import { createHmac, timingSafeEqual } from 'node:crypto';

const FN = { my_state: [], guess: ['p_day', 'p_cell', 'p_player'], give_up: ['p_day'], save_profile: ['p_nick', 'p_klub'],
  create_league: ['p_name'], join_league: ['p_code'], leave_league: ['p_code'], my_leagues: [], club_board: [],
  report: ['p_day', 'p_cell', 'p_player'], report_missing: ['p_day', 'p_cell', 'p_name'], delete_me: [],
  duel_new: ['p_name'], duel_join: ['p_code', 'p_name'], duel_get: ['p_code'], duel_move: ['p_code', 'p_cell', 'p_player'], duel_rematch: ['p_code'] };
const NEW = new Set(['guess', 'give_up', 'save_profile', 'report_missing', 'duel_new', 'duel_join', 'duel_get']); // samo one smiju otvoriti novog igrača
const OPEN = { my_state: null, my_leagues: [], club_board: { players_today: 0, clubs: [] } };
const PO_IP = 300; // novih igrača po adresi na sat (mobilne mreže dijele adresu)

let pool;
const db = () => pool ??= new pg.Pool({ connectionString: process.env.DATABASE_URL, max: 3, idleTimeoutMillis: 10000 });
export const zatvori = async () => { await pool?.end(); pool = undefined; };
// SESSION_SECRET nije obavezan: bez njega se ključ izvodi iz lozinke baze (promjena lozinke tada odjavi sve igrače)
const key = () => { const k = process.env.SESSION_SECRET, d = process.env.DATABASE_URL; if (k) { if (k.length < 32) throw new Error('SESSION_SECRET je prekratak'); return k; }
  const p = d && new URL(d).password; if (!p) throw new Error('DATABASE_URL nije postavljen'); return createHmac('sha256', p).update('puna-mreza:kolacic').digest('hex'); };
const sign = s => createHmac('sha256', key()).update(s).digest('base64url');
const read = req => {
  const m = /(?:^|;\s*)pm=([0-9a-f-]{36})\.([\w-]{43})(?:;|$)/.exec(req.headers.get('cookie') || '');
  if (!m) return null;
  const a = Buffer.from(sign('u:' + m[1])), b = Buffer.from(m[2]);
  return a.length === b.length && timingSafeEqual(a, b) ? m[1] : null;
};
const json = (o, status = 200, cookie) => new Response(JSON.stringify(o), { status, headers: { 'content-type': 'application/json', 'cache-control': 'no-store', ...(cookie ? { 'set-cookie': cookie } : {}) } });

export async function obradi(req, ip = '') {
  const url = new URL(req.url), fn = url.pathname.split('/').pop();
  if (req.method !== 'POST') return json({ error: 'samo_post' }, 405);
  if (!Object.hasOwn(FN, fn)) return json({ error: 'nepoznato' }, 404);
  const site = req.headers.get('sec-fetch-site');
  if (site && site !== 'same-origin') return json({ error: 'druga_stranica' }, 403);
  if (!(req.headers.get('content-type') || '').startsWith('application/json')) return json({ error: 'los_zahtjev' }, 415);
  let body; try { const t = await req.text(); if (t.length > 2000) throw 0; body = JSON.parse(t || '{}'); } catch { return json({ error: 'los_zahtjev' }, 400); }
  if (!body || typeof body !== 'object') return json({ error: 'los_zahtjev' }, 400);
  const args = FN[fn].map(k => ['string', 'number'].includes(typeof body[k]) ? body[k] : null);
  let uid, cookie, c;
  try {
    uid = read(req); c = await db().connect();
    await c.query('begin');
    if (uid && !(await c.query('select 1 from auth.users where id = $1', [uid])).rowCount) uid = null;
    if (!uid) {
      if (!NEW.has(fn)) { await c.query('rollback'); return Object.hasOwn(OPEN, fn) ? json({ data: OPEN[fn] }) : json({ error: 'treba_profil' }, 400); }
      const h = sign('ip:' + ip);
      const n = await c.query("select count(*)::int n from auth.users where ip_hash = $1 and created_at > now() - interval '1 hour'", [h]);
      if (n.rows[0].n >= PO_IP) { await c.query('rollback'); return json({ error: 'previse_zahtjeva' }, 429); }
      uid = (await c.query('insert into auth.users (ip_hash) values ($1) returning id', [h])).rows[0].id;
      cookie = `pm=${uid}.${sign('u:' + uid)}; Path=/; Max-Age=34560000; HttpOnly; SameSite=Lax${url.protocol === 'https:' ? '; Secure' : ''}`;
    }
    await c.query("select set_config('request.jwt.claim.sub', $1, true)", [uid]);
    await c.query('set local role authenticated');
    const r = await c.query(`select public.${fn}(${FN[fn].map((k, i) => `${k} => $${i + 1}`).join(', ')}) as x`, args);
    await c.query('commit');
    if (fn === 'delete_me') cookie = 'pm=; Path=/; Max-Age=0; HttpOnly; SameSite=Lax';
    return json({ data: r.rows[0].x ?? null }, 200, cookie);
  } catch (e) {
    await c?.query('rollback').catch(() => {});
    if (e?.code === 'P0001') return json({ error: e.message }, 400);       // naše poruke
    if (/^(22|23)/.test(e?.code || '')) return json({ error: 'los_zahtjev' }, 400);
    console.error(fn, e?.code, e?.message); return json({ error: 'greska' }, 500);
  } finally { c?.release(); }
}
