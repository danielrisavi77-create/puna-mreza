# Osvoji Hrvatsku (proba)

Karta Hrvatske na kojoj navijači znanjem osvajaju županije. Nije dio objavljene igre (`docs/`), navijači i bodovi su izmišljeni i žive samo u pregledniku.

- `index.html`, `karta.js`: stranica i igra (three.js 0.180.0 s jsDelivra)
- `podaci.py`: iz granica Natural Earth (javno dobro, `ne_10m_admin_1_states_provinces.geojson`), `alati/klubovi.json` i `alati/sezona.json` slaže `podaci.json`
- Lokalno: `python3 -m http.server -d karta`
