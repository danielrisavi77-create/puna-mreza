"""Privatni registar čitamo samo lokalno. Izvozimo isključivo javne činjenice."""
from pathlib import Path
import sqlite3, json, argparse, collections, hashlib
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'docs/svijet.json'
POSITIONS=['Goalkeeper','Defender','Midfield','Attack']
def build(path):
    con=sqlite3.connect(path.resolve().as_uri()+'?mode=ro',uri=True)
    records={}
    for pid,name,year,qid,tm,pos in con.execute("""
        SELECT pid,name,born,qid,tm,position FROM verified_players JOIN profiles USING(pid)
        WHERE EXISTS(SELECT 1 FROM evidence e WHERE e.pid=verified_players.pid AND e.dob=verified_players.dob)
        ORDER BY pid"""):
        pos=pos.split(' - ')[0]
        if pos in POSITIONS:
            records.setdefault((int(qid[1:]),name,year,int(tm)),set()).add(POSITIONS.index(pos))
    con.close()
    return [[q,n,y,next(iter(p)),t] for (q,n,y,t),p in sorted(records.items()) if len(p)==1]
def audit(data):
    if len(data)<250000:raise ValueError('Manje od 250.000 igrivih identiteta')
    for idx in (0,4):
        values=[r[idx] for r in data if r[idx] is not None]
        if len(set(values))!=len(values):raise ValueError('Dvostruki identifikator')
    for q,n,y,p,t in data:
        if not (q>0 and (t is None or t>0) and n.strip() and 1900<=y<=2012 and p in range(4)):raise ValueError((q,n,y,p,t))
if __name__=='__main__':
    a=argparse.ArgumentParser()
    a.add_argument('--db',type=Path)
    a.add_argument('--write',action='store_true')
    x=a.parse_args()
    data=build(x.db) if x.db else json.loads(OUT.read_text())
    audit(data)
    if OUT.exists() and x.db:
        old={r[0]:r for r in json.loads(OUT.read_text())}
        new={r[0]:r for r in data}
        changes=[q for q in old.keys()&new.keys() if old[q]!=new[q]]
        removed=sorted(old.keys()-new.keys())
        print('Dodano',len(new.keys()-old.keys()),'uklonjeno',removed[:25],'promjene',changes[:25])
        if changes or removed:raise ValueError('Provjeri razlike prije zamjene izvora')
    if x.write and x.db:
        tmp=OUT.with_suffix('.tmp')
        tmp.write_text(json.dumps(data,ensure_ascii=False,separators=(',',':'))+'\n')
        tmp.replace(OUT)
    print(len(data),collections.Counter(r[3] for r in data),hashlib.sha256(OUT.read_bytes()).hexdigest())
