"""Izvoz klubova s dokazanim nastupima u svijet.json. Python klubovi_svijet.py PUTANJA_DB player_performances.csv"""
from pathlib import Path
import csv, json
import sqlite3
import sys
from collections import defaultdict, Counter

ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / 'docs'

# Prve momčadi prepoznatljivih europskih klubova, Transfermarkt ID.
CLUBS = {
 418:'Real Madrid',131:'Barcelona',27:'Bayern',985:'Manchester United',
 31:'Liverpool',11:'Arsenal',46:'Inter',5:'Milan',506:'Juventus',583:'PSG',
 281:'Manchester City',631:'Chelsea',16:'Dortmund',148:'Tottenham',
 610:'Ajax',294:'Benfica',336:'Sporting',12:'Roma',244:'Marseille',
 1041:'Lyon',720:'Porto',13:'Atlético Madrid',430:'Fiorentina',
 252:'Genoa',368:'Sevilla',15:'Leverkusen',
}
REQUIRED = {418,131,27,985,31,11,46,5,506,583,148,15,16,13,281}

def build(dbpath, profiles):
    world = json.loads((DOCS / 'svijet.json').read_text())
    positions = {f'wd:Q{q}': (q,p) for q,n,y,p,tm in world}
    con = sqlite3.connect(Path(dbpath).resolve().as_uri() + '?mode=ro', uri=True)
    members = defaultdict(dict)
    for pid, club, minutes in con.execute(
        'SELECT pid, club_id, SUM(known_minutes) FROM karijere '
        'WHERE known_minutes>0 GROUP BY pid,club_id'
    ):
        if pid not in positions or not club or not club.isdigit():
            continue
        cid = int(club)
        if cid not in CLUBS:
            continue
        q,p = positions[pid]
        members[cid][q] = (p, minutes)
    aliases={'PSG':'Paris Saint-Germain','Atlético Madrid':'Atlético de Madrid'}
    for cid in members:
        names={r[0] for r in con.execute("SELECT DISTINCT club_name FROM karijere WHERE club_id=?",(str(cid),))}
        if not any(aliases.get(CLUBS[cid],CLUBS[cid]) in (name or '') for name in names):
            raise ValueError((cid,CLUBS[cid],names))
    con.close()
    # Starije sezone često prethode početku prvog izvora. Bez zbrajanja minuta.
    tmids={str(t):(q,p) for q,n,y,p,t in world}
    with open(profiles,encoding='utf-8-sig',newline='') as f:
        for row in csv.DictReader(f):
            if row['player_id'] not in tmids or not row['team_id'].isdigit():continue
            cid=int(row['team_id'])
            if cid not in CLUBS:continue
            mins=float(row['minutes_played'] or 0)
            if mins>0 and float(row['nb_on_pitch'] or 0)>0:
                q,p=tmids[row['player_id']]
                members[cid][q]=(p,mins)

    valid = {cid: m for cid,m in members.items()
             if all(sum(p == pos for p,mins in m.values()) >= 5 for pos in range(4))}
    if not REQUIRED <= valid.keys():
        raise ValueError(f'Nedovoljno dokaza za {REQUIRED - valid.keys()}')
    ranked = sorted(valid, key=lambda cid: (-len(valid[cid]),cid))
    chosen = set(REQUIRED)
    for cid in ranked:
        if len(chosen) >= 24:
            break
        chosen.add(cid)
    if len(chosen) != 24:
        raise ValueError('Nema 24 prihvatljiva kluba')
    return [[cid, CLUBS[cid], sorted(valid[cid])] for cid in ranked if cid in chosen], valid

if __name__ == '__main__':
    data, valid = build(sys.argv[1],sys.argv[2])
    out = DOCS / 'klubovi-svijet.json'
    out.write_text(json.dumps(data, ensure_ascii=False, separators=(',',':')) + '\n')
    world = json.loads((DOCS / 'svijet.json').read_text())
    pos = {q:p for q,n,y,p,tm in world}
    for cid,name,qs in data:
        print(cid, name, len(qs), dict(sorted(Counter(pos[q] for q in qs).items())))
    print('Klubova',len(data),'veza',sum(len(r[2]) for r in data))
