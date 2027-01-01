# Pravne stranice: uvjeti, privatnost, povrat. Podaci o voditelju su u voditelj.json; dok nisu popunjeni, stranice nose oznaku nacrta i igra ne pokazuje poveznice.
import json,os,re,html
D=os.path.dirname(os.path.abspath(__file__));V=json.load(open(D+'/voditelj.json'));GOTOVO=all(V[k] for k in('ime','adresa','email'));DATUM=V['datum']
SLOVA='<style>'+''.join(f"@font-face{{font-family:'{n}';font-weight:{w};font-display:swap;src:url(__M__{f}{x}.woff2) format('woff2');unicode-range:{r}}}" for n,f,w in(('Sofia Sans','ss','1 1000'),('Sofia Sans Extra Condensed','sc','1 1000'),('Saira Stencil One','st','400')) for x,r in(('','U+0000-00FF,U+0131,U+0152-0153,U+02BB-02BC,U+02C6,U+02DA,U+02DC,U+2000-206F,U+20AC,U+2122,U+2191,U+2193,U+2212,U+2215,U+FEFF,U+FFFD'),('-x','U+0100-02BA,U+02BD-02C5,U+02C7-02CC,U+02CE-02D7,U+02DD-02FF,U+1E00-1E9F,U+1EF2-1EFF,U+20A0-20AB,U+20AD-20C0,U+2C60-2C7F,U+A720-A7FF')))+'</style>'
def t(k,n): return html.escape(V[k]) if V[k] else f'<mark>[{n}]</mark>'
IME,ADR,MAIL,OIB=t('ime','ime i prezime ili naziv obrta'),t('adresa','adresa'),(f'<a href="mailto:{html.escape(V["email"])}">{html.escape(V["email"])}</a>' if V['email'] else '<mark>[e-mail za upite]</mark>'),t('oib','OIB, tek uz naplatu')
VOD=f'<p>{IME}, {ADR}. OIB: {OIB}. E-mail: {MAIL}.</p>'
S={'uvjeti':('Uvjeti korištenja',f'''
<p>Igranjem Pune mreže prihvaćaš ova pravila. Pisana su tako da ih se može pročitati u dvije minute.</p>
<h2>Tko vodi igru</h2>{VOD}
<h2>Što je besplatno</h2><p>Igra je besplatna i ne traži račun. Neobavezna pretplata Plus opisana je na stranici <a href="povrat.html">Plus, raskid i povrat novca</a>.</p>
<h2>Klubovi i igrači</h2><p>Puna mreža je neovisna igra. Nije povezana ni s jednim klubom, savezom ni igračem i nitko je od njih nije odobrio. Imena klubova i igrača koristimo samo kao činjenice o tome tko je gdje igrao. Dresovi u igri su naši crteži u bojama klubova, bez grbova i zaštitnih znakova. Dresovi na sličicama ne prikazuju stvarni izgled igrača.</p>
<h2>Točnost podataka</h2><p>Podaci dolaze iz javnih izvora (Wikidata, Wikipedija, RSSSF, historical-lineups.com) i nisu uvijek potpuni. Ako misliš da je tvoj odgovor bio točan, prijavi ga gumbom u igri. Ispravci vrijede za iduće igre, a već odigrane serije ne mijenjamo.</p>
<h2>Poštena igra</h2><p>Nije dopušteno igrati skriptama i botovima, koristiti više albuma radi boljeg mjesta u utrci, ometati rad igre ni zaobilaziti njezine zaštite. Takve rezultate možemo sakriti s ljestvice ili izbrisati. Ako misliš da smo pogriješili, piši nam i rezultat će pregledati čovjek.</p>
<h2>Nadimci i lige</h2><p>Nadimak i naziv lige vide drugi. Bez uvreda, govora mržnje, tuđih imena i osobnih podataka. Takve nazive uklanjamo.</p>
<h2>Utrka</h2><p>Utrka za puni album trenutačno nema novčane ni robne nagrade. Medalje i paketići postoje samo u igri i nemaju novčanu vrijednost. Bude li nagradne igre, imat će vlastita pravila objavljena prije početka.</p>
<h2>Dob</h2><p>Mlađi od 16 godina neka igraju uz dopuštenje roditelja ili skrbnika. Plus mogu kupiti samo punoljetne osobe.</p>
<h2>Rad igre</h2><p>Trudimo se da igra radi, ali kvarovi i prekidi su mogući. Album bez prijave vezan je uz tvoj uređaj: ako obrišeš podatke preglednika, ne možemo ga vratiti. Ništa u ovim pravilima ne umanjuje prava koja kao potrošač imaš po zakonu.</p>
<h2>Prigovori</h2><p>Prigovor pošalji na {MAIL} ili na adresu voditelja igre. Primitak potvrđujemo odmah, a pisani odgovor šaljemo najkasnije u roku od 15 dana.</p>
<h2>Promjene i pravo</h2><p>O većim promjenama pravila obavijestit ćemo te u igri prije nego što počnu vrijediti. Primjenjuje se hrvatsko pravo. Ako živiš u drugoj državi EU-a, zadržavaš zaštitu koju ti daju tamošnji propisi za potrošače.</p>'''),
'privatnost':('Privatnost',f'''
<p>Ukratko: igraš bez imena i e-maila, nema oglasa ni kolačića za praćenje, a sve svoje podatke možeš sam obrisati.</p>
<h2>Tko odgovara za podatke</h2>{VOD}
<h2>Što spremamo i zašto</h2>
<table><tr><th>Podatak</th><th>Zašto</th><th>Koliko dugo</th></tr>
<tr><td>Nasumična oznaka albuma, sličice, odgovori, rezultati i nagrade</td><td>Da igra radi i pamti tvoj napredak</td><td>Dok ih ne obrišeš. Tijek pojedine serije 30 dana.</td></tr>
<tr><td>Nadimak, klub i lige, ako ih upišeš</td><td>Za ljestvicu i lige. Nadimak i broj sličica vide svi.</td><td>Dok ih ne obrišeš</td></tr>
<tr><td>Ime u dvoboju</td><td>Da ga vidi protivnik</td><td>Oko 3 dana</td></tr>
<tr><td>Šifrirani sažetak IP adrese</td><td>Zaštita od varanja i masovnog otvaranja albuma</td><td>30 dana</td></tr>
<tr><td>Brojanje posjeta: dnevna oznaka izračunata iz IP adrese i preglednika te stranica s koje dolaziš</td><td>Da znamo koliko ljudi igra. Oznaka se svaki dan mijenja, pa te ne prati kroz dane.</td><td>90 dana</td></tr>
<tr><td>Googleova oznaka računa, samo ako se prijaviš</td><td>Da te album čeka na novom uređaju. Ime i e-mail ne spremamo.</td><td>Dok ne obrišeš podatke</td></tr>
<tr><td>Status pretplate i Stripeova oznaka kupca, samo uz Plus</td><td>Da Plus radi. Podatke o kartici ima samo Stripe.</td><td>Dok traje pretplata, a računi koliko traže porezni propisi</td></tr>
<tr><td>Ime, e-mail i vrijeme izjave, samo ako raskineš ugovor</td><td>Da ti pošaljemo potvrdu i vratimo novac</td><td>Koliko traže porezni propisi, i nakon brisanja albuma</td></tr></table>
<h2>Na temelju čega</h2><p>Album, rezultate, prijavu i Plus obrađujemo da bismo ti pružili igru koju si zatražio (ugovor). Zaštitu od varanja i brojanje posjeta temeljimo na legitimnom interesu da igra bude poštena i da znamo koliko se koristi. Račune čuvamo jer to traži zakon.</p>
<h2>Kolačići i pohrana na uređaju</h2><p>Ne koristimo kolačiće za praćenje ni oglase. U pregledniku čuvamo samo ključ tvojeg albuma i napredak, bez čega igra ne bi radila. Ako otvoriš prijavu Googleom, Google može postaviti svoje kolačiće. Slova i slike učitavamo sa svoje stranice.</p>
<h2>Kome podaci idu</h2><p>Stranicu poslužuje Vercel, a baza je kod Neona, u podatkovnom centru u Frankfurtu. Google sudjeluje samo u prijavi, a Stripe samo u plaćanju. Potvrdu raskida šalje Resend. To su američke tvrtke, pa dio obrade može biti izvan EU-a, uz zaštitu predviđenu Općom uredbom o zaštiti podataka. Podatke nikome ne prodajemo.</p>
<h2>Tvoja prava</h2><p>Sve brišeš sam: Ljestvica, Privatnost, Obriši moje podatke. Možeš tražiti i uvid, ispravak, prijenos ili ograničenje obrade te uložiti prigovor. Piši na {MAIL}, odgovaramo najkasnije u roku od mjesec dana. Budući da ne znamo tko si, možemo te zamoliti za podatak iz igre kojim ćemo pronaći tvoj album. Pritužbu možeš podnijeti Agenciji za zaštitu osobnih podataka, <a href="https://azop.hr">azop.hr</a>.</p>
<h2>Ako si igrač iz igre</h2><p>O nogometašima koristimo samo javno objavljene podatke: ime, godinu i mjesto rođenja, klubove i nastupe za reprezentaciju. Izvori su Wikidata, Wikipedija, RSSSF i historical-lineups.com, a obrada se temelji na legitimnom interesu za igru znanja o povijesti nogometa. Želiš li ispravak ili ne želiš biti u igri, piši na {MAIL}.</p>
<h2>Djeca</h2><p>Igra ne traži dob ni osobne podatke. Mlađi od 16 godina neka se Googleom prijavljuju samo uz dopuštenje roditelja ili skrbnika.</p>'''),
'povrat':('Plus, raskid i povrat novca',f'''
<p>Plus još nije u prodaji. Ova pravila vrijedit će od dana kad ga uključimo.</p>
<h2>Što kupuješ</h2><p>Plus stoji 2,99 € na mjesec, s uključenim porezom. Donosi neograničen broj serija i sve stare dnevne mreže. Ne daje prednost u utrci: svima se računa isti broj serija na dan. Prodavatelj je:</p>{VOD}
<h2>Obnavljanje i otkazivanje</h2><p>Pretplata se obnavlja svaki mjesec dok je ne otkažeš. Otkazuješ u igri: Plus, Upravljaj pretplatom. Nakon otkazivanja Plus radi do kraja plaćenog mjeseca i više ti ništa ne naplaćujemo.</p>
<h2>Raskid u prvih 14 dana</h2><p>U roku od 14 dana od kupnje možeš raskinuti ugovor bez navođenja razloga. Na ekranu Plus tada stoji gumb „Raskid ugovora”. Upišeš ime, kupnju i e-mail i dodirneš „Potvrditi raskid ugovora”. Plus se odmah gasi, a na e-mail ti stiže potvrda s datumom i vremenom. Isto vrijedi ako nam u tom roku pišeš na {MAIL}.</p>
<p>Vraćamo ti cijeli iznos, i kad si Plus već koristio, najkasnije 14 dana nakon tvoje izjave, na karticu kojom si platio.</p>
<h2>Kad nešto ne radi</h2><p>Ako Plus ne radi kako je opisano, javi nam se. Popravit ćemo ga u razumnom roku, a ako to ne uspijemo, imaš pravo na sniženje cijene ili raskid i povrat novca.</p>
<h2>Pogrešna naplata</h2><p>Naplaćeno je dvaput ili nakon otkazivanja? Piši na {MAIL} i vraćamo višak.</p>
<h2>Obrazac za raskid</h2><p>Ne moraš ga koristiti, ali smiješ: „Ja, (ime i prezime), raskidam ugovor o pretplati Plus sklopljen dana (datum). E-mail kojim sam platio: (e-mail). Datum: (datum).”</p>''')}
CSS='''<style>:root{color-scheme:light;--nat:"Sofia Sans Extra Condensed","Arial Narrow",sans-serif}*{box-sizing:border-box}body{margin:0;background:#f8f3e6;color:#1b2a2a;font:500 18px/1.55 "Sofia Sans",system-ui,sans-serif}header{background:#0a1424;color:#fff}header div,main,footer{max-width:680px;margin:auto;padding:18px}header a{color:#ffc414;font-weight:700;text-decoration:none;display:inline-block;padding:8px 0}h1{font:900 clamp(42px,12vw,64px)/.95 var(--nat);margin:14px 0 6px;text-wrap:balance}h2{font:900 28px/1.05 var(--nat);margin:32px 0 6px}p{margin:0 0 12px}main a{color:#1746a0}mark{background:#ffd84d;font-weight:700}.nacrt{background:#ffd84d;padding:12px 18px;font-weight:700;text-align:center}table{border-collapse:collapse;width:100%;font-size:16px;line-height:1.4}th,td{text-align:left;vertical-align:top;padding:10px 10px 10px 0;border-bottom:1px solid #1b2a2a33}@media(max-width:560px){tr{display:block;padding:12px 0;border-bottom:1px solid #1b2a2a33}th{display:none}td{display:block;border:0;padding:0}td:first-child{font-weight:800}td:last-child{color:#4b5a5a}}footer{border-top:1px solid #1b2a2a33;display:flex;flex-wrap:wrap;gap:6px 20px}footer a{color:#1746a0;font-weight:700;padding:8px 0}a:focus-visible{outline:3px solid #1746a0;outline-offset:2px}</style>'''
NAC='' if GOTOVO else '<div class="nacrt">Nacrt za pregled. Žuta polja još treba popuniti.</div>'
def stranice(out):
    for k,(n,b) in S.items():
        f=''.join(f'<a href="{q}.html">{S[q][0]}</a>' for q in S if q!=k)
        open(f'{out}/{k}.html','w').write(f'<!DOCTYPE html>\n<html lang="hr"><head><meta charset="utf-8"><title>{n}, Puna mreža</title><meta name="viewport" content="width=device-width,initial-scale=1">{"" if GOTOVO else "<meta name=robots content=noindex>"}{SLOVA.replace("__M__","m/")}{CSS}</head><body><header><div><a href="./">Puna mreža</a></div></header>{NAC}<main><h1>{n}</h1><p>Vrijedi od {DATUM}</p>{b}</main><footer>{f}</footer></body></html>')
def sve():   # sve tri u jednoj datoteci, za pregled
    b=''.join(f'<h1 id="{k}">{n}</h1>{x}' for k,(n,x) in S.items());b=re.sub(r'href="(\w+)\.html"',r'href="#\1"',b)
    return f'<!DOCTYPE html><html lang="hr"><head><meta charset="utf-8"><title>Pravne stranice, nacrt</title><meta name="viewport" content="width=device-width,initial-scale=1">{CSS}</head><body>{NAC}<main>{b}</main></body></html>'
