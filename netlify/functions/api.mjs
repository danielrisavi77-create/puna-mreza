import { obradi } from '../../api/jezgra.mjs';
export default (req, context) => obradi(req, context.ip);
export const config = { path: '/api/*' };
