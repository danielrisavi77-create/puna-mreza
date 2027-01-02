"""Sažmi dokaze za izvezene veze, uz stare dokaze iz clubs200."""
import argparse
import csv
import json
from pathlib import Path


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('directory', type=Path)
    parser.add_argument('legacy', type=Path)
    args = parser.parse_args()
    clubs = json.loads((args.directory/'klubovi-svijet.json').read_text(encoding='utf-8'))
    allowed = {(cid,q) for cid,n,qs in clubs for q in qs}
    result = {str(cid):{} for cid,n,qs in clubs}
    legacy_sources = {}
    for path in (args.directory/'dokazi.csv', args.legacy):
        with path.open(encoding='utf-8', newline='') as f:
            for row in csv.DictReader(f):
                cid = int(row['club_id'])
                q = int(row.get('qid') or row.get('wikidata_id'))
                if (cid,q) not in allowed or str(q) in result[str(cid)]:
                    continue
                try:
                    minutes = int(float(row['known_minutes']))
                except (ValueError,TypeError):
                    continue
                if minutes <= 0:
                    continue
                result[str(cid)][str(q)] = [row['season'],row['competition_id'],minutes]
                if path == args.legacy:
                    legacy_sources.setdefault(str(cid), {})[str(q)] = row['source']
    out = args.directory/'dokazi.json'
    out.write_text(json.dumps(result,ensure_ascii=False,separators=(',',':'))+'\n',encoding='utf-8')
    (args.directory/'dokazi-stari-izvori.json').write_text(
        json.dumps(legacy_sources,ensure_ascii=False,separators=(',',':'))+'\n',encoding='utf-8')
    count = sum(map(len,result.values()))
    print(f'{len(result)} klubova, {count} dokaza, {len(allowed)-count} veza bez dostupnog dokaza')


if __name__ == '__main__':
    main()
