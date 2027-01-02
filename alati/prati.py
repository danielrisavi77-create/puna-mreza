"""Tjedna provjera izvora bez prepisivanja podataka i korisničkih rezultata."""
import csv, gzip, io, json, sys, urllib.request
from pathlib import Path
from collections import Counter
ROOT=Path(__file__).resolve().parents[1]
URL='https://pub-e682421888d945d684bcae8890b0ec20.r2.dev/data/players.csv.gz'
def compare(stream):
    players={str(t):(q,y,p) for q,n,y,p,t in json.loads((ROOT/'docs/svijet.json').read_text()) if t is not None}
    counts=Counter()
    changes=[]
    for r in csv.DictReader(stream):
        t=r['player_id']
        counts['Pregledano']+=1
        if t not in players:
            counts['Izvan našeg registra']+=1
            continue
        q,y,p=players[t]
        reasons=[]
        if r['date_of_birth'] and str(y)!=r['date_of_birth'][:4]:reasons.append('godište')
        if r['position'] not in ('','Missing',['Goalkeeper','Defender','Midfield','Attack'][p]):reasons.append('pozicija')
        if reasons:
            changes.append((q,', '.join(reasons)))
        counts['Poklapanja po ID-u']+=1
    if not counts['Poklapanja po ID-u']:raise ValueError('Nema poznatih ID-ova u presjeku')
    print('## Provjera profila')
    for title,n in counts.items():print('-',title,n)
    print('- Za pregled',len(changes))
    for q,r in sorted(changes)[:100]:print(f'- [Q{q}](https://www.wikidata.org/wiki/Q{q}) · {r}')
    if len(changes)>100:print('Prikazano je prvih 100 razlika.')
if __name__=='__main__':
    with (open(sys.argv[1],'rb') if len(sys.argv)>1 else urllib.request.urlopen(URL,timeout=60)) as raw:
        with io.TextIOWrapper(gzip.GzipFile(fileobj=raw),encoding='utf-8-sig',newline='') as csvfile:
            compare(csvfile)
