# Puna mreža

[Plan razvoja u deset faza](PLAN.md)

Nogometna igra sa sličicama na hrvatskom. U polje mreže 3x3 ide nogometaš koji spaja klub iz retka i uvjet iz stupca, a svaki pogođeni igrač postaje sličica.

- Album i utrka (krajnji cilj): tko će prvi skupiti svih 4166 sličica. Više sličica je bolje, a kod istog broja vodi tko je trebao manje pokušaja. Album je na serveru, a na drugi mobitel prelazi linkom.
- Serija (glavni mod): 25 sekundi po sličici i tri života, koliko puta dnevno želiš. Promašaj ili istek vremena uzima život, a popunjena mreža vraća jedan i donosi novu, težu, kasnije i s desetljećima rođenja.
- Dvoboj: tri sličice u nizu, 30 sekundi po potezu. Rjeđa sličica prelijepi protivnikovu, zlatna je zaštićena. Preko linka, na jednom mobitelu ili protiv računala.
- Današnja mreža: ista za sve, 12 pokušaja, niz, lige i ljestvica navijača.
- Nagrade: 30 medalja (sličice, serije, zlatne, klubovi, dani, mreže, dvoboji), svaka nosi paketić sličica koje fale. Paketići pune album, ali ne ulaze u utrku.
- Lov: serija u kojoj je odabrani klub u svakoj mreži, a bar jedan stupac traži sličicu koja fali. Bez lova se 29 sličica ne bi moglo pogoditi. U istoj mreži igrač vrijedi jednom, u sljedećoj opet.
- Statistika: točnost, forma, brzina, znanje po klubovima, album po razdobljima, kalendar i dvoboji. Nakon serije i današnje mreže usporedba sa svim igračima (otvara se od pet drugih igrača). Zbrojevi su u `dnevno`, `znanje` i `dvoboji`, slike s izmišljenim igračima radi `test/slike_statistike.py`.
- Dijeljenje: slika mreže, dvoboja ili albuma i link s izazovom.

Razred sličice dolazi iz broja jezičnih izdanja Wikipedije: 12 i više obična, 4 do 11 rijetka, manje od 4 zlatna. Prag je na dva mjesta: `tier` u `alati/src.html` i `public.tier` u bazi.

## Svjetska mreža

[Trening 3 × 3](docs/svijet.html) sa 158.089 igrača i 200 klubova ima dva načina. Spoji poziciju s godištem ili s klubom za koji postoje potvrđene minute. U klupskoj igri odaberi omiljeni klub, a preostala dva bira igra. Za razdoblja vrijede svi igrači, za klubove 16.731 igrač. Pokreni igru preko HTTP poslužitelja. Ovaj način ne mijenja album ni ligu. [Plan i izvori](PLAN.md) objašnjavaju ograničenja podataka.

U dnevnoj mreži stvarna se učestalost vidi tek nakon završetka i uz najmanje 20 drugih završenih točnih odgovora na polju. Navijački derbi uspoređuje tjedne bodove.

## Pokretanje

`index.html` je prototip bez servera: pokreni `python3 -m http.server` u ovoj mapi i otvori stranicu. `docs/index.html` je prava igra i traži server. U nju ne idu odgovori, samo imena i godine.

```bash
npm install
export DATABASE_URL=...      # bilo koji Postgres, npr. Neon
export SESSION_SECRET=...    # nije obavezan; barem 32 znaka, inače se izvodi iz lozinke baze
npm run migriraj
npm start                    # http://localhost:8788
```

## Objava

- Stranica: Vercel, projekt `puna-mreza`, mapa `docs/` (`vercel.json`). Svako spajanje u `main` objavljuje novu verziju.
- API: Neon Function `igra` iz `server/neon.mjs` (esbuild, jedna datoteka `index.mjs`), postavka `BAZA=mreza`. Adresu baze Neon daje sam. Adresa API-ja je u `alati/api.txt`.
- Dopuštene stranice: `STRANICE` u `server/jezgra.mjs`. Promijeni ih kad stigne domena.
- Besplatni Neon ima milijun poziva mjesečno, a otvoreni dvoboj pita za potez svake dvije sekunde.

## Prijava i pregled

- Prijava Googleom: `server/prijava.mjs` provjerava Googleov potpis, a baza čuva samo oznaku računa. Album s novog uređaja spaja se s računom (`spoji_igrace`). Radi kad se javna oznaka aplikacije upiše u `alati/google.txt` i u postavku funkcije `GOOGLE_ID`.
- Pregled za vlasnika: `/pregled.html`, ključ se unosi jednom. Funkcija zna samo njegov sha256 (`PREGLED`).

## Plus

Neograničene serije i stare dnevne mreže za 2,99 € mjesečno. Bez prednosti: u utrku svima ulazi samo prvih pet serija u danu (`postavke.besplatno`). Isključeno je dok je `postavke.plus = false`.

Uključivanje:

