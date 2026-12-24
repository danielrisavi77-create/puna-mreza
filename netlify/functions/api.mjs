import { napravi } from '../../server/jezgra.mjs';
import { upit } from '../../server/neon.mjs';
const obradi = napravi(upit);
export default (req, context) => obradi(req, context.ip);
export const config = { path: '/api/*' };
