# Puna mreža

Dnevna nogometna mreža 3x3 na hrvatskom. U svako polje ide nogometaš koji spaja klub iz retka i uvjet iz stupca. Cilj: devet polja u 12 pokušaja.

## Pokretanje

`index.html` je cijela igra, otvara se izravno u pregledniku.

## Kako se slaže

Naredbe se pokreću iz mape `alati/`.

| Naredba | Što radi |
|---|---|
| `python3 fetch2.py` i `python3 extra.py` | povlače karijere s Wikidate u `raw.json` i `extra.json` |
| `python3 data.py` | slaže bazu igrača i raspored: 120 dnevnih mreža i 30 za vježbu |
| `python3 build.py` | iz `src.html` i podataka radi `../index.html` |
| `python3 ../test/test_igre.py` | prolazi cijelu igru (treba Playwright) |

Prije objave: ponovno pokretanje `data.py` s novim podacima mijenja raspored, pa i današnju mrežu.

## Podaci

Izvor je Wikidata (CC0). Nastupi za reprezentaciju koji tamo nedostaju ručno su dopunjeni u `data.py`. Baza nije potpuna.

## Sljedeće

1. Točnost baze, uz prijave igrača.
2. Zajednička baza odgovora i stvarna originalnost u postocima.
3. Lige i navijačka ljestvica.
4. Domena i javna objava.
