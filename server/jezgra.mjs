// Jedini put do baze: popis dopuštenih funkcija i anonimna prijava potpisanim ključem u zaglavlju x-pm.
// Stranica i API su na različitim adresama, a preglednici tada blokiraju kolačiće.
import { createHmac, timingSafeEqual } from 'node:crypto';
import { placanje } from './stripe.mjs';
import { racun } from './prijava.mjs';

const FN = { my_state: [], guess: ['p_day', 'p_cell', 'p_player'], give_up: ['p_day'], save_profile: ['p_nick', 'p_klub'],
  create_league: ['p_name'], join_league: ['p_code'], leave_league: ['p_code'], my_leagues: [], club_board: [],
  report: ['p_day', 'p_cell', 'p_player'], report_missing: ['p_day', 'p_cell', 'p_name'], delete_me: [],
  run_lov: ['p_kod'], nagrade: [], nagrada_uzmi: ['p_kod'],
  run_start: [], run_get: [], run_guess: ['p_cell', 'p_player'], my_album: [], utrka: [], solutions: ['p_day'],
  statistika: [], serija_stat: [], dan_stat: ['p_day'], plus_stanje: [], arhiva: ['p_day', 'p_cell', 'p_player'], arhiva_popis: [], prijavljen: [],
  duel_new: ['p_name', 'p_kind'], duel_join: ['p_code', 'p_name'], duel_get: ['p_code'], duel_move: ['p_code', 'p_cell', 'p_player'], duel_rematch: ['p_code'] };
const NEW = new Set(['guess', 'give_up', 'save_profile', 'report_missing', 'run_start', 'run_lov', 'duel_new', 'duel_join', 'duel_get']); // samo one smiju otvoriti novog igrača
const OPEN = { my_state: null, my_album: [], run_get: null, statistika: null, serija_stat: null, arhiva_popis: {}, nagrade: null, prijavljen: false, my_leagues: [], club_board: { players_today: 0, clubs: [] } };
const SVI = new Set(['utrka', 'plus_stanje']); // vidi i tko još nije igrao
const STRANICE = (process.env.STRANICE || 'https://puna-mreza.vercel.app').split(','); // odakle se smije zvati

// SESSION_SECRET nije obavezan: bez njega se ključ izvodi iz lozinke baze (promjena lozinke tada odjavi sve igrače)
const key = () => { const k = process.env.SESSION_SECRET, d = process.env.DATABASE_URL; if (k) { if (k.length < 32) throw new Error('SESSION_SECRET je prekratak'); return k; }
  const p = d && new URL(d).password; if (!p) throw new Error('DATABASE_URL nije postavljen'); return createHmac('sha256', p).update('puna-mreza:kljuc').digest('hex'); };
const sign = s => createHmac('sha256', key()).update(s).digest('base64url');
const read = req => {
  const m = /^([0-9a-f-]{36})\.([\w-]{43})$/.exec(req.headers.get('x-pm') || '');
  if (!m) return null;
  const a = Buffer.from(sign('u:' + m[1])), b = Buffer.from(m[2]);
  return a.length === b.length && timingSafeEqual(a, b) ? m[1] : null;
};
const json = (o, status = 200) => new Response(JSON.stringify(o), { status, headers: { 'content-type': 'application/json', 'cache-control': 'no-store' } });

// upit(sql, parametri) vraća prvu vrijednost prvog retka
export const napravi = upit => async (req, ip = '') => {
  const o = req.headers.get('origin'), svoj = !o || o === new URL(req.url).origin || STRANICE.includes(o);
  const r = !svoj ? json({ error: 'druga_stranica' }, 403) : req.method === 'OPTIONS' ? new Response(null, { status: 204 }) : await rijesi(upit, req, ip);
  r.headers.set('vary', 'origin');
  if (svoj && o) for (const [k, v] of [['allow-origin', o], ['allow-headers', 'content-type, x-pm'], ['allow-methods', 'POST'], ['max-age', '86400']]) r.headers.set('access-control-' + k, v);
  return r;
};
async function rijesi(upit, req, ip) {
  const fn = new URL(req.url).pathname.split('/').pop();
  if (req.method !== 'POST') return json({ error: 'samo_post' }, 405);
  const pl = await placanje(fn, req, upit, () => read(req)); if (pl) return json(pl.b, pl.s);
  const rc = await racun(fn, req, upit, () => read(req), sign, ip); if (rc) return json(rc.b, rc.s);
  if (!Object.hasOwn(FN, fn)) return json({ error: 'nepoznato' }, 404);
  if (!(req.headers.get('content-type') || '').startsWith('application/json')) return json({ error: 'los_zahtjev' }, 415);
  let body; try { const t = await req.text(); if (t.length > 2000) throw 0; body = JSON.parse(t || '{}'); } catch { return json({ error: 'los_zahtjev' }, 400); }
  if (!body || typeof body !== 'object') return json({ error: 'los_zahtjev' }, 400);
  const args = Object.fromEntries(FN[fn].map(k => [k, ['string', 'number'].includes(typeof body[k]) ? body[k] : null]));
  try {
    let x = await upit('select public.poziv($1, $2::jsonb, $3::uuid, $4, $5::boolean, $6::boolean)::text', [fn, JSON.stringify(args), read(req), sign('ip:' + ip), String(NEW.has(fn)), String(SVI.has(fn))]);
    x = JSON.parse(x);
    if (x.prazno) return Object.hasOwn(OPEN, fn) ? json({ data: OPEN[fn] }) : json({ error: 'treba_profil' }, 400);
    return json({ data: x.data ?? null, ...(x.novi ? { pm: `${x.novi}.${sign('u:' + x.novi)}` } : {}) });
  } catch (e) {
    if (e?.code === 'P0001') return json({ error: e.message }, e.message === 'previse_zahtjeva' ? 429 : 400);       // naše poruke
    if (/^(22|23)/.test(e?.code || '')) return json({ error: 'los_zahtjev' }, 400);
    console.error(fn, e?.code, e?.message); return json({ error: 'greska' }, 500);
  }
}
