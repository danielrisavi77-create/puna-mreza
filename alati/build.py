s=open('src.html').read().replace('/*PLAYERS*/[]',open('players.json').read().replace('<','\\u003c')).replace('/*GRIDS*/{d:[],p:[]}',open('grids.json').read())
import os
A="const LINK='',ONLINE=false;";assert A in s
open('../index.html','w').write(s.replace(A,"const LINK='https://claude.ai/artifact/82Vyb6ysx5tdC1NxpgmW4p',ONLINE=false;"))  # prototip bez servera
os.makedirs('../javno',exist_ok=True)
N='Originalnost (najviše 100 po polju) zasad je procjena prema tome koliko je igrač poznat. Niz se pamti samo na ovom uređaju.'
assert N in s
open('../javno/index.html','w').write(s.replace(A,"const LINK=location.origin,ONLINE=true;").replace(N,'Postotak pokazuje koliko je igrača u to polje danas upisalo isto ime. Polje nosi 10 bodova, a puna mreža još 5 za svaki preostali pokušaj.'))
