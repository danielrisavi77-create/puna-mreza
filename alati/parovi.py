# Koji se klub i uvjet mogu naći u istoj mreži serije i koje se sličice uopće mogu osvojiti.
import json
PL=json.load(open('players.json'))
KLUBOVI={int(k):v for k,v in json.load(open('klubovi.json')).items()}   # šifra: ime, razina, dres
UVJETI=[*KLUBOVI,4,5,6,7,8,9,10,12,13,14,15,*range(32,40)]
vrsta=lambda c:'v' if c in KLUBOVI else 'h' if c==4 else 'd' if 32<=c<40 else 'r' if c in(10,12) else 'z'
des=lambda y:0 if y<=0 else 32 if y<1930 else 33 if y<1950 else 34+(y-1950)//10 if y<2000 else 39
ima=lambda p,c:p[4]>>c&1 if c<32 else p[4]>>(c-32)&1 if c>=64 else des(p[2])==c
sifre=lambda p:[k for k in KLUBOVI if ima(p,k)]
def parovi():
    U={c:{i for i,p in enumerate(PL) if ima(p,c)} for c in UVJETI};o={}
    for r in KLUBOVI:
        for c in UVJETI:
            a=U[r]&U[c]
            if r!=c and len(a)>=8: o[r,c]=(len(a),sum(PL[i][3]>=12 for i in a))
    return o
def dohvatljivi():
    P=parovi();G={}
    for r,c in P: G.setdefault(r,[]).append(c)
    return {f'{p[0]}|{p[2]}':p for p in PL if any(ima(p,r) and any(ima(p,c) for c in G.get(r,[])) for r in KLUBOVI)}
if __name__=='__main__':
    D=dohvatljivi();P=parovi();print(len(PL),len(D),len(P));print({v[0]:(sum(1 for p in D.values() if ima(p,k)),sum(1 for r,_ in P if r==k)) for k,v in KLUBOVI.items()})
