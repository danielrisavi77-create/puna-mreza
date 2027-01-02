"""Generate a QID-only world using the frozen CC0 Reep v0 register."""
import argparse, csv, gzip, json, re, unicodedata, collections, datetime
from pathlib import Path

def arguments():
    parser=argparse.ArgumentParser(description="Extend an existing world export with Reep QIDs.")
    parser.add_argument("stari", type=Path, help="Existing svijet.json export")
    parser.add_argument("people", type=Path, help="Reep v0 people.csv")
    parser.add_argument("salim", type=Path, help="Salim player_profiles.csv")
    parser.add_argument("tm", type=Path, help="Transfermarkt players.csv or .gz")
    parser.add_argument("izlaz", type=Path, help="Destination JSON file")
    return parser.parse_args()

args=arguments()

def csv_rows(path):
    opener=gzip.open if path.suffix==".gz" else open
    with opener(path, "rt", encoding="utf-8-sig", newline="") as handle:
        yield from csv.DictReader(handle)
def norm(s):
    s=s.lower().translate(str.maketrans({'đ':'d','ø':'o','ł':'l','ß':'ss'}))
    return ''.join(c for c in unicodedata.normalize('NFKD',s) if c.isalnum())
def validname(s):
    return len(s.split())>=2 and all(any(c.isalpha() for c in w) for w in s.split()) and not any(c.isdigit() for c in s)
def date(s):
    try:
        d=datetime.date.fromisoformat(s)
        return d if len(s)==10 and 1900<=d.year<=2012 else None
    except (ValueError,TypeError): return None
posmap={'goalkeeper':0,'defender':1,'midfielder':2,'forward':3}
for category, labels in {
    0: ['goaltender'],
    1: ['full-back','centre-back','right-back','left back','fullback','sweeper','libero'],
    2: ['defensive midfielder','central midfielder','attacking midfielder','wide midfielder','left midfielder','right midfielder','wing half'],
    3: ['centre-forward','inside forward','winger','left winger','right winger','second striker']
}.items():
    for label in labels: posmap[label]=category
stats=collections.Counter()
rows=[]
qmap=collections.defaultdict(set); tmap=collections.defaultdict(set)
with args.people.open(encoding='utf-8-sig', newline='') as f:
    reader=csv.DictReader(f)
    fields=[k for k in reader.fieldnames if k.startswith('key_') and k not in ('key_wikidata','key_transfermarkt','key_transfermarkt_manager')]
    for x in reader:
        if x['type']!='player': continue
        q=x['key_wikidata']; tm=x['key_transfermarkt']
        if re.fullmatch(r'Q[1-9][0-9]*',q) and re.fullmatch(r'[1-9][0-9]*',tm):
            qmap[q].add(tm); tmap[tm].add(q)
        rows.append(x)
dates=collections.defaultdict(set)
for path in (args.salim, args.tm):
    for row in csv_rows(path):
        d=(row.get("date_of_birth") or "")[:10]
        if date(d): dates[row["player_id"]].add(d)
eligible=[]
for x in rows:
    q=x['key_wikidata']; tm=x['key_transfermarkt']; n=x['name'].strip(); d=x['date_of_birth']; p=x['position']
    if not re.fullmatch(r'Q[1-9][0-9]*',q) or not re.fullmatch(r'[1-9][0-9]*',tm): continue
    if len(qmap[q])!=1 or len(tmap[tm])!=1: stats['id_conflict']+=1; continue
    dt=date(d)
    if not dt or (dt.month,dt.day)==(1,1): continue
    if any(v!=d for v in dates[tm]): stats['date_conflict']+=1; continue
    if not validname(n) or p not in posmap: continue
    extra={k:x[k] for k in fields if x[k].strip()}
    if not extra: continue
    eligible.append((q,tm,n,d,posmap[p],extra,x['reep_id']))
names=collections.defaultdict(set)
for q,tm,n,d,p,e,r in eligible: names[(norm(n),d)].add(q)
old=json.loads(args.stari.read_text(encoding='utf-8'))
players=old.copy()
legacy_ids={r[0] for r in old}; legacy_tm={r[4] for r in old}
legacy_names={(norm(r[1]),r[2]) for r in old}
seen=set()
for q,tm,n,d,p,e,r in eligible:
    if len(names[(norm(n),d)])>1: stats['name_date_conflict']+=1; continue
    if q in seen: stats['duplicate']+=1; continue
    seen.add(q); ident=int(q[1:])
    if int(tm) in legacy_tm or ident in legacy_ids or (norm(n),int(d[:4])) in legacy_names:
        stats['legacy_overlap']+=1; continue
    players.append([ident,n,int(d[:4]),p,int(tm)])
players.sort()
if len({r[0] for r in players})!=len(players) or len({r[4] for r in players})!=len(players):
    raise ValueError('Ponovljeni QID ili Transfermarkt ID')
if args.izlaz.resolve()==args.stari.resolve():
    raise ValueError('Pregledaj novi presjek u drugoj datoteci prije zamjene')
args.izlaz.write_text(json.dumps(players, ensure_ascii=False, separators=(",",":"))+"\n", encoding="utf-8")
stats["legacy"]=len(old)
stats["new"]=len(players)-len(old)
stats["total"]=len(players)
print(json.dumps(dict(stats), ensure_ascii=False))
