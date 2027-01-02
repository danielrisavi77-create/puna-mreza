"""Build senior-team player links for league clubs from Wikipedia infoboxes."""
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
import argparse
import json
from pathlib import Path
import re
import subprocess
from tempfile import NamedTemporaryFile
import unicodedata
from urllib.parse import unquote, urlsplit

from lxml import html

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
CACHE = Path('wiki')
BASE = 'https://en.wikipedia.org'
TEAMS = {
    0: ('HNK_Hajduk_Split', 'Hajduk Split|Hajduk'),
    1: ('GNK_Dinamo_Zagreb', 'Dinamo Zagreb|Croatia Zagreb|GNK Dinamo Zagreb|HAŠK Građanski'),
    2: ('HNK_Rijeka', 'Rijeka|HNK Rijeka|NK Rijeka'),
    3: ('NK_Osijek', 'Osijek|NK Osijek'),
    16: ('NK_Lokomotiva_Zagreb', 'Lokomotiva|Lokomotiva Zagreb|NK Lokomotiva|NK Lokomotiva Zagreb'),
    17: ('NK_Slaven_Belupo', 'Slaven Belupo|NK Slaven Belupo|Slaven Belupo Koprivnica'),
    18: ('NK_Istra_1961', 'Istra 1961|NK Istra 1961|Pula 1856|NK Pula 1856|NK Pula|Pula'),
    23: ('NK_Varaždin_(2012)', 'Varaždin|NK Varaždin'),
    28: ('HNK_Gorica', 'Gorica|HNK Gorica'),
    64: ('NK_Rudeš', 'Rudeš|NK Rudeš'),
}
def read_json(path):
    return json.loads((ROOT / path).read_text(encoding='utf-8'))

def norm(value):
    value = unicodedata.normalize('NFKD', value.casefold().replace('đ', 'd'))
    return ' '.join(re.findall('[a-z0-9]+', ''.join(c for c in value if not unicodedata.combining(c))))

def plain(element):
    return ' '.join(element.text_content().split())

def download(path, target):
    if target.exists() and target.stat().st_size:
        return
    with NamedTemporaryFile(dir=target.parent, suffix='.tmp', delete=False) as handle:
        temp = Path(handle.name)
    try:
        result = subprocess.run(
            ['curl', '-fLs', '--max-time', '10', '--retry', '1', '-o', str(temp), BASE + path],
            capture_output=True,
        )
        if result.returncode == 0 and temp.stat().st_size:
            temp.replace(target)
    finally:
        temp.unlink(missing_ok=True)

def wiki_cache(path):
    from hashlib import sha256
    return CACHE / (sha256(path.encode()).hexdigest() + '.html')

def club_link(cell):
    links = cell.xpath('.//a[not(contains(@href,"/index.php"))]/@href')
    return unquote(urlsplit(links[0]).path).split('/wiki/')[-1].removeprefix('./') if links else ''

def matching_club(cell):
    label = norm(re.sub(r'\(loan\)', '', plain(cell), flags=re.I))
    if re.search(r'\b(?:ii|b|reserves?|academy|youth|u\s*\d{1,2})\b', label):
        return None
    link = club_link(cell)
    for cid, (slug, aliases) in TEAMS.items():
        if link == slug:
            return cid
        if cid == 23 and link:
            # Wikipedia also has a distinct older club, NK Varaždin (1931–2015).
            continue
        if link:
            # A bare label such as Gorica can also refer to another club.
            qualified_aliases = {
                0: {'Hajduk_Split'},
                1: {'Dinamo_Zagreb', 'Croatia_Zagreb'},
                16: {'NK_Lokomotiva'},
                17: {'Slaven_Belupo'},
                18: {'NK_Pula_1856', 'NK_Pula'},
            }
            if link in qualified_aliases.get(cid, ()):
                return cid
            continue
        if label in {norm(alias) for alias in aliases.split('|')}:
            # For these two clubs the unqualified label cannot resolve identity.
            if cid not in (23, 28):
                return cid
    return None