1. Stripe: uključi Managed Payments, napravi proizvod s mjesečnom cijenom 2,99 € i odgovarajućom poreznom oznakom.
2. Webhook na `<API>/api/stripe` za `checkout.session.completed`, `customer.subscription.updated`, `customer.subscription.deleted` i `invoice.paid`.
3. Tajne funkcije `igra`: `STRIPE_KEY`, `STRIPE_CIJENA`, `STRIPE_WEBHOOK`, te `RESEND_KEY` i `POSTA_OD` (pošiljatelj s vlastite domene) za potvrdu raskida. Bez njih se ne može kupiti. Ne idu u repozitorij ni u razgovor.
4. Probna kupnja u Stripeovu testnom načinu, pa `update public.postavke set plus = true`.

Raskid ugovora u prvih 14 dana: gumb na ekranu Plus upiše izjavu, odmah otkaže pretplatu i šalje potvrdu. Povrat novca radi vlasnik u Stripeu, popis je u pregledu pod „Vrati novac”. Nakon povrata: `update public.raskidi set vraceno = now() where pretplata = 'sub_...'`.

Prije naplate fale: uključena prijava Googleom, podaci u `alati/voditelj.json` i domena za e-mail.

## Zaštita od varanja

- Sat, mrežu i provjeru vodi server. Stranica ne zna točne odgovore, a rješenje dobije tek nakon kraja.
- Odgovor brži od sekunde se odbija. Prosjek ispod tri sekunde na 60 odgovora ili 300 pogodaka u seriji šalje igrača na provjeru i miče ga s ljestvice.
- Provjera: `select p.nick, r.* from race r join profiles p on p.id = r.user_id where sumnja is not null`. Vraćanje: `update race set sumnja = null, t_sum = 0, t_n = 0 where user_id = ...`. Micanje: `hidden = true`.
- Što ostaje: baza s odgovorima je u ovom javnom repozitoriju, a netko može brzo i googlati. Prije nagrade repozitorij treba biti privatan.

## Kako je složeno

| Mjesto | Što je |
|---|---|
| `db/migrations/` | tablice i sva pravila igre u Postgres funkcijama |
| `server/jezgra.mjs` | popis dopuštenih funkcija, anonimna prijava potpisanim ključem |
| `server/neon.mjs`, `netlify/functions/`, `server/lokalno.mjs` | isti API na Neonu, Netlifyju i lokalno |
| `db/tests/`, `test/` | testovi pravila, prototipa i cijelog toka s dva igrača |

Obrazac za anonimne igrače, lige s kodom i ljestvicu preuzet je iz igre „Baba, nije bilo tako!”.

## Kako se slaže

Naredbe se pokreću iz mape `alati/`.

| Naredba | Što radi |
|---|---|
| `python3 fetch2.py` i `python3 extra.py` | povlače karijere s Wikidate u `raw.json` i `extra.json` |
| `python3 data.py` | slaže bazu igrača i raspored: 120 dnevnih mreža i 30 za vježbu |
| `python3 seed.py` | iz baze igrača radi `../db/seed.sql` |
| `python3 build.py` | iz `src.html` i podataka radi `../index.html` i `../docs/index.html` |
| `python3 ../test/test_igre.py` | prolazi cijelu igru (treba Playwright) |

Prije objave: ponovno pokretanje `data.py` s novim podacima mijenja raspored, pa i današnju mrežu.

## Slike

Sve slike u `docs/m/` su vlastiti renderi iz Blendera (`pip install bpy opencv-python-headless`), skripte su u `maketa/`. Nema fotografija, stvarnih osoba ni grbova.

| Skripta | Što radi |
|---|---|
| `tribina.py` | noćna utakmica za naslovnicu (`m` mobitel, `s` široko) i protivnička tribina (`t`) |
| `ljudi.py` | navijači i igrači: slobodna (CC0) mreža tijela iz projekta MakeHuman (`MH` je put do `mpfb2/src/mpfb/data`), poze, odjeća, šalovi |
| `dresovi.py`, `oboji.py` | platneni dresovi iz simulacije tkanine u tri razdoblja, pa boje svih klubova iz `alati/klubovi.json` |
| `nagrade.py` | medalje i paketić |
| `scena.py`, `znacke.py` | trava, beton, folije, polica, značke |
| `pokret.py`, `film.py` | živa naslovnica: 16 kadrova navijača koji skaču, pa petlja od 4 s s maglom, dimom i bljeskovima (`noc-m.mp4`, `noc-s.mp4`) |
| `mjesta.py` | zaglavlja ekrana: svlačionica (album), vitrina (nagrade), tunel (dvoboj) |
| `najava.py` | video 1080x1920 za društvene mreže: stadion sloj po sloj |
| `zavrsi.py`, `slozi.py` | magla po dubini, snopovi reflektora, završna obrada i pakiranje u webp |

Video naslovnice učita se tek nakon stranice, stane kad se ne gleda, a ne učitava se uz štednju podataka ni kad je na uređaju uključeno smanjeno kretanje.

## Podaci

