"""Regresija presjeka 20. 12. 2026. Samo standardna knjižnica Python 3."""
import copy
import hashlib
import json
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

T = Path(__file__).resolve().parent
A = T.parent / "alati"
ORIGINAL = "82f818b338990ddd3c1f0990ee73ae12cec3066f54c1cde5c238f735747329af"
KLUBOVI = {0, 1, 2, 3, 16, 17, 18, 23, 28, 64}


def ucitaj(p):
    return json.loads(p.read_text(encoding="utf-8"))


def sazetak(obj):
    s = json.dumps(obj, ensure_ascii=False, separators=(",", ":"))
    return hashlib.sha256(s.encode()).hexdigest()


class Dopune(unittest.TestCase):
    def setUp(self):
        self.baza = ucitaj(A / "sezona.json")
        self.igraci = self.baza["igraci"]
        self.po_imenu = {x[0]: x for x in self.igraci}
        self.promjene = ucitaj(T / "dopune_2026_27.json")

    def test_struktura_i_identiteti(self):
        self.assertEqual(self.baza["ime"], "2026/27")
        self.assertEqual(self.baza["stanje"], "20. prosinca 2026.")
        self.assertEqual(len(self.igraci), 301)
        self.assertEqual(len(self.po_imenu), 301)
        self.assertEqual({x[3] for x in self.igraci}, KLUBOVI)
        for x in self.igraci:
            self.assertEqual(len(x), 14)
            self.assertTrue(all(type(v) is int for v in x[1:12]))
            self.assertGreater(x[1], 0)
            self.assertTrue(1980 <= x[1] <= 2010, x[0])
            self.assertIn(x[11], (0, 1))
            self.assertGreater(x[6], 0)
            self.assertEqual(x[2], 12 if x[6] >= 15 else 4 if x[6] >= 6 else 0)

    def test_62_dopune_i_tri_ispravka(self):
        stara = copy.deepcopy(self.baza)
        imena = {x[0]: x for x in stara["igraci"]}
        self.assertEqual(len(self.promjene), 55)
        self.assertEqual(len({r['ime'] for r in self.promjene}), 55)
        self.assertEqual(len({r['id'] for r in self.promjene}), 55)
        godine = drzave = obje = 0
        for r in self.promjene:
            x = imena[r['ime']]
            self.assertEqual(x[3], r['klub'])
            self.assertEqual((x[1], x[11]), (r['god'], r['oznaka']), x[0])
            g, d = r['prije']
            self.assertTrue(g == 0 or d == -1)
            self.assertIn(g, (0, x[1]))
            self.assertIn(d, (-1, x[11]))
            godine += g == 0
            drzave += d == -1
            obje += g == 0 and d == -1
            x[1], x[11] = g, d
        self.assertEqual((godine, drzave, obje), (40, 22, 7))
        imena['Dušan Vuković'][1] = 2022
        imena['Domagoj Bukvić'][1] = 2002
        sk = imena['Noa Skoko']
        sk[6], sk[9], sk[13] = 17, 1329, []
        dodatni = imena['Filip Kutleša']
        self.assertEqual(dodatni, ['Filip Kutleša',2009,0,17,1,99,2,0,0,20,1,0,[],[]])
        stara['igraci'].remove(dodatni)
        self.assertEqual(sazetak(stara), ORIGINAL, "Izmjena izvan dopuštenih polja")

    def test_izvori_i_kodovi(self):
        redci = ucitaj(A / "sezona_dopuna.json")
        po_id = {r['id']: r for r in redci}
        self.assertEqual(len(po_id), len(redci))
        for r in self.promjene:
            self.assertRegex(r["drz"], r"^[A-Z]{3}$")
            self.assertEqual(r['oznaka'], int(r['drz'] != 'CRO'))
            self.assertTrue(all(re.match(r'https://[^/]+/.+', u) for u in r['izvori']))
            self.assertEqual(po_id[r['id']], dict(id=r['id'], god=r['god'],
                             drz=r['drz'], izvor=r['izvori'][0]))
        izvorno = [r for r in redci if r['id'] != 83018 and r['id'] not in {q['id'] for q in self.promjene}]
        self.assertEqual((po_id[83018]['god'], po_id[83018]['drz']), (2009, 'CRO'))
        self.assertTrue(po_id[83018]['izvor'].startswith('https://nk-slaven-belupo.hr/'))
        self.assertEqual(len(izvorno), 33)
        self.assertEqual(sazetak(izvorno), "a8485367d4185357bc04104d1942bbf010704b5d44cc00e94904589544498c7e")

    def test_granice_i_imenjaci(self):
        nova = [self.po_imenu[r['ime']] for r in self.promjene if not r['prije'][0]]
        self.assertEqual(sum(x[1] >= 2005 for x in nova), 22)
        self.assertEqual({x[0] for x in nova if x[1] <= 1996}, {'Diego Živulić','Stefan Vukić'})
        for ime, god in [('Luka Posavec',2009),('Josip Pejić',2001),('Mutari Momoh',2008),
                         ('Stjepan Kučiš',2006),('Vito Čaić',2005),('Šimun Mikolčić',2004)]:
            self.assertEqual(self.po_imenu[ime][1], god)

    def test_nogometna_pripadnost(self):
        strani = {r['ime']:r['drz'] for r in self.promjene if r['prije'][1] < 0 and r['oznaka']}
        self.assertEqual(strani, {'Niko Kristian Sigur':'CAN','Rokas Pukštas':'USA',
            'Kiril Kravcov':'RUS','Nail Omerović':'BIH','Arnel Jakupović':'AUT',
            'Itsuki Urata':'JPN','Losika Ratshkudu':'BOT','Xavier Cabrita Fernandez':'POR',
            'Stefan Vukić':'SRB'})
        for ime in ('Gabriel Vidović','Diego Živulić','Tino Jukić','Karlo Sentić'):
            self.assertEqual(self.po_imenu[ime][11], 0)

    def test_klubovi_i_transfer(self):
        for x in self.igraci:
            for niz in (x[12], x[13]):
                self.assertEqual(sorted(set(niz)), niz)
                self.assertLessEqual(set(niz), KLUBOVI - {x[3]})
        self.assertEqual(sum(len(x[12]) for x in self.igraci), 174)
        self.assertEqual([x[0] for x in self.igraci if x[13]], ['Filip Taraba','Noa Skoko'])
        t = self.po_imenu['Filip Taraba']
        self.assertEqual([t[3], *t[13]], [64,18])
        self.assertEqual(t[6:11], [12+1, 0, 1, 496+1, 0])
        self.assertEqual(t[12], [18])
        self.assertEqual(self.po_imenu['Ivan Ćubelić'][12], [0,17,23])
        self.assertEqual(self.po_imenu['Ante Sušak'][12], [1,28])
        self.assertEqual(self.po_imenu['Niko Šepić'][12], [])
        self.assertEqual(self.po_imenu['Jakov Puljić'][13], [])

    def test_prosireno_izdanje(self):
        self.assertEqual(self.po_imenu['Dušan Vuković'][1], 2002)
        self.assertEqual(self.po_imenu['Domagoj Bukvić'][1], 2004)
        sk = self.po_imenu['Noa Skoko']
        self.assertEqual((sk[3],sk[6],sk[9],sk[13]), (64,18,1392,[0]))

    def test_kljucevi_albuma(self):
        src = (A/'src.html').read_text(encoding='utf-8')
        mapa = json.loads(src.split('const promjene=',1)[1].split(';',1)[0])
        ocekivano = {f"{r['ime']}|0|{r['klub']}":f"{r['ime']}|{r['god']}|{r['klub']}"
                     for r in self.promjene if not r['prije'][0]}
        ocekivano['Dušan Vuković|2022|16'] = 'Dušan Vuković|2002|16'
        ocekivano['Domagoj Bukvić|2002|3'] = 'Domagoj Bukvić|2004|3'
        self.assertEqual(mapa, ocekivano)
        self.assertEqual(len(set(mapa.values())), 42)

    def test_ponovna_izgradnja(self):
        # Pokretanje u praznoj mapi štiti korisnikovu radnu kopiju.
        skripta = A/'izvori/sezona4.py'
        with tempfile.TemporaryDirectory() as td:
            p = Path(td)
            (p/'izvori').mkdir()
            shutil.copy(skripta, p/'izvori')
            for ime in ('sezona_sirovo.json','sezona_dopuna.json'):
                shutil.copy(A/ime, p)
            subprocess.run([sys.executable, '-X', 'utf8', str(p/'izvori/sezona4.py')],
                           check=True, cwd=p, capture_output=True)
            self.assertEqual((p/'sezona.json').read_bytes(), (A/'sezona.json').read_bytes())

            raw = ucitaj(p/'sezona_sirovo.json')
            sk = next(x for x in raw if x['id']==69594)
            raw.append(dict(sk, klub=0, nast=1, gol=0, as_=0, min=63, crveni=0))
            (p/'sezona_sirovo.json').write_text(json.dumps(raw),encoding='utf-8')
            subprocess.run([sys.executable, '-X', 'utf8', str(p/'izvori/sezona4.py')],
                           check=True, cwd=p, capture_output=True)
            self.assertEqual((p/'sezona.json').read_bytes(), (A/'sezona.json').read_bytes())


if __name__ == '__main__':
    unittest.main(verbosity=2)
