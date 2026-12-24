# Puna mreža

Nogometna igra sa sličicama na hrvatskom. U polje mreže 3x3 ide nogometaš koji spaja klub iz retka i uvjet iz stupca, a svaki pogođeni igrač postaje sličica.

- Album (krajnji cilj): 2923 sličice igrača Hajduka, Dinama, Rijeke i Osijeka, momčadi po jedanaest i titule. Čuva se na uređaju.
- Dvoboj: tri sličice u nizu, 45 sekundi po potezu. Rjeđa sličica prelijepi protivnikovu, zlatna je zaštićena. Preko linka, na jednom mobitelu ili protiv računala.
- Današnja mreža: ista za sve, 12 pokušaja, niz, lige i ljestvica navijača.
- Dijeljenje: slika mreže, dvoboja ili albuma i link s izazovom.

Rijetkost dolazi iz broja jezičnih izdanja Wikipedije: 12 i više obična, 4 do 11 rijetka, manje od 4 zlatna. Prag je na dva mjesta: `tier` u `alati/src.html` i `public.tier` u bazi.

## Pokretanje

`index.html` je prototip bez servera, otvara se izravno u pregledniku. `javno/index.html` je prava igra s ligama i traži server.

```bash
npm install
export DATABASE_URL=...      # bilo koji Postgres, npr. Neon
export SESSION_SECRET=...    # nije obavezan; barem 32 znaka, inače se izvodi iz lozinke baze
npm run migriraj
npm start                    # http://localhost:8788
```

## Objava

Neon za bazu, Netlify za stranicu i API. U Netlify ide `DATABASE_URL`, Neonova adresa s `-pooler`. Promjena lozinke baze bez zasebnog `SESSION_SECRET` odjavljuje sve igrače. Tajne ne idu u repozitorij.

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

6217 igrača svih nacionalnosti koji su igrali za bilo koji hrvatski klub ili za reprezentaciju. U redovima mreže zasad su samo Hajduk, Dinamo, Rijeka i Osijek.

Izvori (uzete su samo činjenice): Wikidata, kategorije engleske (preko DBpedije) i hrvatske Wikipedije, članci o sezonama te popisi momčadi iz jugoslavenskih godišnjaka 1946. do 1991. (historical-lineups.com). Skripte su u `alati/izvori/`.

- `dopuna.json`, `dopuna2.json`: Wikipedije i sezone, uz uklonjene greške s obrazloženjem.
- `dopuna3.json`: godišnjaci i provjereni nalazi pretrage, svaki s izvorom.
- `dopuna4.json`: igrači svih ostalih hrvatskih klubova, s popisom klubova.
- `dopuna5.json`: RSSSF, strijelci i sastavi prvaka od 1992. (slobodno uz navođenje autora: Brunislav Matasović, Igor Kramaršić, Bojan Purić, Misha Miladinovich).
- Prijave igrača koji fale: tablica `missing_players`, zbroj po imenu daje `select name, count(*) from missing_players group by key, name order by 2 desc`.
- Oznaka 22: karijera nije potpuna. Kod takvog igrača promašaj ne troši pokušaj.

### Pokrivenost po sezonama

Provjera: `alati/izvori/sastavi.py` uspoređuje bazu sa sastavima svih utakmica, a `momcadi2.py` zbraja nastupe (zbroj / 11 mora dati broj utakmica).

- Potpuno: Hajduk 1946. do danas (osim 1991/92); Dinamo 1946. do 1991.; Rijeka 1946. do danas osim 1948/49 i 1952. do 1955.; Osijek 1948. do 1991. osim 1952., 1952/53, 1975/76 i 1980/81. Vrijedi za prvenstvo, ne i za sve kup utakmice.
- Djelomično: Dinamo od 1992. (sve sezone do 2008. u kojima je bio prvak potvrđene su sastavima prvaka), Osijek od 1992. do 2007., manji klubovi od 1992., svi klubovi prije 1941.

Ne koriste se stranice čiji uvjeti brane prikupljanje ili komercijalnu uporabu (calcio.com, worldfootball.net, Sportnet, Transfermarkt, FBref, hnl.hr i službene stranice klubova).

## Sljedeće

1. Netlify (baza na Neonu je postavljena), pa test s malom grupom. Dvoboj preko linka provjerava protivnikov potez svake dvije sekunde, pa paziti na broj poziva.
2. Točnost baze, uz prijave igrača (tablica `reports`).
3. Domena i javna objava.