Klubovi su u `alati/klubovi.json`: šifra, ime, razina (1 velika četiri, 2 dugogodišnji prvoligaši, 3 ostali) i boje dresa. Iz njega se pune redovi mreža, album, dresovi i tablica `klubovi`. Šifre od 64 naviše su manji klubovi i u masci igrača stoje na bitu (šifra - 32). Raspored dnevnih mreža mijenja `python3 raspored.py <dan>`, a već odigrani dani se ne diraju.

6184 igrača svih nacionalnosti koji su igrali za bilo koji hrvatski klub ili za reprezentaciju.

Izvori (uzete su samo činjenice): Wikidata, kategorije engleske (preko DBpedije) i hrvatske Wikipedije, članci o sezonama te popisi momčadi iz jugoslavenskih godišnjaka 1946. do 1991. (historical-lineups.com). Skripte su u `alati/izvori/`.

- `dopuna.json`, `dopuna2.json`: Wikipedije i sezone, uz uklonjene greške s obrazloženjem.
- `dopuna3.json`: godišnjaci i provjereni nalazi pretrage, svaki s izvorom.
- `dopuna4.json`: igrači svih ostalih hrvatskih klubova, s popisom klubova.
- `dopuna5.json`: RSSSF, strijelci i sastavi prvaka od 1992. (slobodno uz navođenje autora: Brunislav Matasović, Igor Kramaršić, Bojan Purić, Misha Miladinovich).
- `dopuna6.json`: naknadno nađene godine rođenja i igrači upisani pod dva imena. Seed prebacuje već osvojene sličice na novi zapis.
- `dopuna7.json`: karijere 16 poznatijih igrača dopunjene nakon provjere 200 imena prema Wikipediji.
- Izgled „Kvartovski teren”: tribina, limeni semafor, reklame uz aut i razglas. Reklame na početnoj su izmišljene šale, mjesto za buduće sponzore. Bez grbova i znakova klubova i lige.
- `docs/slika.jpg` je slika za podijeljeni link, radi je `alati/slika.py`.
- Portreti su izmišljeni i crtaju se u pregledniku (`lik` u `alati/src.html`). Fotografije igrača se ne koriste.
- Prijave igrača koji fale: tablica `missing_players`, zbroj po imenu daje `select name, count(*) from missing_players group by key, name order by 2 desc`.
- Oznaka 22: karijera nije potpuna. Kod takvog igrača promašaj ne troši pokušaj.

### Ova sezona

Podaci za `alati/sezona.json` dolaze samo s engleske Wikipedije (CC BY-SA 4.0): momčadi svih deset klubova, a sa stranica igrača godina rođenja, A reprezentacija, mlade momčadi i bivši klubovi. Pojedinačne godine iz objava klubova i HNS-a su u `sezona_dopuna.json`. Osvježavanje: obriši `/tmp/wiki`, pokreni `python3 alati/izvori/sezona_wiki.py`, pa u `alati` `seed.py` i `build.py`, i učitaj bazu. Do 2. siječnja 2027. podaci su bili sa Sportneta, čiji uvjeti to brane, pa su uklonjeni. Kad podatak fali, igra to kaže i ne oduzima život. Provjera: `test/test_sezona.py`.

### Ljestvica navijača

Tjedna (od ponedjeljka): zbroj najboljih 11 sezonskih serija po klubu. Seriju sudi baza (`017_navijaci.sql`), a poziva se kroz postojeći API: `run_lov` s kodom 900, pa `run_guess` i `run_get`; tablica stiže u `utrka` pod `sez`. Odgovori sezone javni su na stranici, zato prosjek ispod 3 s (od 30 pogodaka) i serije od 200 naviše čekaju ručnu provjeru: `select * from sez_naj where sumnja is not null`, a odobrava se s `update sez_naj set sumnja = null where user_id = ... and tj = ...`. Poslije osvježavanja sezone treba i `python3 alati/seed.py` pa učitavanje baze. Testovi: `db/tests/test_navijaci.py`, `test/test_navijaci.py`.

### Pokrivenost po sezonama

Provjera: `alati/izvori/sastavi.py` uspoređuje bazu sa sastavima svih utakmica, a `momcadi2.py` zbraja nastupe (zbroj / 11 mora dati broj utakmica).

- Potpuno: Hajduk 1946. do danas (osim 1991/92); Dinamo 1946. do 1991.; Rijeka 1946. do danas osim 1948/49 i 1952. do 1955.; Osijek 1948. do 1991. osim 1952., 1952/53, 1975/76 i 1980/81. Vrijedi za prvenstvo, ne i za sve kup utakmice.
- Djelomično: Dinamo od 1992. (sve sezone do 2008. u kojima je bio prvak potvrđene su sastavima prvaka), Osijek od 1992. do 2007., manji klubovi od 1992., svi klubovi prije 1941.

Ne koriste se stranice čiji uvjeti brane prikupljanje ili komercijalnu uporabu (calcio.com, worldfootball.net, Sportnet, Transfermarkt, FBref, SofaScore, hnl.hr i službene stranice klubova).

## Sljedeće

1. Test s malom grupom.
2. Točnost baze, uz prijave igrača (tablica `reports`).
3. Domena i javna objava.
