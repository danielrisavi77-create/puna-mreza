"""Proširenje registra klubova iz pozitivnih dcaribou minuta."""
import argparse
import csv
import json
import re
import sqlite3
import unicodedata
from collections import Counter, defaultdict
from pathlib import Path


def normalize(s):
    return ''.join(c for c in unicodedata.normalize('NFKD', s.lower()) if not unicodedata.combining(c))


RESERVE = re.compile(r'\b(?:ii|iii|iv|reserves?|reserve|youth|academy|b|u[ -]?(?:15|16|17|18|19|20|21|22|23|24|25)|primavera|jong)\b')
REGIONAL = re.compile(r'\b(?:dinamo zagreb|hajduk split|rijeka|osijek|istra 1961|slaven belupo|lokomotiva zagreb|varazdin|gorica|sibenik|cibalia|zadar|inter zapresic|sarajevo|zeljeznicar|zrinjski|borac banja luka|partizan belgrade|crvena zvezda|maribor|olimpija ljubljana)\b')


def build(world_path, old_path, db_path, output):
    world = json.loads(world_path.read_text(encoding='utf-8'))
    old = json.loads(old_path.read_text(encoding='utf-8'))
    positions = {f'wd:Q{q}': (q, p) for q, n, y, p, tm in world}
    if len(positions) != len(world) or len({r[0] for r in old}) != len(old):
        raise ValueError('Ponovljeni identifikatori')
    members, names, proof = defaultdict(dict), {}, {}
    db = sqlite3.connect(db_path.resolve().as_uri() + '?mode=ro', uri=True)
    for pid, cid, name, season, comp, minutes, source in db.execute(
        "SELECT pid,club_id,club_name,season,competition_id,known_minutes,source FROM karijere "
        "WHERE known_minutes>0 AND source LIKE 'transfermarkt:dcaribou:%' "
        "ORDER BY known_minutes DESC,season,competition_id"
    ):
        if pid not in positions or not cid.isdigit() or not name:
            continue
        cid = int(cid)
        q, pos = positions[pid]
        names[cid] = name
        members[cid][q] = pos
        proof.setdefault((cid, q), (season, comp, minutes, source))
    db.close()
    # Imena i veze početnih klubova ostaju identični.
    oldids = {r[0] for r in old}
    valid = {}
    for cid, players in members.items():
        counts = Counter(players.values())
        if cid not in oldids and (RESERVE.search(normalize(names[cid])) or REGIONAL.search(normalize(names[cid]))):
            continue
        valid[cid] = (players, [counts[p] for p in range(4)])
    ranked = sorted((cid for cid in valid if cid not in oldids),
                    key=lambda cid: (-len(valid[cid][0]), cid))
    eligible = {threshold: [cid for cid in ranked if min(valid[cid][1]) >= threshold]
                for threshold in (5, 3, 1)}
    print('Dodatni kandidati po minimalnom broju na svakoj poziciji:',
          {k: len(v) for k,v in eligible.items()})
    result = list(old)
    added = set()
    for threshold in (5, 3, 1):
        for cid in eligible[threshold]:
            if len(result) >= 500:
                break
            if cid in added:
                continue
            players = valid[cid][0]
            result.append([cid, names[cid], sorted(players)])
            added.add(cid)
        print(f'Nakon praga {threshold}: {len(result)}')
    output.mkdir(parents=True, exist_ok=True)
    (output/'klubovi-svijet.json').write_text(json.dumps(result, ensure_ascii=False, separators=(',', ':'))+'\n', encoding='utf-8')
    with (output/'dokazi.csv').open('w', encoding='utf-8', newline='') as f:
        writer = csv.writer(f)
        writer.writerow(['club_id','club_name','qid','position','season','competition_id','known_minutes','source'])
        pos_by_q = {q:p for q,p in positions.values()}
        for cid, name, qs in result:
            for q in qs:
                writer.writerow([cid,name,q,pos_by_q[q],*proof.get((cid,q), ('','','','početni registar'))])
    stats = {'ukupno':len(result),'početni':len(old),'novi':len(added),
             'novi_po_minimumu':dict(Counter(min(valid[cid][1]) for cid in added)),
             'veze':sum(len(r[2]) for r in result),
             'početne_bez_dcaribou_dokaza':sum((cid,q) not in proof for cid,n,qs in old for q in qs),
             'pragovi_novih':{str(t):sum(min(valid[cid][1]) >= t for cid in added) for t in (5,3,1)}}
    (output/'statistika.json').write_text(json.dumps(stats,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(stats)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('svijet', type=Path)
    parser.add_argument('pocetni', type=Path)
    parser.add_argument('baza', type=Path)
    parser.add_argument('izlaz', type=Path)
    args = parser.parse_args()
    build(args.svijet,args.pocetni,args.baza,args.izlaz)
