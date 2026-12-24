s=open('src.html').read().replace('/*PLAYERS*/[]',open('players.json').read().replace('<','\\u003c')).replace('/*GRIDS*/{d:[],p:[]}',open('grids.json').read())
import os
A="const LINK='',ONLINE=false;";assert A in s
open('../index.html','w').write(s.replace(A,"const LINK='https://claude.ai/artifact/82Vyb6ysx5tdC1NxpgmW4p',ONLINE=false;"))  # prototip bez servera
os.makedirs('../javno',exist_ok=True)
open('../javno/index.html','w').write(s.replace(A,"const LINK=location.origin,ONLINE=true;"))
