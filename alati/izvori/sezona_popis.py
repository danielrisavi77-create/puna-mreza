"""Sportnetova tablica igrača, odvojena od mrežnog dohvata."""
import html
import re

POZICIJE = {'Vratari': 0, 'Braniči': 1, 'Vezni igrači': 2, 'Napadači': 3}
# Slaven Belupo navodi Filipa Kutlešu kao obrambenog igrača.
# Dokaz i poveznice su u alati/provjera-2026-27/README.md.
PROVJERENE = {83018: 1}


def cist(x):
    return ' '.join(html.unescape(re.sub('<[^>]+>', ' ', x)).split())


def popis(stranica, klub):
    zapisi = {}
    for dio in re.split(r'<h2\b[^>]*>', stranica, flags=re.I)[1:]:
        naslov, _, tablica = dio.partition('</h2>')
        poz = POZICIJE.get(cist(naslov))
        for red in re.findall(r'<tr\b[^>]*>(.*?)</tr>', tablica, re.S | re.I):
            igrac = re.search(r'igracID=(\d+)', red)
            if not igrac:
                continue
            broj = int(igrac[1])
            c = [cist(x) for x in re.findall(r'<td\b[^>]*>(.*?)</td>', red, re.S | re.I)]
            if len(c) < 8:
                raise ValueError(f'Klub {klub}, ID {broj}: nepotpun red')
            nast = int(c[3])
            mjesto = poz if poz is not None else PROVJERENE.get(broj)
            if mjesto is None:
                if not nast:
                    continue
                raise ValueError(f'Klub {klub}, ID {broj}, {c[2]}: provjeri poziciju ({cist(naslov)})')
            zuti, crveni = map(int, c[6].split('/'))
            zapis = dict(id=broj, ime=c[2], klub=klub, poz=mjesto, broj=int(c[0] or 0),
                         nast=nast, gol=int(c[4]), as_=int(c[5]), zuti=zuti, crveni=crveni,
                         min=int(c[7]))
            if broj in zapisi and zapisi[broj] != zapis:
                raise ValueError(f'Klub {klub}, ID {broj}: proturječni redci')
            zapisi[broj] = zapis
    if not zapisi:
        raise ValueError(f'Klub {klub}: nema podataka o igračima')
    return list(zapisi.values())
