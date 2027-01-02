"""Prikaz zaključene dnevne mreže, mali uzorak i skrivanje dok igra traje."""
import os
from pathlib import Path
from playwright.sync_api import sync_playwright

html = (Path(__file__).resolve().parents[1]/'docs/index.html').read_text(encoding='utf-8')
imena = ['Luka Modrić|1985','Ivan Rakitić|1988','Mario Mandžukić|1986']
polja = [dict(n=21,top=[[imena[0],3]]),dict(n=20,top=[]),dict(n=22,top=[[imena[1],5]])]
stat = dict(n=21,moj=3,hist=[0,0,0,21,0,0,0,0,0,0],manje=0,isto=21,prosjek=3,pune=0,
            prag=20,polja=polja+[dict(n=0,top=[])]*6,
            rijetkost=[dict(n=20,isti=0,postotak=0),dict(n=19,isti=None,postotak=None),
                       dict(n=21,isti=4,postotak=19.05)]+[None]*6)
pozivi=[]
def odgovor(route):
    req=route.request
    if req.resource_type=='document':
        return route.fulfill(content_type='text/html',body=html)
    if '/api/' not in req.url:
        return route.abort()
    fn=req.url.rsplit('/',1)[1]
    pozivi.append(fn)
    g=dict(day=1,n=3,quit=gotovo,f=imena+[None]*6,shares={'0':dict(n=33,pct=11)})
    podaci=dict(my_state=dict(game=g,profile=None,streak=0),my_album=[],utrka={},dan_stat=stat,
                 solutions=[dict(names=['Primjer'],n=1)]*9)
    route.fulfill(json={'data':podaci.get(fn)})

with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path=os.environ.get('CHROMIUM'))
    for gotovo in (False,True):
        p=b.new_page(viewport=dict(width=360,height=800))
        p.set_default_timeout(6000)
        p.route('**/*',odgovor)
        p.add_init_script('Date.now=()=>Date.parse("2026-12-25T12:00:00Z")')
        p.clock.set_fixed_time('2026-12-25T12:00:00Z')
        p.goto('https://igra.test/')
        p.wait_for_selector('#h-dan:has-text("3 od 9"),#h-dan:has-text("nastavi")')
        p.click('#h-dan')
        p.wait_for_selector('.cell')
        if not gotovo:
            assert 'dan_stat' not in pozivi and not p.locator('.rijetkost').count()
            assert not p.locator('.cell [title*="%"]').count()
        else:
            panel=p.locator('.rijetkost')
            panel.locator('summary').click()
            t=panel.inner_text()
            assert 'Samo ti za ovo polje • Luka Modrić' in t and '19/20' in t and '19,05 %' in t,t
            assert panel.evaluate('e=>e.scrollWidth<=e.clientWidth+1')
        p.close()
    b.close()
    print('Rijetkost odgovora u redu')
