// Naplata Plusa preko Stripea (Managed Payments: prodavatelj i PDV su njihovi). Bez paketa, samo HTTP.
// Tajne funkcije: STRIPE_KEY, STRIPE_CIJENA (price_...), STRIPE_WEBHOOK (whsec_...), RESEND_KEY i POSTA_OD za potvrdu raskida. Dok ih nema, kupnja je ugašena.
import { createHmac, timingSafeEqual } from 'node:crypto';
const E = process.env, API = () => E.STRIPE_API || 'https://api.stripe.com', STRANICA = () => (E.STRANICE || 'https://puna-mreza.vercel.app').split(',')[0];
const zovi = async (put, tijelo, nacin) => {
  const r = await fetch(API() + '/v1/' + put, { method: nacin || (tijelo ? 'POST' : 'GET'), headers: { authorization: 'Bearer ' + E.STRIPE_KEY, 'stripe-version': '2025-03-31.basil', ...(tijelo ? { 'content-type': 'application/x-www-form-urlencoded' } : {}) }, body: tijelo && new URLSearchParams(tijelo) });
  const j = await r.json().catch(() => ({})); if (!r.ok) { console.error('stripe', put.split('/')[0], r.status, j.error?.code || j.error?.type); throw new Error('stripe'); } return j;
};
// potvrda raskida mora stići na trajnom mediju, zato e-mail (Resend)
const posalji = async (kome, naslov, text, kljuc) => {
  const r = await fetch((E.RESEND_API || 'https://api.resend.com') + '/emails', { method: 'POST', headers: { authorization: 'Bearer ' + E.RESEND_KEY, 'content-type': 'application/json', 'idempotency-key': kljuc }, body: JSON.stringify({ from: E.POSTA_OD, to: [kome], subject: naslov, text }) });
  if (!r.ok) { console.error('posta', r.status); throw new Error('posta'); }
};
const potvrda = r => `Potvrda o primitku izjave o raskidu ugovora

Ugovor: pretplata Plus, Puna mreža
Oznaka pretplate: ${r.pretplata}
Ime: ${r.ime}
Kupnja: ${r.kupnja}
E-mail: ${r.email}
Izjava primljena: ${r.at} (po hrvatskom vremenu)

Izjava: Raskidam ugovor o pretplati Plus.

Cijeli plaćeni iznos vraćamo najkasnije 14 dana od primitka izjave, na način plaćanja kojim je kupnja obavljena.`;
const red = (x, n) => typeof x === 'string' ? x.replace(/[\s\p{C}]+/gu, ' ').trim().slice(0, n) : '';
async function raskid(u, req, upit) {
  let b; try { const t = await req.text(); if (t.length > 2000) throw 0; b = JSON.parse(t) || {}; } catch { return { b: { error: 'los_zahtjev' }, s: 400 }; }
  const ime = red(b.ime, 100), kupnja = red(b.kupnja, 200), email = red(b.email, 200);
  if (ime.length < 2 || !kupnja || !/^[^\s@<>,;"]+@[^\s@<>,;"]+\.[^\s@<>,;"]{2,}$/.test(email)) return { b: { error: 'raskid_podaci' }, s: 400 };
  let r; try { r = JSON.parse(await upit('select public.raskid_upisi($1, $2, $3, $4)', [u, ime, kupnja, email])); } catch (e) { if (e?.code === 'P0001') return { b: { error: e.message }, s: 400 }; throw e; }
  // izjava je od ovog trenutka zapisana i vrijedi; ako Stripe ili pošta zakažu, vlasnik to vidi u pregledu
  let otkazano = r.otkazano, poslano = r.poslano; const text = potvrda(r);
  if (!otkazano) try { await zovi('subscriptions/' + encodeURIComponent(r.pretplata), null, 'DELETE'); otkazano = true; }
    catch { try { otkazano = (await zovi('subscriptions/' + encodeURIComponent(r.pretplata))).status === 'canceled'; } catch {} }
  if (!poslano) try { await posalji(r.email, 'Potvrda o raskidu ugovora, Puna mreža', text, 'raskid-' + r.pretplata); poslano = true; } catch {}
  await upit('select public.raskid_stanje($1, $2::boolean, $3::boolean)', [r.pretplata, String(otkazano), String(poslano)]);
  return { b: { data: { at: r.at, email: r.email, poslano, text } }, s: 200 };
}
const UID = /^[0-9a-f]{8}(-[0-9a-f]{4}){3}-[0-9a-f]{12}$/;
export function potpisOk(tekst, zaglavlje, sad = Date.now() / 1000) {
  const d = (zaglavlje || '').split(',').map(x => x.split('=')), t = d.find(x => x[0] === 't')?.[1]; if (!t || !E.STRIPE_WEBHOOK || !(Math.abs(sad - t) < 300)) return false;
  const h = createHmac('sha256', E.STRIPE_WEBHOOK).update(t + '.' + tekst).digest(); return d.some(([k, v]) => { if (k !== 'v1') return false; const b = Buffer.from(v || '', 'hex'); return b.length === h.length && timingSafeEqual(b, h); });
}
// vraća { b: tijelo, s: status } ili null ako poziv nije za naplatu
export async function placanje(fn, req, upit, tko) {
  if (!['plus_kupi', 'plus_upravljaj', 'plus_raskid', 'stripe'].includes(fn)) return null;
  if (!E.STRIPE_KEY || !E.STRIPE_CIJENA) return { b: { error: 'nema_placanja' }, s: 400 };
  try {
    if (fn === 'stripe') {
      const t = await req.text(); if (t.length > 3e5 || !potpisOk(t, req.headers.get('stripe-signature'))) return { b: { error: 'los_potpis' }, s: 400 };
      const e = JSON.parse(t), o = e.data?.object || {};
      const id = o.object === 'subscription' ? o.id : o.object === 'checkout.session' ? o.subscription : o.object === 'invoice' ? o.parent?.subscription_details?.subscription : null;
      if (!id || !/^(checkout\.session\.completed|customer\.subscription\.|invoice\.paid)/.test(e.type)) return { b: { ok: true }, s: 200 };
      const p = await zovi('subscriptions/' + encodeURIComponent(id)), u = p.metadata?.uid;               // uvijek svježe stanje, redoslijed poruka nije zajamčen
      if (!UID.test(u || '')) return { b: { ok: true }, s: 200 };
      const vrijedi = ['active', 'trialing', 'past_due'].includes(p.status) ? (p.items?.data?.[0]?.current_period_end || 0) + 86400 : Math.min(Date.now() / 1000, p.ended_at || Infinity);
      if (p.start_date) await upit('select public.plus_od($1, to_timestamp($2::float8))', [p.id, String(p.start_date)]);
      await upit('select public.plus_upisi($1, to_timestamp($2::float8), $3::boolean, $4, $5)', [u, String(vrijedi), String(!!(p.cancel_at_period_end || p.cancel_at)), typeof p.customer === 'string' ? p.customer : p.customer?.id, p.id]);
      return { b: { ok: true }, s: 200 };
    }
    const u = tko(); if (!u) return { b: { error: 'treba_igrati' }, s: 400 };
    if (fn === 'plus_upravljaj') {
      const k = await upit('select public.plus_kupac($1)', [u]); if (!k) return { b: { error: 'nema_pretplate' }, s: 400 };
      return { b: { data: { url: (await zovi('billing_portal/sessions', { customer: k, return_url: STRANICA() + '/?plus=1' })).url } }, s: 200 };
    }
    if (fn === 'plus_raskid') return await raskid(u, req, upit);
    if (!E.RESEND_KEY || !E.POSTA_OD) return { b: { error: 'nema_placanja' }, s: 400 };   // bez potvrde raskida ne smije biti ni prodaje
    if (await upit('select public.ima_plus($1)::text', [u]) === 'true') return { b: { error: 'vec_plus' }, s: 400 };
    const s = await zovi('checkout/sessions', { mode: 'subscription', 'line_items[0][price]': E.STRIPE_CIJENA, 'line_items[0][quantity]': '1', 'managed_payments[enabled]': 'true', locale: 'hr', client_reference_id: u,
      'subscription_data[metadata][uid]': u, success_url: STRANICA() + '/?plus=hvala', cancel_url: STRANICA() + '/?plus=1' });
    return { b: { data: { url: s.url } }, s: 200 };
  } catch (e) { console.error(fn, e?.message); return { b: { error: 'greska' }, s: 500 }; }
}
