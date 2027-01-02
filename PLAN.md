# Puna mreža • razvoj u deset faza

Stanje 2. siječnja 2027. Plan je podijeljen na izdanja koja se mogu provjeriti zasebno. Prvo izdanje povezuje pouzdane podatke, usporedbu odgovora nakon igre i poziv na tjedni derbi. Preporučeni slijed je 1, 2 i 4 usporedno, 3 prije javnog pilota, zatim 5–10 prema rezultatima pilota.

## HNL i svijet • pet prioriteta

| Prioritet | Rezultat | Sljedeća provjera |
|---|---|---|
| 1. HNL | Svih deset klubova iz sezone 2026/27 ima barem pet kandidata na svakoj poziciji. Izbornik HNL dopušta odabir kluba. | Dopunjavati karijere po sezoni i klubu. Igrač iz kadra bez potvrđenog nastupa ne ulazi u odgovor. |
| 2. Baza | 259.337 jedinstvenih QID-ova u igri po godištu. Klupski način koristi 22.530 igrača, 45.793 veze i 509 klubova. | Povećavati broj kandidata na rijetkim pozicijama. Zadržati test da drugi pogoci ne mogu iscrpiti sva rješenja. |
| 3. Navijači | [Migracija 020](db/migrations/020_prvenstva.sql) i prikaz trenutačnog i prethodnog mjeseca i sezone. Ponedjeljak određuje razdoblje, prvi ponedjeljak u srpnju otvara sezonu. Zbrajaju se tjedni bodovi jedanaestorice, izjednačeni dijele mjesto. | Nakon primjene migracije provjeriti odgovor utrka na produkciji. Stara baza prikazuje tjedni derbi. |
| 4. Dnevni izazov | Isti datum u Zagrebu daje istu HNL mrežu. Nakon završetka moguće je kopirati rezultat i podijeliti poveznicu preko WhatsAppa bez imena i rješenja. | Pratiti povratak prijatelja. Izazov je trening, ponavljanje je dopušteno. |
| 5. Ospori odluku | Za promašaj se uspoređuje pozicija, godište ili zaseban zapis nastupa. Na zahtjev se otvara pripremljeni GitHub obrazac za javnu prijavu. | Ručno pregledati nove izvore prije promjene registra. Bez automatskog slanja i prepisivanja bodova. |

### Obnova izdanja

Polazna je revizija `66f8fe6`. Iz nje izdvojiti `docs/svijet.json` i `docs/klubovi-svijet.json` u direktorij `staro`. Lokalni ulazi uključuju Reep v0, dvije tablice za provjeru datuma, SQLite agregat nastupa i arhivu dokaza prvih 200 klubova. Zadržati ranije igrače i sve njihove veze. Pregledati razlike prije objave.

```sh
python3 alati/uvoz_reep.py staro/svijet.json people.csv izvoz player_profiles.csv players.csv.gz
python3 alati/prosiri_klubove.py staro/svijet.json staro/klubovi-svijet.json karijere.sqlite klubovi
python3 alati/sazmi_dokaze.py klubovi staro/dokazi.csv
python3 alati/hnl_nastupi.py alati/hnl_clanci.json wiki hnl.json --preuzmi
python3 alati/spoji_hnl.py klubovi hnl.json izvoz
bash alati/provjeri.sh
```

