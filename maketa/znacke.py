# Slike za emajlirane značke (zastave, gradovi, desetljeća) kao kvadrati 256x256
from playwright.sync_api import sync_playwright
import pathlib
Z=pathlib.Path(__file__).parent/'znacke';o={}
v=lambda *c:''.join(f'<path fill="{x}" d="M{i*100/3} 0h34v100h-34z"/>' for i,x in enumerate(c));h=lambda *c:''.join(f'<path fill="{x}" d="M0 {i*100/3}h100v34H0z"/>' for i,x in enumerate(c))
o['04']='<path fill="#fff" d="M0 0h100v100H0z"/>'+''.join(f'<path fill="#d11f2a" d="M{x*20} {y*20}h20v20h-20z"/>' for x in range(5) for y in range(5) if (x+y)%2==0)
o['05']=v('#128a45','#f7f5ee','#cd2a35');o['06']=h('#16130f','#d8101c','#f3bd1a');o['07']='<path fill="#c60b1e" d="M0 0h100v100H0z"/><path fill="#f7bd14" d="M0 28h100v44H0z"/>';o['08']=v('#1d3f94','#f7f5ee','#d92534')
o['09']='<path fill="#d80f1b" d="M0 0h100v100H0z"/><circle cx="43" cy="50" r="24" fill="#fff"/><circle cx="50" cy="50" r="19" fill="#d80f1b"/><path fill="#fff" d="M61 50l17-6-11 14.500V41.500L78 56z"/>'
o['10']='<path fill="#1c5fa8" d="M0 0h100v100H0z"/><path fill="#f7f1df" d="M14 84V50l9-15 9 15v34zM68 84V50l9-15 9 15v34zM37 84V56h26v28zM50 20l14 32H36z"/><path fill="#1c5fa8" d="M45 84V70q5-7 10 0v14z"/><path fill="#d11f2a" d="M0 84h100v16H0z"/>'
o['12']='<path fill="#2c8fc4" d="M0 0h100v100H0z"/><path fill="#f7f1df" d="M12 36 50 18l38 18v8H12zM17 48h11v28H17zM36 48h11v28H36zM55 48h11v28H55zM74 48h11v28H74zM12 78h76v8H12z"/>'
o['13']=v('#16130f','#f6cf27','#dd3140');o['14']=h('#d0202c','#f7f5ee','#d0202c');o['15']='<path fill="#0c3a86" d="M0 0h100v100H0z"/><path fill="#f5c51a" d="M30 8h58v78z"/>'+''.join(f'<circle cx="{18+i*13}" cy="{16+i*17.5}" r="4" fill="#fff"/>' for i in range(5))
for i,(t,b) in enumerate([('<30','#6d5a3c'),("30'",'#7c4a2c'),("50'",'#a3541f'),("60'",'#b98412'),("70'",'#2f7a4c'),("80'",'#256f9e'),("90'",'#5a4a9e'),("00'",'#a33b78')]): o[str(32+i)]=f'<path fill="{b}" d="M0 0h100v100H0z"/><text x="50" y="66" text-anchor="middle" font-family="Paytone One" font-size="42" fill="#fbf3dd">{t.replace("<","&lt;")}</text>'
with sync_playwright() as p:
    b=p.chromium.launch();g=b.new_page(viewport={'width':256,'height':256})
    for k,x in o.items(): g.set_content(f'<link href="https://fonts.googleapis.com/css2?family=Paytone+One" rel="stylesheet"><body style="margin:0"><svg width="256" height="256" viewBox="0 0 100 100">{x}</svg>');g.wait_for_timeout(120);g.evaluate('document.fonts.ready');g.screenshot(path=str(Z/f'{k}.png'))
