# Koji se klub i uvjet mogu naći u istoj mreži serije i koje se sličice uopće mogu osvojiti.
import json
PL=json.load(open('players.json'))
UVJETI=[0,1,2,3,4,5,6,7,8,9,10,12,13,14,15,16,17,18,19,20,21,*range(32,40)]
vrsta=lambda c:'v' if c<4 else 'h' if c==4 else 'd' if c>=32 else 'm' if 16<=c<=21 else 'r' if c in(10,12) else 'z'
des=lambda y:0 if y<=0 else 32 if y<1930 else 33 if y<1950 else 34+(y-1950)//10 if y<2000 else 39
ima=lambda p,c:p[4]>>c&1 if c<32 else des(p[2])==c
def parovi():
    o={}
    for r in range(4):
        for c in UVJETI:
            if r==c: continue
            a=[p for p in PL if ima(p,r) and ima(p,c)]
            if len(a)>=10: o[r,c]=(len(a),sum(p[3]>=12 for p in a))
    return o
def dohvatljivi():
    P=parovi();return {f'{p[0]}|{p[2]}':p for p in PL if any(ima(p,r) and ima(p,c) for r,c in P)}
