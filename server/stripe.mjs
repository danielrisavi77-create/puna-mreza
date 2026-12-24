// Naplata Plusa preko Stripea (Managed Payments: prodavatelj i PDV su njihovi). Bez paketa, samo HTTP.
// Tajne funkcije: STRIPE_KEY, STRIPE_CIJENA (price_...), STRIPE_WEBHOOK (whsec_...). Dok ih nema, kupnja je ugašena.
import { createHmac, timingSafeEqual } from 'node:crypto';
const E = process.env, API = () => E.STRIPE_API || 'https://api.stripe.com', STRANICA = () => (E.STRANICE || 'https://puna-mreza.vercel.app').split(',')[0];
const zovi = async (put, tijelo) => {
  const r = await fetch(API() + '/v1/' + put, { method: tijelo ? 'POST' : 'GET', headers: { authorization: 'Bearer ' + E.STRIPE_KEY, 'stripe-version': '2025-03-31.basil', ...(tijelo ? { 'content-type': 'application/x-www-form-urlencoded' } : {}) }, body: tijelo && new URLSearchParams(tijelo) });
  const j = await r.json().catch(() => ({})); if (!r.ok) { console.error('stripe', put.split('/')[0], r.status, j.error?.code || j.error?.type); throw new Error('stripe'); } return j;
};
const UID = /^[0-9a-f]{8}(-[0-9a-f]{4}){3}-[0-9a-f]{12}$/;
export function potpisOk(tekst, zaglavlje, sad = Date.now() / 1000) {
  const d = (zaglavlje || '').split(',').map(x => x.split('=')), t = d.find(x => x[0] === 't')?.[1]; if (!t || !E.STRIPE_WEBHOOK || !(Math.abs(sad - t) < 300)) return false;
  const h = createHmac('sha256', E.STRIPE_WEBHOOK).update(t + '.' + tekst).digest(); return d.some(([k, v]) => { if (k !== 'v1') return false; const b = Buffer.from(v || '', 'hex'); return b.length === h.length && timingSafeEqual(b, h); });
}
// vraća { b: tijelo, s: status } ili null ako poziv nije za naplatu
export async function placanje(fn, req, upit, tko) {
  if (!['plus_kupi', 'plus_upravljaj', 'stripe'].includes(fn)) return null;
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
      await upit('select public.plus_upisi($1, to_timestamp($2::float8), $3::boolean, $4, $5)', [u, String(vrijedi), String(!!(p.cancel_at_period_end || p.cancel_at)), typeof p.customer === 'string' ? p.customer : p.customer?.id, p.id]);
      return { b: { ok: true }, s: 200 };
    }
    const u = tko(); if (!u) return { b: { error: 'treba_igrati' }, s: 400 };
    if (fn === 'plus_upravljaj') {
      const k = await upit('select public.plus_kupac($1)', [u]); if (!k) return { b: { error: 'nema_pretplate' }, s: 400 };
      return { b: { data: { url: (await zovi('billing_portal/sessions', { customer: k, return_url: STRANICA() + '/?plus=1' })).url } }, s: 200 };
    }
    if (await upit('select public.ima_plus($1)::text', [u]) === 'true') return { b: { error: 'vec_plus' }, s: 400 };
    const s = await zovi('checkout/sessions', { mode: 'subscription', 'line_items[0][price]': E.STRIPE_CIJENA, 'line_items[0][quantity]': '1', 'managed_payments[enabled]': 'true', locale: 'hr', client_reference_id: u,
      'subscription_data[metadata][uid]': u, success_url: STRANICA() + '/?plus=hvala', cancel_url: STRANICA() + '/?plus=1' });
    return { b: { data: { url: s.url } }, s: 200 };
  } catch (e) { console.error(fn, e?.message); return { b: { error: 'greska' }, s: 500 }; }
}
