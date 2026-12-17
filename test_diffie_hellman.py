import unittest
from calculations import calculate
from exercises import generate_series


class DiffieHellmanTests(unittest.TestCase):
    def test_course_example(self):
        z = calculate('diffie-hellman', dict(p=23, g=5, a=6, b=15))
        self.assertEqual((z['A'], z['B'], z['K'], z['key_bob']), (8, 19, 2, 2))
        self.assertEqual([(c['exponent'], c['residue']) for c in z['checks']], [(11, 22), (2, 2)])

    def test_rejects_unsuitable_parameters(self):
        for change in [dict(p=21), dict(p=1000001), dict(g=4), dict(g=1),
                       dict(g=23), dict(a=0), dict(b=22), dict(a='1.5')]:
            with self.subTest(change=change), self.assertRaises(ValueError):
                calculate('diffie-hellman', dict(p=23, g=5, a=6, b=15) | change)

    def test_secret_for_all_exponents_in_small_group(self):
        for a in range(1, 22):
            for b in range(1, 22):
                z = calculate('diffie-hellman', dict(p=23, g=5, a=a, b=b))
                self.assertEqual(z['K'], z['key_bob'])
                self.assertEqual(z['K'], pow(5, a*b, 23))

    def test_new_series_restores_and_older_code_still_works(self):
        s = generate_series(dict(topics=['9'], count=6, level=2))
        self.assertEqual(s, generate_series(dict(code=s['code'])))
        old = generate_series(dict(code='M1-12345678-2-7-55830B61161413F8'))
        self.assertEqual(len(old['exercises']), 7)
        self.assertNotIn('9', old['topics'])

    def test_word_demonstration(self):
        data = dict(p=61, q=53, e=17, mode='text')
        encrypted = calculate('crypt', data | dict(action='encrypt', message='SALUT'))
        self.assertEqual(encrypted['input'], [83, 65, 76, 85, 84])
        self.assertEqual(encrypted['output'], [2680, 2790, 2726, 2310, 2159])
        decrypted = calculate('crypt', data | dict(action='decrypt', message=' '.join(map(str, encrypted['output']))))
        self.assertEqual(decrypted['decoded'], 'SALUT')


if __name__ == '__main__':
    unittest.main()