def article_qid(content):
    hit = re.search(rb'"wgWikibaseItemId"\s*:\s*"(Q[1-9]\d*)"', content)
    return hit[1].decode() if hit else None

def player_evidence(path, people):
    cache = wiki_cache(path)
    if not cache.exists():
        return []
    content = cache.read_bytes()
    qid = article_qid(content)
    if qid not in people:
        return []
    tree = html.fromstring(content)
    found = defaultdict(list)
    old_id = re.search(rb'"wgRevisionId"\s*:\s*(\d+)', content)
    url = BASE + path
    for infobox in tree.xpath('//table[contains(concat(" ",normalize-space(@class)," ")," infobox ")]'):
        senior = False
        for row in infobox.xpath('./tbody/tr|./tr'):
            fields = row.xpath('./th|./td')
            if not fields:
                continue
            heading = plain(fields[0]).casefold()
            if heading.startswith(('senior career', 'club career')):
                senior = True
                continue
            if senior and len(fields) == 1:
                break
            if not senior or len(fields) < 3 or not re.fullmatch(r'\d{4}(?:\s*[-–—]\s*\d{0,4})?', plain(fields[0])):
                continue
            count = plain(fields[2])
            cid = matching_club(fields[1])
            if cid is not None and count.isdigit() and int(count) > 0:
                record = {'godine': plain(fields[0]), 'nastupi': int(count), 'url': url}
                if old_id:
                    record['revizija'] = int(old_id[1])
                if record not in found[cid]:
                    found[cid].append(record)
    return [(qid, cid, evidence) for cid, evidence in found.items()]

def build(manifest,output_file,fetch):
    CACHE.mkdir(exist_ok=True)
    teams = read_json('alati/klubovi.json')
    season = read_json('alati/sezona.json')
    assert set(TEAMS) == {player[3] for player in season['igraci']}
    paths = json.loads(manifest.read_text(encoding='utf-8'))
    if fetch:
        if not all(re.fullmatch(r'/wiki/[^?#]+',path) for path in paths):
            raise ValueError('Neispravan članak')
        with ThreadPoolExecutor(4) as executor:
            list(executor.map(lambda path: download(path, wiki_cache(path)), paths))
    people = {f'Q{q}':(n,y,p,'docs/svijet.json') for q,n,y,p,_ in read_json('docs/svijet.json')}
    evidence = {}
    for path in paths:
        for qid, cid, links in player_evidence(path, people):
            current = evidence.get((cid, qid), [])
            if sum(x['nastupi'] for x in links) > sum(x['nastupi'] for x in current):
                evidence[(cid, qid)] = links
    result = []
    for cid in TEAMS:
        positions = defaultdict(list)
        for (club, qid), links in evidence.items():
            if club != cid:
                continue
            name, year, position, source = people[qid]
            positions[position].append({
                'qid': qid, 'ime': name, 'godina': year,
                'pozicija_izvor': source, 'dokazi': links,
            })
        result.append({'id': cid, 'naziv': teams[str(cid)][0], 'pozicije': {
            str(k): sorted(positions[k], key=lambda r: (
                -sum(e['nastupi'] for e in r['dokazi']), r['ime'], r['qid']
            )) for k in range(4)
        }})
    output = {
        'sezona': season['ime'],
        'pozicije': {'0': 'vratar', '1': 'obrana', '2': 'vezni', '3': 'napad'},
        'izvor': 'Wikipedia, CC BY-SA 4.0, seniorska statistika nastupa po klubu',
        'klubovi': result,
    }
    output_file.write_text(json.dumps(output, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    for club in result:
        print(club['id'], club['naziv'], *(len(x) for x in club['pozicije'].values()), flush=True)

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('manifest',type=Path)
    parser.add_argument('cache',type=Path)
    parser.add_argument('output',type=Path)
    parser.add_argument('--preuzmi',action='store_true')
    args=parser.parse_args()
    CACHE=args.cache
    build(args.manifest,args.output,args.preuzmi)
