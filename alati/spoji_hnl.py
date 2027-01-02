"""Objedini pozitivne minute i seniorske nastupe po istom QID-u."""
import argparse
import json
from pathlib import Path

CLUBS = {0:(447,'HNK Hajduk Split'),1:(419,'GNK Dinamo Zagreb'),2:(144,'HNK Rijeka'),
         3:(327,'NK Osijek'),16:(11194,'NK Lokomotiva Zagreb'),17:(2362,'NK Slaven Belupo'),
         18:(999,'NK Istra 1961'),23:(599,'NK Varaždin'),28:(24575,'HNK Gorica'),64:(11083,'NK Rudeš')}

def read(path):
    return json.loads(path.read_text(encoding='utf-8'))

def merge(folder,wiki,out):
    players={q:(name,year,pos) for q,name,year,pos,_ in read(out/'svijet.json')}
    clubs={i:[i,name,set(ids)] for i,name,ids in read(folder/'klubovi-svijet.json')}
    legacy=read(folder/'dokazi-stari-izvori.json')
    proof={c:{q:[[legacy.get(c,{}).get(q,'dcaribou'),*row]] for q,row in links.items()}
           for c,links in read(folder/'dokazi.json').items()}
    for team in read(wiki)['klubovi']:
        cid,label=CLUBS[team['id']]
        ids=clubs.setdefault(cid,[cid,label,set()])[2]
        detail=proof.setdefault(str(cid),{})
        for pos,group in team['pozicije'].items():
            for record in group:
                q=int(record['qid'].removeprefix('Q'))
                if q not in players:
                    print('Izvan registra',q)
                    continue
                assert players[q]==(record['ime'],record['godina'],int(pos)),q
                for item in record['dokazi']:
                    assert item['nastupi']>0 and item['url'].startswith('https://en.wikipedia.org/')
                    ids.add(q)
                    detail.setdefault(str(q),[]).append([item['url']+'?oldid='+str(item['revizija']),item['godine'],'liga',item['nastupi']])
        print(label,[sum(players[q][2]==p for q in ids) for p in range(4)])
    result=[[i,n,sorted(ids)] for i,n,ids in clubs.values()]
    for i,n,ids in result:
        assert set(ids)==set(map(int,proof[str(i)])),n
    print(len(result),'klubova',sum(len(r[2]) for r in result),'veza',len(set.union(*(r[2] for r in clubs.values()))),'igrača')
    for name,data in [('klubovi',result),('dokazi',proof)]:
        (out/(name+'-svijet.json')).write_text(json.dumps(data,ensure_ascii=False,separators=(',',':'))+'\n',encoding='utf-8')

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    for key in ('folder','wiki','out'):
        parser.add_argument(key,type=Path)
    merge(**vars(parser.parse_args()))
