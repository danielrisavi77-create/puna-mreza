s=open('src.html').read().replace('/*PLAYERS*/[]',open('players.json').read().replace('<','\\u003c')).replace('/*GRIDS*/{d:[],p:[]}',open('grids.json').read())
s=s.replace("const LINK='';","const LINK='https://claude.ai/artifact/82Vyb6ysx5tdC1NxpgmW4p';")
open('../index.html','w').write(s)
