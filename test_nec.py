"""Tests reproductibles du protocole NEC classique."""
import unittest
from simulation_nec import encoder, decoder, proche, SALVE

class TestNEC(unittest.TestCase):
    def test_exemple(self):
        t = encoder(0x10, 0x04)
        octets, bits = decoder(t)
        self.assertEqual(octets, [0x10, 0xEF, 0x04, 0xFB])
        self.assertEqual(bits[16:24], [0, 0, 1, 0, 0, 0, 0, 0])
        self.assertEqual(sum(d for _, d in t), 68062.5)

    def test_tous_les_couples(self):
        for a in range(256):
            for c in range(256):
                octets, _ = decoder(encoder(a, c))
                self.assertEqual(octets, [a, a ^ 255, c, c ^ 255])

    def test_erreurs_isolees(self):
        for i in range(32):
            t = encoder(0x10, 0x04)
            k = 3 + 2*i
            t[k] = (0, 1687.5 if t[k][1] == 562.5 else 562.5)
            with self.assertRaisesRegex(ValueError, "Compléments"):
                decoder(t)

    def test_double_erreur_non_detectee(self):
        t = encoder(0x10, 0x04)
        t[35], t[51] = t[51], t[35]  # b0 de la commande et de son complément
        self.assertEqual(decoder(t)[0][2:], [0x05, 0xFA])

    def test_durees(self):
        for duree in (450, 675):
            self.assertTrue(proche(duree, SALVE))
        for duree in (449, 676):
            self.assertFalse(proche(duree, SALVE))
        t = encoder(0x10, 0x04)
        t[35] = (0, 1000)
        with self.assertRaisesRegex(ValueError, "Silence"):
            decoder(t)

    def test_synchronisation(self):
        t = encoder(0x10, 0x04)
        for faux in [t[:-1], [(1, 6000)] + t[1:], t[:-1] + [(1, 900)]]:
            with self.assertRaises(ValueError):
                decoder(faux)

if __name__ == "__main__":
    unittest.main()
