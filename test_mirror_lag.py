"""Independent scans of the paired word, including tiny and boundary cases."""
from itertools import product
from random import Random
import unittest
from mirror_lag import Match, MirrorIndex


def literal(word, lag):
    symbols = list(zip(word, word[::-1]))
    indices = {}
    for i in range(len(symbols) - lag):
        key = symbols[i], symbols[i + lag]
        indices.setdefault(key, []).append(i)
    return {k: Match(len(v), v[0], v[-1]) for k, v in indices.items()}


class MirrorTests(unittest.TestCase):
    def compare(self, word, lags):
        index = MirrorIndex(iter(word))
        self.assertEqual(len(index), len(word))
        for lag in lags:
            hits = index.transitions(lag)
            self.assertEqual(hits, literal(word, lag))
            self.assertEqual(sum(x.count for x in hits.values()), max(0, len(word)-lag))

    def test_all_binary_words(self):
        for n in range(9):
            for word in product('ab', repeat=n):
                self.compare(word, range(n+2))

    def test_seeded_words(self):
        rng = Random(581)
        for _ in range(250):
            n = rng.randrange(257)
            word = [rng.randrange(4) for _ in range(n)]
            self.compare(word, [0, 1, rng.randrange(n+1), n, n+1])

    def test_byte_boundaries(self):
        for n in (7, 8, 9, 31, 32, 33, 63, 64, 65, 127, 128, 129):
            self.compare(('abcd' * n)[:n], range(n+1))

    def test_no_ordering_needed(self):
        self.compare([None, 1, 'a', (2, 3), None, 1], range(7))

    def test_fixed_orbit(self):
        self.assertEqual(MirrorIndex('aaaaa').transitions(2),
                         {(('a','a'), ('a','a')): Match(3, 0, 2)})

    def test_invalid_requests(self):
        with self.assertRaises(TypeError):
            MirrorIndex([[]])
        index = MirrorIndex('red')
        for lag in (True, 0.5, '2'):
            with self.assertRaises(TypeError):
                index.transitions(lag)
        with self.assertRaises(ValueError):
            index.transitions(-1)


if __name__ == '__main__':
    unittest.main()
