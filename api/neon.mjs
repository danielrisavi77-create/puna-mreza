// API na Neonu (Neon Functions) ili Netlifyju: svaki poziv je jedan HTTP upit prema bazi, bez vanjskih paketa.
import { napravi } from './jezgra.mjs';
export const upit = async (query, params) => {
  const a = new URL(process.env.DATABASE_URL), h = a.hostname.replace(/^[^.]+\./, 'api.');
  if (process.env.BAZA) a.pathname = '/' + process.env.BAZA; // Neon funkciji sam daje adresu baze neondb, a igra je u bazi mreza
  const u = a.href;
  const r = await fetch(`https://${h}/sql`, { method: 'POST', body: JSON.stringify({ query, params }),
    headers: { 'Neon-Connection-String': u, 'Neon-Raw-Text-Output': 'true', 'Neon-Array-Mode': 'true' } });
  const j = await r.json().catch(() => ({}));
  if (!r.ok) throw Object.assign(new Error(j.message || 'baza ' + r.status), { code: j.code });
  return j.rows[0][0];
};
const obradi = napravi(upit);
export default { fetch: req => obradi(req, (req.headers.get('x-forwarded-for') || '').split(',').pop().trim()) };