Uvoz iz [Reepa](https://github.com/withqwerty/reep) daje 101.248 novih zapisa s datumom i pozicijom iz jednog registra. Izostavljeni su dvojbeni datumi, 1. siječnja, nejasna imena i podudaranja normaliziranih imena. Za 94.330 igrača bez Transfermarkt ID-a koristi se poveznica na Wikidatu. Točnost svih profila nije ručno potvrđena. Pozicije iz prethodnog izdanja ostaju sačuvane, uključujući 6.585 razlika prema razvrstavanju Reepa koje treba pregledati.

Za HNL su izdvojena 352 zapisa o nastupima iz [182 članka](alati/hnl_clanci.json) engleske Wikipedije. Podaci su sažeti i povezani s QID-ovima. Autori i povijest dostupni su preko revizija u [dokazima](docs/dokazi-svijet.json). Prerađeni zapisi Wikipedije dostupni su pod [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). Potrebni su lxml i curl. Za ponavljanje s istim snimkama izostaviti opciju za preuzimanje. Podaci dcaribou i stariji dokazi opisani su niže. Za svaki par čuva se najmanje jedan dokaz, ne nužno čitava karijera.

## Prethodno izdanje Svjetske mreže • šest prioriteta

Igrač se računa jednom prema QID-u. Mora biti pretraživ i prihvaćen na barem jednom polju mreže koju generator može ponuditi. Za svaki presjek postoje najmanje petorica kandidata. [Test igrivosti](test/test_svijet.mjs) koristi isti odabir polja i provjeru odgovora kao [igra](docs/svijet.html). Trening je odvojen od natjecateljskog albuma.

| Prioritet | Isporučeno u kodu | Sljedeća provjera |
|---|---|---|
| 1. Karijere | Svih 158.089 identiteta može se upisati prema godištu i poziciji. U 200 klubova zabilježeno je 29.688 veza za 16.731 igrača. | Dopuniti HNL. Dinamo je prešao prag za sva četiri reda. Hajduku nedostaju dva vratara, Rijeci četiri. |
| 2. Hrvatska povijest | [40 dopuna godina](alati/godine2026.csv) i prijenos sličica. Album raste s 4.131 na 4.166 dostupnih sličica. Sezona ima 315 igrača nakon prijelaza na Wikipediju u #24. | Preostale 1.952 godine provjeravati po klubu i sezoni. Prvo razriješiti imenjake. |
| 3. Zajednički registar | [Javni presjek](docs/svijet.json) s brojem QID-a, imenom, godinom, pozicijom i Transfermarkt ID-jem. Jedanaest u verziji 6 koristi dodatak grafu s 200 klubova i 26.366 novih veza, uz očuvanje izvornog grafa. | Razriješiti preostale istoimene čvorove. Pri novoj objavi regenerirati i provjeriti dodatak. |
| 4. Stvarna rijetkost | Migracija 018 prikazuje udio istog odgovora među drugim završenim točnim odgovorima za to dnevno polje. Prag je 20 drugih odgovora. | Pokrenuti pilot na stvarnim partijama i mjeriti koliko polja prelazi prag. Trening ne šalje odgovore. |
| 5. Navijački ratovi | Stalni parovi Dinamo – Hajduk i Rijeka – Osijek uz izbor protivnika, poziv i postojeći tjedni zbroj najboljih 11. | Provjeriti promjenu tjedna te dogovoriti sezonski poredak. |
| 6. Održavanje | Provjera presjeka, pretraživosti, susreta, migracije ključeva i ponovne izgradnje. Uvoz odbija uklonjene i promijenjene identitete do pregleda. | Uvesti odobrenje novih snimki te automatsku obradu prigovora. Ponedjeljkom se provjeravaju i godišta te pozicije u javnim profilima. Izvještaj ne mijenja podatke. |

### Izvori i rad s podacima

- Početnih 53.016 igrača zadržava QID, ime, godište, poziciju i Transfermarkt ID iz revizije `d90188a`. Tada su ime, puni datum i ID uspoređeni s drugim skupom. Još 105.073 igrača iz [Reep v0](https://github.com/withqwerty/reep) ima jednoznačnu vezu QID-a s Transfermarkt ID-jem i barem još jedan identifikator iz registra. Više identifikatora iz istog registra nije neovisna potvrda. Izostavljeni su 1. siječnja kao mogući zamjenski datum, proturječni datumi iz dostupnih profila, nejasni ID-jevi i kolizije s ranijim presjekom.
- Novi klupski parovi dolaze iz [dcaribou](https://github.com/dcaribou/transfermarkt-datasets) uz pozitivne minute. Reep i dcaribou objavljuju registre pod CC0. Od ranijih 5.005 veza ostaje 1.419 temeljenih samo na starijem [salimt](https://github.com/salimt/football-datasets) presjeku. One se ne prenose u novi dodatak Jedanaest. Popis ne pokriva sve sezone ni sve nastupe.
- Pokrenuti `bash alati/provjeri.sh` iz čistog repozitorija. Za obnovu izdvojiti oba početna JSON-a iz revizije `d90188a`. Pokrenuti `python3 alati/prosiri.py stari-svijet.json people.csv player_profiles.csv players.csv.gz novi.json`, zatim `python3 alati/klubovi_svijet.py novi.json stari-klubovi.json karijere.sqlite klubovi-novi.json`. Baza karijera je lokalna agregacija nastupa po osobi, klubu, sezoni i natjecanju. Pregledati razlike prije zamjene. Ne spremati privatne baze u repozitorij.
- Na produkcijskom Neonu potvrđene su migracije 018 i 019, 315 sezonskih igrača i 4.166 dostupnih sličica. Proširenje treninga koristi samo javni presjek i ne utječe na natjecateljske rezultate.

## Polazište prije izdanja

| Dio | Polazište u repozitoriju | Što zadržati |
|---|---|---|
| Podaci | [players.json](alati/players.json), [parovi.py](alati/parovi.py), [seed.py](alati/seed.py) | 6.184 zapisa, 4.131 dostupna sličica, 894 para kluba i uvjeta prema generatoru, 120 dnevnih mreža. Brojevi ovise o presjeku. |
| Sezona | [uvoz s Wikipedije](alati/izvori/sezona_wiki.py) | 315 igrača, bez podataka sa Sportneta. Jedna sličica može vrijediti za dva kluba. Lokalni album koristi ime, godinu i klub. |
| Igra | [predložak](alati/src.html), [izgradnja](alati/build.py) | Serija, dnevna mreža, lov, dvoboj, sezona, album, medalje, statistika, dijeljenje i lokalna igra. HTML se generira iz predloška. |
| Poslužitelj | [zajednički API](server/jezgra.mjs), [migracije](db/migrations), [poslužiteljski testovi](db/tests) | Anonimna igra, prijava, lige, prijave pogrešaka, nagrade, Plus, arhiva i pravo brisanja. Lokalni, Neon i Netlify ulaz koriste istu jezgru. |
| Dosadašnja usporedba | [dnevna statistika](db/migrations/010_statistika.sql), [navijači](db/migrations/017_navijaci.sql) | Odgovori u picks, završetak u games, osobni rekordi u sez_naj. Rezultat kluba je zbroj najboljih 11 prihvatljivih osobnih rezultata tjedna. |

Broj jezičnih izdanja Wikipedije određuje razred povijesne sličice. U sezoni razred određuju nastupi. Učestalost konkretnog odgovora na određenom polju treća je, odvojena mjera. Promjena razreda utjecala bi na dvoboje i napredak, pa je izvan prvog izdanja.

## 1. Pouzdana baza i osporavanje • P0, započeto

**Prvo izdanje.** Uvesti provjeru opće rubrike igrača, dodati izostavljenoga Filipa Kutlešu i prekinuti nejasan uvoz prije pisanja. Usporediti izvor, sezonsku datoteku, oba HTML-a i SQL. Sačuvati 42 prijenosa ključeva ranijih sličica.

- [ ] Za svaki klub pri osvježavanju ispisati dodane, uklonjene i proturječne retke. Provjeriti promjene prema datumu kola i poznatim posudbama. Prazan popis ili nepoznata pozicija uz nastup zaustavlja izdanje.
- [ ] Uvesti trajni ID osobe, moguća druga imena i vezu s dosadašnjim ključem. Odvojiti registraciju, seniorski nastup, juniore, drugu momčad i posudbu. Za tvrdnju čuvati natjecanje, sezonu, klub, poveznicu, datum provjere i stupanj potvrde.
- [ ] Razriješiti 12 veza s nula nastupa. Odvojiti uvjete „bio član” i „igrao za”. Provjeriti tri razlike u minutama iz tablice klubova. Provjeriti dopuštenja izvora prije automatiziranog prikupljanja, posebno nesklad popisa izvora u README-u i sezonskog uvoza.
- [ ] Nad reports i missing_players dodati „Ospori odluku”, dokaz, status, zaštitu od ponavljanja i jednokratnu nadoknadu nakon odobrenja. Bez automatskog prihvaćanja po broju glasova.
- [ ] Širiti prvo nedovoljno pokrivene sezone Dinama i Osijeka, zatim manje klubove, niže lige i dijasporu. Zasebno mjeriti pokrivenost hrvatskih klubova i Svjetske mreže.

**Uvjet prolaza.** Prvi presjek ima 301 jedinstvenu sličicu, nula nepoznatih godina i oznaka, Tarabu i Skoku u dva kluba bez dvostrukog brojanja. Sljedeći presjek mora imati objašnjenje svake razlike. Testirati imenjake, ponovni uvoz i povratak starog albuma.

## 2. Stvarna rijetkost • P0, započeto

**Prvo izdanje.** Proširiti dan_stat. Za isti dan i polje prebrojiti druge završene partije s točnim odgovorom. Udio je 100 puta broj istih odgovora podijeljen brojem drugih točnih. Isključiti vlastiti zapis i nedovršene igre. Primjer s četiri ista od 21 drugog odgovora daje 19,05 %. Kod 19 drugih prikazati napredak do praga 20. Kod nula istih jasno napisati da je igrač jedini u promatranom uzorku.

- [ ] Prikazati sažetak i detalje tek nakon kraja. Provjeriti predaju, prazna polja, povratak sutra i stariji klijent. Odgovore suparnika ne slati usred igre.
- [ ] U pozivu prijatelju prikazati najrjeđi postotak i veličinu uzorka, bez otkrivanja imena ili rješenja. Razdvojiti privremeni rezultat i zaključani dnevni rezultat po zagrebačkom vremenu.
- [ ] Pilotirati povijesnu usporedbu samo za identičan par uvjeta i istu verziju pravila. Označiti razdoblje. Ne miješati učestalost neuspjelih pokušaja s učestalošću točnih odgovora.
- [ ] Tek nakon pregleda raspodjele, ponovljenih računa i udjela dostupnih polja testirati odvojenu ljestvicu rijetkosti bez izmjene postojećih bodova.

**Uvjet prolaza.** SQL testovi za 0, 19, 20 i 21, provjera ovlasti, identičnog igrača na drugom polju i skrivenih podataka. Pratiti udio polja s dovoljnim uzorkom, vrijeme odziva i ponovno otvaranje rezultata.

## 3. Mobilno iskustvo i album • P1

- [ ] Na početnom ekranu istaknuti nastavak, dnevnu mrežu i tjedni derbi. Ostale načine grupirati po samostalnoj igri i igri s ekipom. Prvi pogodak omogućiti bez prijave.
- [ ] Na 320, 390, 768 i 1280 px provjeriti vidljivost mreže uz tipkovnicu, duga prezimena, č/ć, đ/dj, pretraživanje bez dijakritike i rad tipkom Enter. Sačuvati fokus nakon pogreške.
- [ ] U albumu dodati pregled što nedostaje po klubu i izravan ulaz u postojeći Lov. Smanjiti animacije prema postavkama korisnika i ograničiti video na sporoj vezi.

**Uvjet prolaza.** Nema vodoravnog pomaka ni gubitka odgovora pri rotaciji. Usporediti vrijeme do prvog pogotka i postotak dovršetka prve mreže s polaznom verzijom na jednakim zadacima.

## 4. Navijački ratovi • P0, započeto

**Prvo izdanje.** Nad sez_naj i postojećim odgovorom utrka prikazati tjedni derbi, protivnika po izboru, rezultat, udio bodova, vodstvo i poveznicu s oba kluba. Udio bodova ne označavati kao udio navijača. Bez bodova prikazati 0 prema 0. Poziv ne smije promijeniti klub primatelja. Lokalna igra ne donosi bodove.

- [ ] Prvi parovi za pilot su Dinamo i Hajduk te Rijeka i Osijek. Omogućiti izbor svakog podržanog kluba. Prikazati koliko nedostaje do jedanaest igrača i kada vrijedi novi osobni rekord.
- [ ] Za službena kola spremiti par, tjedan, pravila, zaključani rezultat i pobjednika. Granica je ponedjeljak u 00.00 Europe/Zagreb. Testirati promjenu sata, promjenu kluba, izjednačenje, naknadnu provjeru i brisanje računa.
- [ ] Usporediti sadašnji zbroj najboljih 11 s odvojenim kupom za manje zajednice. Prije promjene bodovanja simulirati ekipe od 3, 11 i 100 igrača. Spriječiti dvostruki doprinos iste osobe.
- [ ] Poziv dijeliti samo na korisnikov dodir, sa slikom bez rješenja. Pratiti otvaranje poziva, prvu odigranu seriju, broj klubova s 11 igrača i povratak sljedeći tjedan.

**Uvjet prolaza.** Derbi i ljestvica moraju za isti tjedan pokazivati identične bodove. Provjeriti gosta, profil drugog kluba, nepoznati parametar, 0 prema 0, izjednačenje, skriven rezultat i prekid veze.

## 5. Novi nogometni izazovi • P1, ovisi o 1

- [ ] Transferni put prvo gradi iz kronološki potvrđenih stanica. Sezonski popis klubova bez redoslijeda nije dovoljan. Omogućiti povratak u isti klub i razlikovati posudbu.
- [ ] „Tko sam ja?” otkriva tragove od težeg prema lakšem. Svaki novi trag mora suziti skup. „Jedanaestorica” koristi potvrđeni početni sastav, bez zamjena.
- [ ] Nakon pilota dodati Zaboravljene asove i nogometni kaladont. Za svaki spoj prikazati provjerljivu vezu nakon poteza. Sama zajednička država nije dovoljan odgovor.

**Uvjet prolaza.** Pripremiti po 30 provjerenih zadataka za prva tri načina. Automatski riješiti svaki, dopustiti sve dokazive odgovore i ručno pregledati višeznačne tragove.

## 6. Privatne sobe i eliminacije • P1, ovisi o 2 i 5

- [ ] Nadograditi postojeće dvoboje i lige kodom sobe, gostima, domaćinom i nastavkom nakon prekida. Poslužitelj vodi vrijeme, redoslijed i konačan rezultat.
- [ ] „Pokopi protivnika” zaključava oba odgovora prije usporedbe. Kod malog uzorka nema proizvoljnog pobjednika. Dodati revanš, zatim Preživljavanje i timski Nogometni zid.
- [ ] Uvesti jednokratno evidentiranje poteza, kratku toleranciju prekida i moderiranje nadimaka. Testirati ponovni ulaz i odlazak domaćina.

**Uvjet prolaza.** Simulirati 2, 10, 25 i 50 igrača uz kašnjenje i ponovljene zahtjeve. Svaki uređaj mora prikazati isti ishod bez otkrivanja ranijih odgovora.

## 7. Povijesne kolekcije i razmjena • P2, ovisi o 1 i 3

- [ ] Objaviti provjerene sastave 1998., 2018. i 2022. kao kolekcije povezane s postojećim igračima. Koristiti vlastite ilustracije i provjeriti prava na vizuale.
- [ ] Uvesti evidenciju duplikata prije razmjene. Obje strane potvrđuju točno određenu ponudu. Zaključati zapise unutar jedne transakcije, podržati istek i otkaz.
- [ ] Odvojiti kozmetiku, osvojene sličice i zamjene od utrke. Zadržati sadašnja pravila nagrada.

**Uvjet prolaza.** Ponovljena potvrda i dvije istodobne zamjene istog duplikata ne stvaraju dodatnu sličicu. Ukupni broj primjeraka prije i poslije razmjene jednak je.

## 8. Pub kviz • P2, ovisi o 5 i 6

- [ ] Poseban prikaz za projektor i voditelja, QR ulazak bez računa, ekipe i probno pitanje za provjeru veze. Pripremiti lokalni paket za grad ili klub.
- [ ] Voditelj otvara i zaključava rundu. Rješenja tek nakon isteka. Ručne ispravke moraju imati razlog i vidljiv trag.
- [ ] Provesti probu s najmanje pet ekipa i simulaciju 50 uređaja. Provjeriti čitljivost iz zadnjeg reda, prekid interneta i povratak voditelja.

**Uvjet prolaza.** Završiti tri runde bez ručnog zbrajanja. Ponovno učitavanje ne smije izgubiti bodove. Izvesti konačnu tablicu bez privatnih podataka.

## 9. Instalacija i obavijesti • P2, ovisi o 3 i 4

- [ ] Dodati instalaciju web-aplikacije, ikone, verzioniranu predmemoriju i jasan izvanmrežni prikaz. Ne spremati privatne API odgovore u zajedničku predmemoriju.
- [ ] Zaseban dobrovoljni odabir za dnevnu mrežu, kraj derbija i pozive prijatelja. Uvesti tihe sate, ograničenje učestalosti, odjavu i uklanjanje starih pretplata.
- [ ] Provjeriti potrebu za izvornim aplikacijama tek nakon mjerenja instalacija i zadržavanja.

**Uvjet prolaza.** Nadogradnja na iOS-u i Androidu čuva album, ne miješa dvije verzije baze i poštuje odbijeno dopuštenje. Bez dvostrukih obavijesti.

## 10. Partnerstva i održivost • P2, nakon pilota

- [ ] Pregledati postojeći Plus, arhivu, Stripe, raskid, brisanje i ograničenja besplatne igre. Prvo provjeriti testnu naplatu, ponovljenu obavijest o uplati, povrat i prestanak pretplate.
- [ ] Pilotirati sponzorirano kolo i licencu za pub kviz. Jasno označiti sponzora. Kupnja ne povećava rezultat, rijetkost ni broj bodova kluba.
- [ ] Prije stvarne naplate provjeriti podatke pružatelja, uvjete, izvore, komunikaciju s korisnicima i trošak po aktivnom igraču. Ne uključivati naplatu samim spajanjem koda.

**Uvjet prolaza.** Potvrđena testna pretplata, raskid i povrat, usporedba jednakih rezultata besplatnog i plaćenog profila te odluka na temelju prihoda i povratka igrača.

## Izdavanje i mjerenje

1. Koristiti razvojnu granu i praznu PostgreSQL bazu. Usporediti svježu instalaciju i nadogradnju s prethodnog izdanja. Pokrenuti testove baze, serije, dvoboja, navijača i rijetkosti. Provjeriti prava anonimnog i prijavljenog korisnika.
2. Generirati HTML i seed iz istog presjeka. Provjeriti oba klijenta, prekinutu mrežu, lokalni album i isti poziv na dva uređaja. Pregledati promjenu generiranih datoteka prije spajanja.
3. Prije primjene na poslužitelju provjeriti aktivne sezonske serije i stare ključeve u sez_runs. Na kopiji potvrditi očuvanje korisničkih rezultata. Uskladiti verzije baze i klijenta. Ako se rezultati razlikuju, zaustaviti izdanje i vratiti prethodnu provjerenu verziju. Ne vraćati cijelu produkcijsku bazu preko novih partija.
4. Prvi pilot traje dva tjedna. Pozvati četiri međusobno povezane skupine navijača. Ciljati najmanje 30 dovršenih dnevnih mreža po danu. Mjeriti koliko polja stvarno prelazi prag 20, a ne samo broj posjetitelja. Ne popunjavati uzorak simuliranim odgovorima.
5. Usporediti udio igrača koji završe prvu mrežu, broj prihvaćenih poziva po dijeljenju, povratak idući dan i sedmi dan te broj osnovanih prigovora na 1.000 pokušaja. Objavljivati samo skupne brojke. Ako je uzorak malen, produžiti pilot prije izmjena bodovanja.
