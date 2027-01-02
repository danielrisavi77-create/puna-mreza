"""Izvoz 200 klubova iz registra i dcaribou nastupa, uz očuvanje starih veza."""
import argparse
import json
import re
import sqlite3
import unicodedata
from collections import Counter, defaultdict
from pathlib import Path


def normalize_name(name):
    return ''.join(c for c in unicodedata.normalize('NFKD', name.lower())
                   if not unicodedata.combining(c))


REGIONAL = re.compile(
    r'\b(dinamo zagreb|hajduk split|rijeka|osijek|istra 1961|slaven belupo|'
    r'lokomotiva zagreb|varazdin|gorica|sibenik|cibalia|zadar|inter zapresic|'
    r'zapresic|split|sesvete|hajduk|sarajevo|zeljeznicar|zrinjski|borac banja luka|'
    r'siroki brijeg|partizan belgrade|crvena zvezda|red star belgrade|vojvodina|'
    r'radnicki|cukaricki|maribor|olimpija ljubljana|celje|buducnost podgorica|vardar|shkendija)\b'
)
MAJOR = {418,131,27,985,31,11,46,5,506,583,281,631,15,148,610,294,336,
         12,244,1041,720,486,1482,430,252,368,16,146,58,234,141,371,683,800,669,419}


def build(world_path, old_path, database_path):
    world = json.loads(world_path.read_text(encoding='utf-8'))
    old = json.loads(old_path.read_text(encoding='utf-8'))
    if not 24 <= len(old) <= 200 or len({r[0] for r in old}) != len(old):
        raise ValueError('Očekuju se različiti klubovi, između 24 i 200')
    positions = {f'wd:Q{q}': (q, pos) for q, name, year, pos, tm in world}
    if len(positions) != len(world):
        raise ValueError('Ponovljeni QID u registru')
    members = defaultdict(dict)
    names = {}
    connection = sqlite3.connect(database_path.resolve().as_uri() + '?mode=ro', uri=True)
    try:
        for pid, cid, name, season, competition, minutes in connection.execute(
            'SELECT pid,club_id,club_name,season,competition_id,known_minutes '
            "FROM karijere WHERE known_minutes>0 AND source LIKE 'transfermarkt:dcaribou:%' ORDER BY known_minutes DESC"
        ):
            if pid not in positions or not cid or not cid.isdigit() or not name:
                continue
            cid = int(cid)
            q, pos = positions[pid]
            names[cid] = name
            members[cid][q] = pos
    finally:
        connection.close()

    # Početni parovi ostaju nepromijenjeni čak i kad nemaju dokaz u ovoj bazi.
    # Dodavanje novih parova dopušteno je isključivo iz gornjeg upita.
    labels = {}
    chosen = []
    for cid, label, qs in old:
        labels[cid] = label
        chosen.append(cid)
        if cid not in names:
            raise ValueError(f'Nedostaje naziv početnog kluba {cid}')
        for q in qs:
            key = f'wd:Q{q}'
            if key not in positions:
                raise ValueError(f'Nedostaje početni igrač {q}')
            members[cid].setdefault(q, positions[key][1])

    reserve = re.compile(r'\b(?:ii|iii|u[ -]?(?:17|18|19|20|21|23|24))$')
    valid = {}
    for cid, players in members.items():
        counts = Counter(players.values())
        if not reserve.search(normalize_name(names[cid])) and all(counts[p] >= 5 for p in range(4)):
            valid[cid] = players
    if not set(chosen) <= valid.keys():
        raise ValueError('Početni klub nema pet igrača na svakoj poziciji')
    ranked = sorted(valid, key=lambda cid: (
        0 if REGIONAL.search(normalize_name(names[cid])) else 1 if cid in MAJOR else 2,
        -len(valid[cid]), cid))
    for cid in ranked:
        if len(chosen) == 200:
            break
        if cid not in chosen:
            chosen.append(cid)
    if len(chosen) != 200:
        raise ValueError(f'Dostupno samo {len(chosen)} klubova')
    return [[cid, labels.get(cid, names[cid]), sorted(valid[cid])] for cid in chosen]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('svijet', type=Path)
    parser.add_argument('stari_klubovi', type=Path)
    parser.add_argument('karijere', type=Path)
    parser.add_argument('izlaz', type=Path)
    args = parser.parse_args()
    data = build(args.svijet, args.stari_klubovi, args.karijere)
    args.izlaz.write_text(json.dumps(data, ensure_ascii=False, separators=(',', ':')) + '\n',
                         encoding='utf-8')
    print(f'{len(data)} klubova, {sum(len(r[2]) for r in data)} veza')


if __name__ == '__main__':
    main()
