"""Build game players from the local CC0 Reep snapshot and the frozen prior game."""
import gzip, csv, json, re, collections, unicodedata, pathlib, hashlib, datetime
def norm(s):
    s=s.lower().replace('ß','ss').translate(str.maketrans('đøł','dol'))
    return ''.join(c for c in unicodedata.normalize('NFKD',s) if c.isalnum())
GROUPS=[
 'goalkeeper|goaltender',
 'defender|full-back|centre-back|centerhalf|stopper|sweeper|left back|right-back|left-back|right back|centre back|fullback|libero|defenseman|back|wing-back',
 'midfielder|wing half|defensive midfielder|central midfielder|attacking midfielder|wide midfielder|left midfielder|right midfielder|playmaker|midfield|defensive midfield',
 'forward|attacker|inside forward|winger|centre-forward|left winger|right winger|second striker|striker|inverted winger'
]
POS={s:i for i,g in enumerate(GROUPS) for s in g.split('|')}
def main(old_path, reep_path, out, profiles):
    dates=collections.defaultdict(set)
    for path in profiles:
        opener=gzip.open if path.endswith('.gz') else open
        with opener(path,'rt',encoding='utf-8-sig',newline='') as stream:
            for row in csv.DictReader(stream):
                if row['date_of_birth']:
                    dates[row['player_id']].add(row['date_of_birth'][:10])
    OUT=pathlib.Path(out)
    OUT.mkdir(parents=True,exist_ok=True)
    old=json.loads(pathlib.Path(old_path).read_text(encoding="utf-8"))
    with pathlib.Path(reep_path).open(newline="",encoding="utf-8") as f:
        rows=list(csv.DictReader(f))
    byqid=collections.defaultdict(list); bytm=collections.defaultdict(set)
    for r in rows:
        q=r['key_wikidata']; tm=r['key_transfermarkt']
        if tm: bytm[tm].add(q or r['reep_id'])
        if r['type']=='player' and re.fullmatch(r'Q[1-9][0-9]*',q):
            byqid[int(q[1:])].append(r)
    oldids={x[0] for x in old}; assert len(oldids)==len(old)
    usednames=collections.defaultdict(set)
    for i,n,y,p,t in old: usednames[norm(n)].add(y)
    result=list(old); evidence=[]; stats=collections.Counter()
    for i,rs in sorted(byqid.items()):
        if i in oldids: continue
        if len(rs)!=1: stats['duplicate_qid']+=1; continue
        r=rs[0]; n=(r['name'] or r['full_name']).strip(); d=r['date_of_birth'].strip(); p=POS.get(r['position'].strip().lower())
        try:
            date=datetime.date.fromisoformat(d[:10]); y=date.year
        except ValueError:
            stats['invalid_dob']+=1; continue
        if not 1900<=y<=2012 or p is None or not n:
            stats['ineligible']+=1; continue
        if d.endswith('-01-01') or len(d)!=10 or dates.get(r['key_transfermarkt'],set())-{d}:
            stats['date_review']+=1; continue
        if not 2<=len(n.split())<=5 or len(n)>42 or any(c.isdigit() or c in '()[]<>/@!?=' for c in n) or not all(any(c.isalpha() for c in w) for w in n.split()):
            stats['name_review']+=1; continue
        if norm(n) in usednames:
            stats['name_collision']+=1; continue
        tm=r['key_transfermarkt'].strip()
        if tm and (not tm.isdecimal() or len(bytm[tm])!=1):
            stats['ambiguous_tm']+=1; tm=''
        result.append([i,n,y,p,int(tm) if tm else None])
        usednames[norm(n)].add(y)
        evidence.append([f'Q{i}',r['reep_id'],d,r['position'],tm or '', 'reep_player_dob_position'])
        stats['added']+=1
    with (OUT/'svijet.json').open('w',encoding='utf-8') as f: json.dump(result,f,ensure_ascii=False,separators=(',',':'))
    with (OUT/'evidence.csv').open('w',newline='',encoding='utf-8') as f:
        w=csv.writer(f); w.writerow(['qid','reep_id','dob','position','transfermarkt','evidence']);w.writerows(evidence)
    stats.update({'existing':len(old),'total':len(result),'missing_tm':sum(x[4] is None for x in result)})
    report={'counts':dict(stats),'positions':dict(collections.Counter(x[3] for x in result)), 'evidence_tiers':{'existing_preserved':len(old),'reep_player_dob_position':len(evidence)},'source_sha256':hashlib.sha256(pathlib.Path(reep_path).read_bytes()).hexdigest()}
    (OUT/'stats.json').write_text(json.dumps(report,indent=2,ensure_ascii=False)+'\n')
    print(json.dumps(report,indent=2))
if __name__=="__main__":
    import argparse
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("old_json")
    parser.add_argument("reep_csv")
    parser.add_argument("output_directory")
    parser.add_argument('profiles',nargs='+',help='CSV/CSV.GZ za provjeru datuma prema ID-u')
    args=parser.parse_args()
    main(args.old_json,args.reep_csv,args.output_directory,args.profiles)
