# Slika koja se vidi kad se podijeli link: ../docs/slika.png (treba Playwright)
from playwright.sync_api import sync_playwright
import pathlib,tempfile
K=pathlib.Path(__file__).resolve().parent.parent
h=(K/'index.html').read_text().replace("const hot=window.claude?.hot;","window.T={find,slic,NAV};const hot=window.claude?.hot;")
f=pathlib.Path(tempfile.mkdtemp())/'t.html';f.write_text(h)
with sync_playwright() as p:
    b=p.chromium.launch();g=b.new_page(viewport={'width':1200,'height':630});g.goto(f.as_uri());g.wait_for_timeout(900)
    g.evaluate("""()=>{const st=document.createElement('style');st.textContent=`main,nav{display:none}body{height:630px;overflow:hidden}#tribina{margin:0;height:318px}.stuba{height:58px;background-size:auto 48px}#platno{max-width:860px;margin-top:-78px}.platno{padding:22px 20px 26px}h1{font-size:122px!important;white-space:nowrap}.platno p{font-size:33px;margin-top:4px}.sl{width:150px;flex:none}.niz{display:flex;gap:18px;justify-content:center;padding-top:32px;zoom:1.14}.utor{width:150px;flex:none}`;document.head.append(st);
     const n=document.createElement('div');n.className='niz';for(const[k,b]of[['Marko Livaja|1993',0],['Velimir Zajec|1956',1],['Davor Šuker|1968',3],['Ivan Tomečak|1989',28]]){const q=T.find(k);if(q){const e=T.slic(q,b);e.style.setProperty('--v','25px');e.querySelector('.ime i').style.fontSize='17px';n.append(e)}}const u=document.createElement('div');u.className='utor';n.append(u);document.body.append(n)}""")
    g.wait_for_timeout(300);g.screenshot(path=str(K/'docs/slika.png'))
