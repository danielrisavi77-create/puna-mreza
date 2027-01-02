# Sezona 2026/27 • 20. prosinca 2026.

Album sada sadrži 301 igrača. Tablice dopune.csv i klubovi.csv dokumentiraju pregled prije tri dodatna ispravka. Strojno čitljivi izvori su u `test/dopune_2026_27.json`. [Izvorna revizija](https://github.com/danielrisavi77-create/puna-mreza/commit/0a3b6a6d002f4d105dd0dcc7dac902af1c23b6fb).

Iz korijena pokreni `python3 alati/izvori/sezona4.py`, zatim `python3 test/test_sezona_dopune.py`. Test se odnosi na ovaj presjek i pri promjeni kola treba osvježiti očekivane vrijednosti. Prije objave pripremi obje stranice i SQL prema uputama u korijenu. Ključevi lokalnih sličica sele se pri pokretanju igre.

## Što se mijenja u igri

Sedmorici igrača nedostajala su oba podatka pa 62 dopune obuhvaćaju 55 igrača. Od 22 nove oznake 13 je hrvatskih i 9 stranih. Od 40 igrača s dopunjenom godinom njih 22 ulazi u uvjet za godišta od 2005., a dvojica u uvjet za godišta do 1996. Ostalih 16 ne ulazi ni u jedan dobni uvjet.

[Generator](https://github.com/danielrisavi77-create/puna-mreza/blob/0a3b6a6d002f4d105dd0dcc7dac902af1c23b6fb/alati/izvori/sezona4.py) u stupcu 1 čuva godinu, a u stupcu 11 zastavicu 0 za hrvatskog igrača i 1 za stranca. Brojenje počinje nulom. Troslovna oznaka ostaje u dopuni. Sačuvani su izvorna imena, dijakritika i redoslijed. U CSV-u su zabilježene varijante imena.

Izvorni [uvoz](https://github.com/danielrisavi77-create/puna-mreza/blob/0a3b6a6d002f4d105dd0dcc7dac902af1c23b6fb/alati/izvori/sezona3.py) uzima jednu sportsku oznaku s popisa momčadi. Kod više državljanstava prednost ima potvrđena reprezentativna pripadnost. Time se ne popisuju sve putovnice i ne utvrđuje pravni status. Podatak o mjestu rođenja sam za sebe nije korišten kao dokaz.

- [HNS o Siguru](https://hns.team/vijesti/28196/sigur-odlucio-promijeniti-nogometno-drzavljanstvo/) potvrđuje izbor Kanade. [Paderborn](https://www.scp07.de/Teams/Profis/Mannschaft/Spieler/Vidovic.html) za Gabriela Vidovića navodi njemačko i hrvatsko državljanstvo. Primijenjena je hrvatska reprezentativna pripadnost. Za oba igrača vidi i ostale izvore u tablici.
- Za [Mutarija Momoha](https://semafor.hns.family/en/players/1233364/mutari-momoh/) odabrana je 2008., a za [Stjepana Kučiša](https://semafor.hns.family/igraci/233404/stjepan-kucis/) 2006. Profili Sportneta navode 2007. u oba slučaja. Prednost imaju HNS i podudarni drugi izvori.
- [NK Osijek](https://nk-osijek.hr/en/players/luka-posavec-425013/) potvrđuje da je branič Luka Posavec rođen 2009. Imenjak rođen 2001. nije igrač iz ovog zapisa.

## Klupska povijest i transferi

Uspoređeni su ime, broj dresa, nastupi, golovi, asistencije, kartoni i minute za svih 301 ulaznih redaka s deset klupskih popisa Sportneta. Svi se podudaraju. Provjera karijera obuhvaća klubove koji postoje u ovom sezonskom načinu. Njihov skup odgovara svim 174 vezama u polju 12. Polje 13 sadrži dodatne klubove s nastupom u istoj sezoni. Statistika uključuje i kupove i Europu kada ih Sportnet pripiše klubu. Ovo nije registar svih međunarodnih transfera.

- **Filip Taraba** je iz [Istre prešao u Rudeš](https://www.glasistre.hr/nogomet/2026/09/03/taraba-nakon-nesto-vise-od-godine-odlazi-iz-pulskog-prvoligasa-1083998). [Sportnet](https://sportnet.hr/nogomet/klubovi/rudes/?igracID=80315&sID=37) bilježi 1 nastup i 1 minutu za Istru te 12 nastupa i 496 minuta za Rudeš. Obje inačice čuvaju jednu sličicu, 13 nastupa, 497 minuta i jednu asistenciju. Za identitet je korišten [HNS](https://semafor.hns.family/igraci/1223164/filip-taraba/).
- **Noa Skoko** je za [Hajduk igrao protiv Žiline prije posudbe u Rudeš](https://hajduk.hr/vijest/noa-skoko-odlazi-na-posudbu-u-rudes/18417). Hajduk navodi 64 minute, [Sportnet](https://sportnet.hr/nogomet/klubovi/hajduk/?igracID=69594&sID=37) 63. Proširena inačica slijedi isti izvor statistike kao ostatak igre. Uz [Rudeševih 17 nastupa i 1.329 minuta](https://sportnet.hr/nogomet/klubovi/rudes/?igracID=69594&sID=37) dobiva 18 nastupa i 1.392 minute. Rudeš je primarni klub, Hajduk je dodan u polje 13. U osnovnoj inačici Hajduk je samo u povijesti.
- Kompaktna povijest zadržava svih 12 veza kod kojih Sportnet prikazuje samo nula nastupa. Sve su označene u tablici. Izvorni uvjet glasi „prije je bio u klubu”. Članstvo se iz tih redaka ne može tumačiti kao dokaz da je igrač odigrao utakmicu.
- [Karlo Sentić](https://semafor.hns.family/igraci/196594/karlo-sentic/) igrao je za Varaždin u drugom rangu. To je zabilježeno u pregledu. Opseg povijesti iz postojećeg generatora nije proširen na sve niže lige. Posudbe, juniori, druge momčadi i kasnije objave o transferima sami po sebi ne daju dodatni klub u polju 13.
- Tri profila pokazuju drukčiju minutažu od popisa momčadi. Duje Reić ima 69 prema 65 minuta, Marko Vešović 591 prema 557, Ljuban Crepulja 1.187 prema 1.185. Zadržane su vrijednosti popisa momčadi, kao u izvornom uvozu.
- **Filip Kutleša** je bio izostavljen iz prethodnog popisa od 300 igrača. Na [popisu Slaven Belupa](https://sportnet.hr/nogomet/klubovi/slavenbelupo/?p=igraci&sID=37) nalazi se pod općim naslovom „Igrači” koji izvorna skripta preskače. [Sportnetov profil](https://sportnet.hr/nogomet/klubovi/slavenbelupo/?igracID=83018&sID=37) daje dva nastupa, 20 minuta i crveni karton. [Klub](https://nk-slaven-belupo.hr/novosti/vito-papac-18-i-filip-kutlesa-17-mladi-hrvatski-reprezentativci-potpisali-nove-ugovore-sa-slaven-belupom) ga opisuje kao obrambenog igrača. Uključen je kao 301. igrač nakon provjere. Ovaj dodatak nije u izvornom CSV presjeku. Uvoz sada obrađuje i opću rubriku. Ako igrač s nastupom nema poznatu poziciju, uvoz se prekida prije upisa i prijavljuje klub, ID i ime za provjeru.

## Dvije dodatne godine u proširenoj inačici

| Igrač | U izvorniku | Ispravljeno | Potvrde |
|---|---:|---:|---|
| Dušan Vuković | 2022 | 2002 | [HNS](https://semafor.hns.family/igraci/1213845/dusan-vukovic/), [Lokomotiva](https://nklokomotiva.hr/team/dusan-vukovic/) |
| Domagoj Bukvić | 2002 | 2004 | [HNS](https://semafor.hns.family/igraci/236414/domagoj-bukvic/), [Osijek](https://nk-osijek.hr/igraci/domagoj-bukvic-236414/) |

