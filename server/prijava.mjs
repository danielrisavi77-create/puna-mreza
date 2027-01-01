// Prijava Googleom, brojanje posjeta i pregled za vlasnika.
// Postavke funkcije: GOOGLE_ID (javna oznaka aplikacije), PREGLED (tajna, sha256 ključa za pregled).
import { createHash, createPublicKey, timingSafeEqual, verify } from 'node:crypto';
const E = process.env; let certs = { do: 0, k: [] };
const kljucevi = async () => { if (Date.now() > certs.do) { const r = await fetch(E.GOOGLE_CERTS || 'https://www.googleapis.com/oauth2/v3/certs'); if (!r.ok) throw new Error('google certs'); certs = { do: Date.now() + 36e5, k: (await r.json()).keys }; } return certs.k; };
const b64 = s => Buffer.from(s, 'base64url');
export async function googleSub(token) {
  const [h, p, s] = String(token || '').split('.'); if (!s || token.length > 4000 || !E.GOOGLE_ID) return null;
  let H, P; try { H = JSON.parse(b64(h)); P = JSON.parse(b64(p)); } catch { return null; }
  if (H.alg !== 'RS256') return null;
  let k = (await kljucevi()).find(x => x.kid === H.kid); if (!k) { if (certs.do - Date.now() < 36e5 - 6e4) { certs.do = 0; k = (await kljucevi()).find(x => x.kid === H.kid); } if (!k) return null; }
  if (!verify('RSA-SHA256', Buffer.from(h + '.' + p), createPublicKey({ key: k, format: 'jwk' }), b64(s))) return null;
  const sad = Date.now() / 1000; if (P.aud !== E.GOOGLE_ID || !['accounts.google.com', 'https://accounts.google.com'].includes(P.iss) || !(P.exp > sad - 60) || !(P.iat < sad + 300)) return null;
  return /^\d{5,40}$/.test(P.sub) ? P.sub : null;
}
const BOT = /bot|crawl|spider|preview|headless|lighthouse|facebookexternalhit|whatsapp|curl|python/i;
export async function racun(fn, req, upit, tko, sign, ip) {
  if (!['google', 'posjet', 'pregled'].includes(fn)) return null;
  let b; try { const t = await req.text(); if (t.length > 6000) throw 0; b = JSON.parse(t || '{}') || {}; } catch { return { b: { error: 'los_zahtjev' }, s: 400 }; }
  try {
    if (fn === 'google') {
      if (!E.GOOGLE_ID) return { b: { error: 'nema_prijave' }, s: 400 };
      const s = await googleSub(b.token); if (!s) return { b: { error: 'losa_prijava' }, s: 400 };
      const u = await upit('select public.google_prijava($1, $2::uuid)', [s, tko()]); return { b: { data: true, pm: `${u}.${sign('u:' + u)}` }, s: 200 };
    }
    if (fn === 'pregled') {
      const a = createHash('sha256').update(String(b.kljuc || '')).digest(), c = Buffer.from(E.PREGLED || '', 'hex');
      if (c.length !== 32 || !timingSafeEqual(a, c)) return { b: { error: 'krivi_kljuc' }, s: 403 };
      const d = JSON.parse(await upit('select public.pregled()', [])); d.raskidi = JSON.parse(await upit('select public.raskidi_popis()', []).catch(() => '[]'));
      return { b: { data: d }, s: 200 };
    }
    const ua = req.headers.get('user-agent') || ''; if (!ua || BOT.test(ua) && !E.POSJET_TEST) return { b: { data: null }, s: 200 };
    const dan = new Date().toISOString().slice(0, 10); let iz = ''; try { iz = typeof b.izvor === 'string' ? b.izvor.toLowerCase().replace(/[^a-z0-9.čćđšž_-]/g, '').slice(0, 60) : ''; } catch {}
    await upit('select public.posjet_upisi($1, $2, $3::boolean)', [sign(`v:${dan}:${ip}:${ua}`).slice(0, 24), iz, String(!!tko())]); return { b: { data: null }, s: 200 }; // trag se mijenja svaki dan, ne može se pratiti osobu
  } catch (e) { console.error(fn, e?.code, e?.message); return { b: { error: 'greska' }, s: 500 }; }
}
