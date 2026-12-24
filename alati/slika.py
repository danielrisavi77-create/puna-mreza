# Slika koja se vidi kad se podijeli link: ../docs/slika.jpg (treba Playwright)
from playwright.sync_api import sync_playwright
import pathlib,tempfile
K=pathlib.Path(__file__).resolve().parent.parent;M=(K/'docs/m').as_uri()
h=f'''<meta charset=utf-8><link href="https://fonts.googleapis.com/css2?family=Sofia+Sans:wght@700&family=Sofia+Sans+Extra+Condensed:wght@900&display=swap" rel="stylesheet"><style>body{{margin:0;width:1200px;height:630px;overflow:hidden;color:#fff;text-align:center;background:linear-gradient(#0a142400 45%,#0a1424d9),url({M}/noc-s.webp) 50% 38%/1210px;text-shadow:0 3px 26px #04102a}}b{{display:block;font:900 178px/.8 "Sofia Sans Extra Condensed";padding-top:34px;letter-spacing:-.015em}}p{{font:700 38px/1 "Sofia Sans";margin:20px 0 0}}</style><b>Puna mreža</b><p>Tko će prvi u Hrvatskoj skupiti sve?</p>'''
f=pathlib.Path(tempfile.mkdtemp())/'t.html';f.write_text(h)
with sync_playwright() as p:
    b=p.chromium.launch();g=b.new_page(viewport={'width':1200,'height':630});g.goto(f.as_uri());g.wait_for_timeout(1200);g.screenshot(path=str(K/'docs/slika.jpg'),type='jpeg',quality=84)
