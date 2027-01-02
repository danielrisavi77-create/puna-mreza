// Slaže živu kartu u docs/ (karta.html, m/karta.js, m/karta.json): npm i && node karta/slozi.mjs
import { build } from 'esbuild'; import { readFileSync as r, writeFileSync as w, copyFileSync, existsSync } from 'node:fs'; import { createHash } from 'node:crypto';
const K = new URL('.', import.meta.url).pathname, D = K + '../docs/', api = r(K + '../alati/api.txt', 'utf8').trim();
const o = await build({ entryPoints: [K + 'karta.js'], bundle: true, minify: true, format: 'esm', target: 'es2022', write: false, legalComments: 'none', alias: { 'three/addons': 'three/examples/jsm' } });
w(D + 'm/karta.js', '/* three.js 0.180.0, MIT, three.js authors */\n' + o.outputFiles[0].text); copyFileSync(K + 'podaci.json', D + 'm/karta.json');
const v = f => createHash('sha1').update(r(D + 'm/' + f)).digest('hex').slice(0, 8);
let h = r(K + 'index.html', 'utf8'); const z = (a, b) => { if (!h.includes(a)) throw Error(a); h = h.replaceAll(a, b); };
h = h.replace(/<script type="importmap">.*?<\/script>\n/s, '').replace(/<meta name="claude:search"[^>]*>\n/, '<meta name="description" content="Karta Hrvatske koju navijači osvajaju znanjem. Odaberi klub, napadni županiju i pomakni granicu."><meta property="og:title" content="Osvoji Hrvatsku"><meta property="og:description" content="Navijači znanjem osvajaju županije. Koja je tvoja?"><meta property="og:image" content="https://puna-mreza.vercel.app/m/karta-og.jpg">\n');
z('url(', 'url(m/'); z('Proba. Navijači su izmišljeni.', 'Navijači znanjem osvajaju županije.'); z('Natrag u Punu mrežu" hidden', 'Natrag u Punu mrežu"');
z('<script type="module" src="karta.js"></script>', `<script>KARTA_API=location.hostname==='localhost'?'':'${api}';KARTA_M='m/';KARTA_P='m/karta.json?${v('karta.json')}'</script><script type="module" src="m/karta.js?${v('karta.js')}"></script>`);
w(D + 'karta.html', h); console.log('karta.js', Math.round(o.outputFiles[0].contents.length / 1024) + ' kB');
