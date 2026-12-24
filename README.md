# Puna mreža

Dnevna nogometna mreža 3x3 na hrvatskom. U svako polje ide nogometaš koji spaja klub iz retka i uvjet iz stupca. Cilj: devet polja u 12 pokušaja.

## Pokretanje

`index.html` je prototip bez servera, otvara se izravno u pregledniku. `javno/index.html` je prava igra s ligama i traži server.

```bash
npm install
export DATABASE_URL=...      # bilo koji Postgres, npr. Neon
export SESSION_SECRET=...    # nasumičnih barem 32 znaka
npm run migriraj
npm start                    # http://localhost:8788
```

## Objava

Neon za bazu, Netlify za stranicu i API. U Netlify idu iste dvije varijable, `DATABASE_URL` neka bude Neonova adresa s `-pooler`. Tajne ne idu u repozitorij.

## Kako je složeno

| Mjesto | Što je |
|---|---|
| `db/migrations/` | tablice i sva pravila igre u Postgres funkcijama |
| `api/jezgra.mjs` | popis dopuštenih funkcija, anonimna prijava u potpisanom kolačiću |
| `netlify/functions/`, `api/lokalno.mjs` | isti API na Netlifyju i lokalno |
| `db/tests/`, `test/` | testovi pravila, prototipa i cijelog toka s dva igrača |

Obrazac za anonimne igrače, lige s kodom i ljestvicu preuzet je iz igre „Baba, nije bilo tako!”.

## Kako se slaže

Naredbe se pokreću iz mape `alati/`.

| Naredba | Što radi |
|---|---|
| `python3 fetch2.py` i `python3 extra.py` | povlače karijere s Wikidate u `raw.json` i `extra.json` |
| `python3 data.py` | slaže bazu igrača i raspored: 120 dnevnih mreža i 30 za vježbu |
| `python3 seed.py` | iz baze igrača radi `../db/seed.sql` |
| `python3 build.py` | iz `src.html` i podataka radi `../index.html` i `../javno/index.html` |
| `python3 ../test/test_igre.py` | prolazi cijelu igru (treba Playwright) |

Prije objave: ponovno pokretanje `data.py` s novim podacima mijenja raspored, pa i današnju mrežu.

## Podaci

2416 igrača. Izvori: Wikidata, kategorije engleske (preko DBpedije) i hrvatske Wikipedije te nastupi po sezonama iz članaka engleske Wikipedije o klubovima, svi iz službenih kopija (`alati/izvori/`). Uzete su samo činjenice, ne i tekst.

- `dopuna.json`, `dopuna2.json`: sve dodano povrh Wikidate, uključujući spojena imena i uklonjene greške s obrazloženjem.
- `jedan_izvor.json`: podaci koje potvrđuje samo jedan izvor, za daljnju provjeru.
- Oznaka 22: igrač čija karijera nije potpuna. Kod njega promašaj ne troši pokušaj.

Najslabije pokriveno: Osijek prije 1990., Rijeka 1946. do 1957., Dinamo 1945. do 1990.

## Sljedeće

1. Netlify (baza na Neonu je postavljena), pa test s malom grupom.
2. Točnost baze, uz prijave igrača (tablica `reports`).
3. Domena i javna objava.
