import { napravi } from '../../api/jezgra.mjs';
import { upit } from '../../api/neon.mjs';
const obradi = napravi(upit);
export default (req, context) => obradi(req, context.ip);
export const config = { path: '/api/*' };
