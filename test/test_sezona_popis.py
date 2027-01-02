"""Lokalni testovi ulaznih tablica bez dohvata sa Sportneta."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'alati' / 'izvori'))
from sezona_popis import popis


def stranica(naslov='Igrači', ident=83018, nast=2):
    return f"""<h2>{naslov}</h2><table><tr class="tablicaVelika">
        <td>99</td><td></td><td><a href="?igracID={ident}&amp;sID=37">Filip Kutleša</a></td>
        <td>{nast}</td><td>0</td><td>0</td><td>0 / 1</td><td>20</td></tr></table>"""


class Popis(unittest.TestCase):
    def test_opca_rubrika(self):
        self.assertEqual(popis(stranica(), 17), [
            dict(id=83018, ime='Filip Kutleša', klub=17, poz=1, broj=99, nast=2,
                 gol=0, as_=0, zuti=0, crveni=1, min=20)])

    def test_nepoznata_pozicija_s_nastupom(self):
        with self.assertRaisesRegex(ValueError, 'ID 12345'):
            popis(stranica(ident=12345), 17)

    def test_prazan_popis(self):
        with self.assertRaisesRegex(ValueError, 'nema podataka'):
            popis('<html>Greška</html>', 17)

    def test_ponavljanje_i_sukob(self):
        self.assertEqual(len(popis(stranica('Braniči') + stranica(), 17)), 1)
        with self.assertRaisesRegex(ValueError, 'proturječni'):
            popis(stranica() + stranica(nast=3), 17)

    def test_izvorna_rubrika_i_bez_nastupa(self):
        rezultat = popis(stranica('Vezni igrači', 321) + stranica(ident=123, nast=0), 17)
        self.assertEqual([(r['id'], r['poz']) for r in rezultat], [(321, 2)])


if __name__ == '__main__':
    unittest.main()
